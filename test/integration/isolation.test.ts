import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const TOLERANCE_MS = 1_000;

describe('commands are kept apart', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  const waitForLines = (file: string, count: number) =>
    waitUntil(
      `${count} lines in ${file}`,
      async () => {
        const lines = await project.readLedger(file).catch(() => []);
        return lines.length >= count;
      },
      30_000,
    );

  test('every command runs as its own user, without rights or secrets of the service', async () => {
    const command = `{
        id -u; id -G; id -g
        grep -E '^(CapInh|CapPrm|CapEff|CapAmb|NoNewPrivs):' /proc/self/status
        cat /proc/[0-9]*/environ 2>/dev/null | tr '\\0' '\\n' | grep -c DATABASE_URL
        touch /app/dist/x 2>/dev/null && echo wrote
        pwd
        echo end
      } > "rights-$NUMBER.new" && mv "rights-$NUMBER.new" "/data/rights-$NUMBER"`;
    await Promise.all(
      ['1', '2'].map((number) =>
        project.createSchedule({ command, intervalSeconds: 1, env: { NUMBER: number } }),
      ),
    );

    const users = new Set<string>();
    for (const number of ['1', '2']) {
      await waitForLines(`rights-${number}`, 11);
      const [user = [], ...rest] = await project.readLedger(`rights-${number}`);
      assert.ok(Number(user[0]) >= 30_000 && Number(user[0]) <= 59_998, `user ${user[0]}`);
      users.add(user[0] ?? '');
      assert.deepEqual(
        rest.map((words) => words.join(' ').replace('\t', ' ')),
        [
          '20000',
          '20000',
          'CapInh: 0000000000000000',
          'CapPrm: 0000000000000000',
          'CapEff: 0000000000000000',
          'CapAmb: 0000000000000000',
          'NoNewPrivs: 1',
          '0',
          '/data',
          'end',
        ],
      );
    }
    assert.equal(users.size, 2, 'two schedules never share a user');
  });

  test('a hidden process of the last attempt is gone when the next one starts', async () => {
    // Its own session, no environment, and it holds a lock. Each attempt first checks the lock.
    const { id } = await project.createSchedule({
      command: `
        flock --nonblock /data/hidden-lock true && echo free >> /data/hidden || echo taken >> /data/hidden
        setsid env -i /bin/sh -c 'exec 9> /data/hidden-lock; flock 9; exec sleep 600' &
        while flock --nonblock /data/hidden-lock true; do sleep 0.05; done
        echo held >> /data/hidden`,
      intervalSeconds: 1,
    });
    await waitForLines('hidden', 8);

    const lines = (await project.readLedger('hidden')).slice(0, 8).map(([word]) => word);
    assert.deepEqual(
      lines,
      Array.from({ length: 8 }, (_, index) => (index % 2 === 0 ? 'free' : 'held')),
    );
    const results = (await project.history(id)).filter(({ state }) => state === 'succeeded');
    assert.ok(results.length >= 3);
    assert.equal((await project.get(`/schedules/${id}`)).body.blocked, null);
  });

  test('a clean-up that cannot be confirmed is shown, and goes on by itself later', async () => {
    const { id } = await project.createSchedule({
      // The first one ends when processes become short, because then it cannot start `sleep` any more.
      command: `echo "$SCHEDULER_DUE_TIME" >> /data/blocked
        [ -e /data/blocked-once ] && exit; touch /data/blocked-once; while true; do sleep 0.05; done`,
      intervalSeconds: 1,
    });
    const readBlocked = async () => (await project.get(`/schedules/${id}`)).body.blocked;
    await waitForLines('blocked', 1);
    // Fewer than there are, so that the clean-up cannot start a process of its own.
    await project.limitProcesses(5);
    let starts: number;
    try {
      await waitUntil(
        'the clean-up is shown as blocked',
        async () => (await readBlocked()) !== null,
      );
      const { reason, detail, since } = await readBlocked();
      assert.equal(reason, 'clean_up_cannot_start');
      assert.match(detail, /the clean-up could not be started: .*EAGAIN/);
      starts = (await project.readLedger('blocked')).length;
      await sleep(2_500);
      assert.equal(
        (await project.readLedger('blocked')).length,
        starts,
        'nothing starts meanwhile',
      );
      assert.equal((await readBlocked()).since, since);
      const [newest] = await project.history(id);
      assert.equal(newest.waiting.reason, 'last_run_not_cleaned_up');
    } finally {
      await project.limitProcesses(4_196);
    }
    await waitUntil('the clean-up is confirmed', async () => (await readBlocked()) === null);
    await waitForLines('blocked', starts + 2);
  });

  test('a clean-up that hangs is shown, and tried again until it has really worked', async () => {
    const [{ id }, neighbour] = await Promise.all([
      project.createSchedule({
        command:
          'echo "$(id -u) $(date +%s%3N)" >> /data/hung; until [ -e /data/hung-go-on ]; do sleep 0.05; done; date +%s%3N >> /data/hung-end',
        intervalSeconds: 1,
      }),
      project.createSchedule({
        command: 'echo "$(date +%s%3N) $SCHEDULER_DUE_TIME" >> /data/hung-neighbour',
        intervalSeconds: 1,
      }),
    ]);
    const readBlocked = async () => (await project.get(`/schedules/${id}`)).body.blocked;
    await waitForLines('hung', 1);
    const [[user = ''] = []] = await project.readLedger('hung');
    // The next shell of this user has to end its processes. It stops itself, and nobody continues it.
    const shell = `#!/bin/dash
if test "$(id -u)" = ${user}; then
  case "$*" in *'kill -9 -1'*) name=clean-up;; *) name=command;; esac
  echo "$name $(date +%s%3N)" >> /data/hung-shells
  test -e /data/hung-once || { touch /data/hung-once; kill -STOP $$; }
fi
exec /bin/dash "$@"
`;
    const replace = `printf %s "$0" > /bin/sh.new && chmod 755 /bin/sh.new && mv /bin/sh.new /bin/sh`;
    await project.compose('exec', '-T', 'scheduler', '/bin/dash', '-c', replace, shell);

    const seeIt = async () => {
      await waitUntil('it is shown', async () => (await readBlocked()) !== null);
      return Date.now();
    };
    const [shownAt] = await Promise.all([seeIt(), project.giveSign('hung-go-on')]);
    const { since, ...others } = await readBlocked();
    const [newest] = await project.history(id);
    // The next clean-up comes 5 s after the first one, and can already be in the file.
    const shells = (await project.readLedger('hung-shells')).filter(
      ([, time]) => Number(time) <= shownAt,
    );
    const [[endedAt = ''] = []] = await project.readLedger('hung-end');
    const shownAfter = shownAt - Number(endedAt);
    assert.ok(shownAfter >= 1_000 && shownAfter < 3_000, `shown after ${shownAfter} ms`);
    const detail = 'the clean-up has not ended yet';
    assert.deepEqual(others, { reason: 'clean_up_not_ended', detail });
    assert.ok(Math.abs(Date.parse(since) - Number(endedAt)) < TOLERANCE_MS, 'since its start');
    assert.equal(newest.waiting.reason, 'last_run_not_cleaned_up');
    assert.deepEqual(
      shells.map(([name]) => name),
      ['clean-up'],
      'and it hangs',
    );

    await waitForLines('hung', 2);
    const [, [, startedAt = ''] = []] = await project.readLedger('hung');
    const waited = Number(startedAt) - Number(endedAt);
    assert.ok(waited >= 5_000, `started again after ${waited} ms, while it was hanging`);
    assert.equal(await readBlocked(), null);
    // The second clean-up ends the one that hangs. If that one is not quite gone yet, a third one is
    // right, so there is no upper limit.
    const all = await project.readLedger('hung-shells');
    const names = all.map(([name]) => name);
    const first = names.indexOf('command');
    assert.ok(
      first >= 2,
      `nothing starts before a second clean-up has worked: ${names.join(', ')}`,
    );
    // A command needs two shells: the first one sets its limit of processes.
    assert.deepEqual(names.slice(first, first + 2), ['command', 'command']);
    // Only the first one was given time. Every further one and the start follow without a long wait.
    const times = all.slice(0, first + 1).map(([, time]) => Number(time));
    const pauses = times.slice(1).map((time, index) => time - (times[index] ?? NaN));
    assert.ok(
      pauses.every((pause, index) => pause < (index === 0 ? 8_000 : 3_000)),
      `${pauses.join(', ')} ms between them`,
    );

    await waitForLines('hung-neighbour', 8);
    const starts = await project.readLedger('hung-neighbour');
    for (const [index, [time, dueTime = '']] of starts.entries()) {
      const due = Date.parse(neighbour.createdAt) + (index + 1) * 1_000;
      assert.equal(Date.parse(dueTime), due, 'no due time of the other schedule is missing');
      assert.ok(Number(time) - due < TOLERANCE_MS, `${Number(time) - due} ms late`);
    }
  });

  test('a command that kills everything it can reach harms nobody else', async () => {
    const started = await project.serviceStart();
    const [neighbour, killer] = await Promise.all([
      project.createSchedule({ command: 'sleep 2.5', intervalSeconds: 1 }),
      project.createSchedule({
        command: 'kill -9 -1; kill -9 1; echo tried >> /data/killer',
        intervalSeconds: 1,
      }),
    ]);
    await waitForLines('killer', 6);

    assert.equal(await project.serviceStart(), started, 'the service was not restarted');
    const readRuns = async () =>
      (await project.history(neighbour.id)).filter(({ attempts }) => attempts?.length);
    // Every run that has begun until now, also the one that is still going on.
    const begun = new Set((await readRuns()).map(({ dueAt }) => dueAt));
    assert.ok(begun.size >= 2, `only ${begun.size} runs of the other schedule`);
    let runs: Json[] = [];
    await waitUntil('their ends', async () => {
      runs = (await readRuns()).filter(({ dueAt }) => begun.has(dueAt));
      return runs.every(hasEnded);
    });
    assert.equal(runs.length, begun.size);
    for (const { dueAt, attempts } of runs) {
      const states = attempts.map(({ state }: Json) => state);
      assert.deepEqual(states, ['succeeded'], `the run of ${dueAt}`);
    }
    assert.ok((await project.history(killer.id)).length >= 5);
  });

  test('a command that starts processes without end stays within its limit', async () => {
    // Linux counts the processes of a user over all containers. So the user gets a number that no
    // other test uses at the same time.
    const number = 40_000 + Math.floor(Math.random() * 15_000);
    await project.sql(`select setval('schedule_user_numbers', ${number})`);
    // Forks for 5 s and goes on trying at the limit. The neighbour counts the processes of its user.
    const bomb = `id -u > /data/bomb-user; echo start >> /data/bomb
      exec perl -e '$end = time + 5; while (time < $end) {
        $child = fork;
        if (!defined $child) { select undef, undef, undef, 0.01 } elsif (!$child) { sleep 600; exit }
      }'`;
    const count = `echo "$(date +%s%3N) $SCHEDULER_DUE_TIME $(
        cat /proc/[0-9]*/status 2>/dev/null | grep -c "^Uid:.$(cat /data/bomb-user)"
      )" >> /data/neighbour`;
    await project.createSchedule({ command: bomb, intervalSeconds: 1 });
    await waitForLines('bomb-user', 1);
    await project.createSchedule({ command: count, intervalSeconds: 1 });
    // The second start shows that hundreds of processes were cleaned up.
    await waitForLines('bomb', 2);
    await waitForLines('neighbour', 5);

    const counts = await project.readLedger('neighbour');
    const most = Math.max(...counts.map(([, , processes]) => Number(processes)));
    assert.ok(most > 400 && most <= 512, `at most ${most} processes`);
    for (const [index, [time, dueTime]] of counts.entries()) {
      const delay = Number(time) - Date.parse(dueTime ?? '');
      assert.ok(delay >= 0 && delay < TOLERANCE_MS, `the neighbour started ${delay} ms late`);
      const previous = counts[index - 1]?.[1];
      if (previous) assert.equal(Date.parse(dueTime ?? '') - Date.parse(previous), 1_000);
    }
  });

  test('the service refuses to start where its promises cannot hold, and says why', async () => {
    const rights = ['--cap-drop=ALL', '--cap-add=SETUID', '--cap-add=SETGID'];
    const noNew = '--security-opt=no-new-privileges';
    const service = ['node', 'dist/main.js'];
    const cases: [reason: RegExp, options: string[], command: string[]][] = [
      [/must not be process 1 itself.*init: true/, [...rights, noNew], service],
      [
        /started directly by Docker's init/,
        ['--init', ...rights, noNew],
        ['sh', '-c', 'node dist/main.js; exit $?'],
      ],
      [
        /other processes/,
        ['--init', ...rights, noNew],
        ['sh', '-c', 'sleep 9 & exec node dist/main.js'],
      ],
      [
        /room for 4195 processes, 4196 are needed/,
        ['--init', '--pids-limit=4195', ...rights, noNew],
        service,
      ],
      [/another user/, ['--init', '--cap-drop=ALL', '--cap-add=SETGID', noNew], service],
      [/more rights/, ['--init', ...rights], service],
      [/exactly the rights/, ['--init', noNew], service],
      [
        /cannot be cleaned up: the processes could not be ended/,
        [
          '--init',
          ...rights,
          noNew,
          '--security-opt=seccomp=test/integration/seccomp.no-signals.json',
        ],
        service,
      ],
    ];
    await Promise.all(
      cases.map(async ([reason, options, command]) => {
        const { exitCode, output } = await project.runImage(options, command);
        assert.equal(exitCode, 1, output);
        assert.match(output, reason);
        assert.match(output, /The service cannot start: /);
      }),
    );
  });
});
