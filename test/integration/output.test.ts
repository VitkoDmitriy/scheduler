import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import {
  ComposeProject,
  hasEnded,
  noteUptime,
  UPTIME_ERROR_MS,
  waitUntil,
  type Json,
} from './compose-project.ts';

const KEPT_BYTES = 8_192;
const COMPLETE = { truncated: false, incomplete: false };
const EMPTY = { text: '', empty: true, ...COMPLETE };
const HOLDER = resolve('test/integration/hold-output.pl');
/** At one moment: the time of day, and a time that no correction of the clock changes. Both in ms. */
const noteClocks = (file: string) =>
  `node -e 'console.log(Date.now(), Number(process.hrtime.bigint()) / 1e6)' >> /data/${file}`;

describe('output of commands', { concurrency: true }, () => {
  const createProject = async (): Promise<ComposeProject> => {
    const project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    return project;
  };
  const readOutput = async (
    project: ComposeProject,
    id: string,
    { dueAt }: Json,
    number = 1,
  ): Promise<Json> => {
    const path = `/schedules/${id}/history/${dueAt}/attempts/${number}/output`;
    const { status, body } = await project.get(path);
    assert.equal(status, 200, JSON.stringify(body));
    return body;
  };
  const readAttempts = async (project: ComposeProject, id: string): Promise<Json[]> =>
    (await project.history(id)).filter(({ type }) => type === 'occurrence').reverse();
  const waitForEnds = async (project: ComposeProject, id: string, count = 1): Promise<Json[]> => {
    let ended: Json[] = [];
    await waitUntil(`${count} ends`, async () => {
      ended = (await readAttempts(project, id)).filter(hasEnded);
      return ended.length >= count;
    });
    return ended;
  };
  /** Runs a command and returns its first attempt and the output of it. */
  const runOnce = async (project: ComposeProject, command: string): Promise<[Json, Json]> => {
    const schedule = await project.createSchedule({ command, intervalSeconds: 1 });
    const [first] = await waitForEnds(project, schedule.id);
    await project.post(`/schedules/${schedule.id}/pause`, undefined);
    return [first.attempts[0], await readOutput(project, schedule.id, first)];
  };

  // One after the other: some need all places or measure the service.
  describe('that end normally', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('the last line of a short command that fails is never missing', async () => {
      const command = `sleep 0.05; echo working; echo "failed at $SCHEDULER_DUE_TIME" >&2; exit 3`;
      const schedules = await Promise.all(
        Array.from({ length: 8 }, () => project.createSchedule({ command, intervalSeconds: 1 })),
      );
      const runs = await Promise.all(
        schedules.map(async ({ id }) => {
          const ended = await waitForEnds(project, id, 14);
          await project.post(`/schedules/${id}/pause`, undefined);
          for (const entry of ended) {
            assert.equal(entry.attempts[0].exitCode, 3);
            assert.deepEqual(await readOutput(project, id, entry), {
              state: 'available',
              reason: null,
              detail: null,
              stdout: { text: 'working\n', empty: false, ...COMPLETE },
              stderr: { text: `failed at ${entry.dueAt}\n`, empty: false, ...COMPLETE },
            });
          }
          return ended.length;
        }),
      );
      assert.ok(runs.reduce((sum, count) => sum + count, 0) >= 100);
    });

    test('of 64 MiB on both streams, exactly the last 8 KiB are kept', async () => {
      // The highest amount of memory that the service has ever used, in KiB.
      const readPeak = async () => {
        const find = 'grep -h -A99 "^Name:.*\\(node\\|MainThread\\)" /proc/[0-9]*/status';
        const status = await project.compose('exec', '-T', 'scheduler', 'sh', '-c', find);
        const peaks = [...status.matchAll(/^VmHWM:\s+(\d+) kB$/gm)].map(([, size]) => Number(size));
        assert.ok(peaks.length >= 1);
        return Math.max(...peaks);
      };
      const write = (letter: string, last: string) =>
        `head -c 67108864 /dev/zero | tr "\\0" ${letter}; echo ${last}`;
      const before = await readPeak();
      const [attempt, output] = await runOnce(
        project,
        `{ ${write('a', 'last-of-stdout')}; } & { ${write('b', 'last-of-stderr')}; } >&2; wait`,
      );
      const after = await readPeak();
      const kept = (letter: string, last: string) => ({
        text: `${last}\n`.padStart(KEPT_BYTES, letter),
        empty: false,
        truncated: true,
        incomplete: false,
      });
      assert.equal(attempt.exitCode, 0);
      assert.deepEqual(output.stdout, kept('a', 'last-of-stdout'));
      assert.deepEqual(output.stderr, kept('b', 'last-of-stderr'));
      assert.ok(attempt.durationMs < 10_000, `${attempt.durationMs} ms`);
      const more = Math.round((after - before) / 1_024);
      console.log(`128 MiB in ${attempt.durationMs} ms, the service used ${more} MiB more`);
      assert.ok(more < 64, `the service used ${more} MiB more`);
    });

    test('a process that is left behind and holds the streams delays nothing', async () => {
      const [attempt, output] = await runOnce(
        project,
        `id -u > /data/left; setsid sleep 300 & echo last; echo error >&2; exit 4`,
      );
      assert.equal(attempt.exitCode, 4);
      assert.ok(attempt.durationMs < 1_000);
      for (const [name, text] of [
        ['stdout', 'last\n'],
        ['stderr', 'error\n'],
      ] as const) {
        const { incomplete, ...stream } = output[name];
        assert.deepEqual(stream, { text, empty: false, truncated: false });
        // Right if the clean-up takes longer than the short wait for the end of the output.
        assert.equal(incomplete, false, `inconclusive: ${name} was still open after 100 ms`);
      }
      const [[user = ''] = []] = await project.readLedger('left');
      const find = `grep -l "^Uid:.${user}" /proc/[0-9]*/status || true`;
      await waitUntil('nothing is left', async () => {
        return (await project.compose('exec', '-T', 'scheduler', 'sh', '-c', find)) === '';
      });
    });

    test('a command can also open its streams by their names', async () => {
      const [attempt, output] = await runOnce(
        project,
        'echo one > /dev/stderr; echo two | tee /dev/stderr; echo three >> /dev/stdout',
      );
      assert.equal(attempt.state, 'succeeded');
      assert.deepEqual(output.stdout, { text: 'two\nthree\n', empty: false, ...COMPLETE });
      assert.deepEqual(output.stderr, { text: 'one\ntwo\n', empty: false, ...COMPLETE });
    });

    test('no output, NUL and characters that are cut or invalid', async () => {
      const [nothing, special, cut] = await Promise.all([
        runOnce(project, 'true'),
        runOnce(project, `printf 'a\\000b'; printf '\\377ok\\n' >&2`),
        // 10,001 bytes. The last 8 KiB begin with the second half of a character.
        runOnce(project, `perl -e 'print "\\xc3\\xbc" x 5000, "x"'`),
      ]);
      assert.deepEqual([nothing[1].stdout, nothing[1].stderr], [EMPTY, EMPTY]);
      assert.equal(nothing[1].state, 'available');
      assert.deepEqual(special[1].stdout, { text: 'a\0b', empty: false, ...COMPLETE });
      assert.deepEqual(special[1].stderr, { text: '\ufffdok\n', empty: false, ...COMPLETE });
      const text = `\ufffd${'ü'.repeat(4_095)}x`;
      assert.deepEqual(cut[1].stdout, { text, empty: false, truncated: true, incomplete: false });
    });

    test('nothing of it is in the log of the service, and unknown attempts are not found', async () => {
      const [, output] = await runOnce(project, 'echo secret-4711; echo secret-4711 >&2');
      assert.equal(output.stdout.text, 'secret-4711\n');
      const log = await project.compose('logs', '--no-color', 'scheduler');
      assert.ok(log.includes('/output'), 'the requests are in the log');
      assert.ok(!log.includes('secret-4711'));

      const { id } = await project.createSchedule({ command: 'true', intervalSeconds: 3_600 });
      const due = new Date().toISOString();
      for (const [path, status] of [
        [`${id}/history/${due}/attempts/1/output`, 404],
        [`x/history/${due}/attempts/1/output`, 404],
        [`${id}/history/${due}/attempts/0/output`, 400],
        [`${id}/history/yesterday/attempts/1/output`, 400],
      ]) {
        assert.equal((await project.get(`/schedules/${path}`)).status, status);
      }
    });
  });

  describe('that somebody outside of the clean-up holds open', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    const start = async (ledger: string, retries: number) => {
      const { id } = await project.createSchedule({
        // The uptime comes first and last: Node.js starts later than the shell.
        command: `${noteUptime(`${ledger}-uptime`)}
          echo "$(id -u) $SCHEDULER_IDEMPOTENCY_KEY $(date +%s%3N)" >> /data/${ledger}
          ${noteClocks(`${ledger}-clocks`)}
          echo before; until [ -e /data/${ledger}-end ]; do sleep 0.05; done; echo last >&2
          ${noteClocks(`${ledger}-clocks`)}
          date +%s%3N >> /data/${ledger}-ends
          ${noteUptime(`${ledger}-uptime`)}; exit 7`,
        intervalSeconds: 20,
        retries,
      });
      await waitUntil('the start', async () => {
        return (await project.readLedger(ledger).catch(() => [])).length === 1;
      });
      const [[user = ''] = []] = await project.readLedger(ledger);
      const [entry] = await project.history(id);
      assert.equal(entry.state, 'running');
      return { id, user, entry };
    };
    const hold = (user: string, ...more: string[]) =>
      project.startBeside(
        [
          '--cap-add=SYS_PTRACE',
          '--security-opt=seccomp=unconfined',
          `--volume=${HOLDER}:/hold.pl:ro`,
        ],
        ['perl', '/hold.pl', user, ...more],
      );

    test('the result is saved after about 100 ms, and the output is incomplete', async () => {
      const { id, user, entry } = await start('held', 1);
      const running = await readOutput(project, id, entry);
      assert.deepEqual([running.state, running.reason], ['unavailable', 'running']);
      // Only the memory of the service knows that, so the ID in it has to be found as well.
      assert.deepEqual(await readOutput(project, id.toUpperCase(), entry), running);
      const holder = await hold(user);
      try {
        let attempt: Json;
        let duringWait: Json;
        let lastRunningAt = 0;
        // One look directly after the other, because the wait is short.
        const seeTheEnd = async () => {
          const deadline = Date.now() + 60_000;
          for (;;) {
            const askedAt = Date.now();
            assert.ok(askedAt < deadline, 'gave up waiting for the end');
            attempt = (await project.history(id))[0].attempts[0];
            if (attempt.state === 'failed') return Date.now();
            if (attempt.state === 'running') lastRunningAt = askedAt;
            if (attempt.state === 'ended_not_saved') duringWait ??= attempt;
          }
        };
        const [seenAt] = await Promise.all([seeTheEnd(), project.giveSign('held-end')]);
        const unseenMs = seenAt - lastRunningAt;
        assert.ok(duringWait || unseenMs < 90, `inconclusive: no look for ${unseenMs} ms`);
        assert.ok(duringWait, 'the wait was not shown');
        const seenAfter = seenAt - Date.parse(attempt.endedAt);
        assert.ok(seenAfter >= 90 && seenAfter < 600, `saved ${seenAfter} ms after the end`);

        assert.equal(attempt.exitCode, 7);
        const tooLong = attempt.durationMs - (await project.readUptimeBetween('held-uptime'));
        const isWhole = tooLong > -UPTIME_ERROR_MS;
        assert.ok(isWhole, `${-tooLong} ms less than the command has noted itself`);
        // Both were known at the end already, so the wait that came afterwards is not in them.
        assert.deepEqual(
          [attempt.endedAt, attempt.durationMs],
          [duringWait.endedAt, duringWait.durationMs],
        );
        // Measured with two clocks of the service, so a slow machine makes both longer. The end was
        // about 100 ms before the result, so a duration that contains the wait does not fit to it.
        // The command knows by how much the time of day was corrected meanwhile.
        const [first = [], last = []] = await project.readLedger('held-clocks');
        const correctedMs =
          Number(last[0]) - Number(first[0]) - (Number(last[1]) - Number(first[1]));
        const fromStartToEnd = Date.parse(attempt.endedAt) - Date.parse(attempt.startedAt);
        const differenceMs = attempt.durationMs - (fromStartToEnd - correctedMs);
        assert.ok(Math.abs(differenceMs) < 50, `${differenceMs} ms more than between both times`);
        const output = await readOutput(project, id, entry);
        const incomplete = { empty: false, truncated: false, incomplete: true };
        assert.equal(output.state, 'available');
        assert.deepEqual(output.stdout, { text: 'before\n', ...incomplete });
        assert.deepEqual(output.stderr, { text: 'last\n', ...incomplete });
        const [{ waiting }] = await project.history(id);
        assert.equal(waiting.for, 'retry');
        const planned = Date.parse(attempt.endedAt) + 10_000;
        assert.equal(waiting.retry.plannedAt, new Date(planned).toISOString());
      } finally {
        holder.stop();
      }
      let ended: Json;
      await waitUntil('the end of the retry', async () => {
        ended = (await project.history(id)).find(({ dueAt }) => dueAt === entry.dueAt);
        return hasEnded(ended);
      });
      assert.deepEqual(
        ended.attempts.map(({ kind }: Json) => kind),
        ['first', 'retry'],
      );
      // The next due time can come right after the retry, before anybody has looked.
      const keys = (await project.readLedger('held')).map(([, key]) => key);
      const key = `${id}/${entry.dueAt}`;
      assert.deepEqual(keys.slice(0, 2), [key, key], 'the retry comes before the next due time');
      assert.equal(keys.filter((other) => other === key).length, 2, 'it was launched once');
    });

    test('killed during the wait: interrupted, without output, and run again', async () => {
      const { id, user, entry } = await start('killed', 0);
      const before = await project.serviceStart();
      await hold(user, 'KILL');
      await project.giveSign('killed-end');
      await waitUntil('the kill', async () => (await project.serviceStart()) !== before, 20_000);
      await project.waitForHealth(200);
      let recovered: Json;
      await waitUntil('the recovery', async () => {
        recovered = (await project.history(id)).find(({ dueAt }) => dueAt === entry.dueAt);
        return hasEnded(recovered);
      });
      const [first, second, ...others] = recovered.attempts;
      assert.deepEqual(others, []);
      assert.deepEqual([first.state, first.exitCode, first.endedAt], ['interrupted', null, null]);
      assert.deepEqual([second.state, second.exitCode], ['failed', 7]);
      const missing = await readOutput(project, id, entry, 1);
      assert.deepEqual([missing.state, missing.reason], ['unavailable', 'interrupted']);
      assert.deepEqual([missing.stdout, missing.stderr], [null, null]);
      assert.equal((await readOutput(project, id, entry, 2)).stderr.text, 'last\n');

      // The next due time can have come meanwhile.
      const starts = await project.readLedger('killed');
      const key = `${id}/${entry.dueAt}`;
      assert.equal(starts.filter(([, started]) => started === key).length, 2);
      const [[, original] = [], [, again, next] = []] = starts;
      assert.deepEqual([original, again], [key, key]);
      const [[endedAt] = []] = await project.readLedger('killed-ends');
      assert.ok(Number(next) > Number(endedAt), 'the first one had ended');
    });
  });

  describe('while the database is away', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('the output is the same as without the interruption', async () => {
      const { id } = await project.createSchedule({
        // Its own duration first: once `away` has its last line, the test goes on.
        command: `${noteUptime('away-uptime')}; echo start >> /data/away; echo before
          until [ -e /data/away-end ]; do sleep 0.05; done; echo last >&2
          ${noteUptime('away-uptime')}; echo end >> /data/away; exit 7`,
        intervalSeconds: 10,
      });
      await waitUntil('the start', async () => {
        return (await project.readLedger('away').catch(() => [])).length === 1;
      });
      await project.compose('stop', '--timeout', '1', 'db');
      await project.giveSign('away-end');
      await waitUntil('its end', async () => (await project.readLedger('away')).length === 2);
      // The first tries to save the result fail.
      await sleep(2_000);
      await project.compose('start', 'db');
      await project.waitForHealth(200);
      const [entry] = await waitForEnds(project, id);
      const { exitCode, durationMs } = entry.attempts[0];
      assert.equal(entry.attempts.length, 1);
      assert.equal(exitCode, 7);
      const tooLong = durationMs - (await project.readUptimeBetween('away-uptime'));
      const isRight = tooLong > -UPTIME_ERROR_MS && tooLong < 500;
      assert.ok(isRight, `ended while it was away, ${tooLong} ms too long`);
      const { stdout, stderr } = await readOutput(project, id, entry);
      assert.deepEqual(stdout, { text: 'before\n', empty: false, ...COMPLETE });
      assert.deepEqual(stderr, { text: 'last\n', empty: false, ...COMPLETE });
    });
  });

  describe('of more than 100 attempts', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('only the latest 100 completed ones keep it, and nothing else changes', async () => {
      const { id } = await project.createSchedule({
        // Only the second run takes long, so that the kill always finds it.
        command: `echo "$SCHEDULER_DUE_TIME"; echo run >> /data/runs
          [ $(wc -l < /data/runs) = 2 ] && sleep 60; sleep 0.4`,
        intervalSeconds: 1,
      });
      // An interrupted attempt must not count.
      await waitUntil('a command runs', async () => {
        const [newest] = await project.history(id);
        return newest?.state === 'running' && (await project.history(id)).length >= 2;
      });
      await project.killService();
      await project.waitForHealth(200);
      const completed = async () =>
        (await readAttempts(project, id)).flatMap(({ dueAt, attempts }) =>
          attempts
            .filter(({ state }: Json) => state === 'succeeded')
            .map(({ number }: Json) => ({ dueAt, number })),
        );
      await waitUntil('100 completed', async () => (await completed()).length >= 100, 150_000);
      const { body } = await project.post(`/schedules/${id}/pause`, undefined);
      assert.equal(body.state, 'paused');
      await waitUntil('none is running', async () => {
        return (await readAttempts(project, id)).every(hasEnded);
      });

      const check = async () => {
        const all = await completed();
        const expired = all.length - 100;
        for (const [index, { dueAt, number }] of all.entries()) {
          const output = await readOutput(project, id, { dueAt }, number);
          if (index < expired) {
            assert.deepEqual([output.state, output.stdout, output.stderr], ['expired', null, null]);
          } else {
            assert.equal(output.state, 'available', `${index} of ${all.length}`);
            assert.equal(output.stdout.text, `${dueAt}\n`);
          }
        }
        return all.length;
      };
      assert.ok((await check()) >= 100);
      const interrupted = (await readAttempts(project, id)).flatMap(({ attempts }) =>
        attempts.filter(({ state }: Json) => state === 'interrupted'),
      );
      assert.equal(interrupted.length, 1, 'inconclusive: the kill has interrupted nothing');

      const history = await project.history(id);
      await project.post(`/schedules/${id}/resume`, undefined);
      const count = (await completed()).length;
      await waitUntil('two more', async () => (await completed()).length >= count + 2);
      await project.request('DELETE', `/schedules/${id}`);
      await waitUntil('none is running', async () => {
        return (await readAttempts(project, id)).every(hasEnded);
      });
      assert.ok((await check()) >= 102, 'the oldest have expired');
      const shown = await project.history(id);
      assert.deepEqual(shown.slice(-history.length), history, 'the history is unchanged');
    });
  });
});
