import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

const PLACES = 2;
/** The shell needs a moment until it writes its first line, and the clean-up one after the last. */
const TOLERANCE_MS = 400;
/**
 * Half of the time between two regular looks, as compose.rare-looks.yaml sets it. A clean-up and a
 * start usually take far less, but a machine on which they need this long fails as well.
 */
const LONGEST_DELAY_MS = 5_000;
const note = (event: string, ledger: string) =>
  `echo "${event} $NAME $(date +%s%3N) $SCHEDULER_DUE_TIME" >> /data/${ledger}`;

/** Each part needs the places for itself. */
const createProject = async (...extraFiles: string[]): Promise<ComposeProject> => {
  const project = await ComposeProject.create(
    'test/integration/compose.observer.yaml',
    'test/integration/compose.two-places.yaml',
    ...extraFiles,
  );
  await project.compose('up', '--detach', '--build');
  await project.waitForHealth(200);
  return project;
};

describe('places', { concurrency: true }, () => {
  // One after the other, because each of them needs all places.
  describe('are shared', { concurrency: false }, () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    /** The commands that ran, as they noted it themselves. Killed ones ended with the kill. */
    const readRuns = async (ledger: string, killedAt: number) => {
      const runs: { name: string; from: number; to: number; dueTime: string }[] = [];
      for (const [event, name = '', time, dueTime = ''] of await project.readLedger(ledger)) {
        const at = Number(time);
        if (event === 'start') runs.push({ name, from: at, to: Infinity, dueTime });
        else {
          const run = runs.findLast((other) => other.name === name && other.to === Infinity);
          assert.ok(run, 'an end without a start');
          run.to = at;
        }
      }
      for (const run of runs) if (run.from < killedAt) run.to = Math.min(run.to, killedAt);
      return runs;
    };

    test('more schedules than places, with a kill: all make progress, never too many at once', async (context) => {
      const schedules = await Promise.all(
        Array.from({ length: 6 }, (_, index) =>
          project.createSchedule({
            command: `${note('start', 'crowd')}; sleep 1
              [ -e /data/crowd-hold ] && echo "$NAME" >> /data/crowd-held
              while [ -e /data/crowd-hold ]; do sleep 0.05; done; ${note('end', 'crowd')}`,
            intervalSeconds: 2,
            env: { NAME: `s${index}` },
          }),
        ),
      );
      /** Moments between question and answer at which the service said that all places were taken. */
      const noPlace: { asked: number; answered: number }[] = [];
      const watching = new AbortController();
      context.after(() => watching.abort());
      const watched = (async () => {
        while (!watching.signal.aborted) {
          for (const { id } of schedules) {
            const asked = Date.now();
            const { status, body } = await project.get(`/schedules/${id}/history?limit=3`);
            if (status !== 200) continue;
            if (body.entries.some(({ waiting }: Json) => waiting?.reason === 'no_place')) {
              noPlace.push({ asked, answered: Date.now() });
            }
          }
          await sleep(50);
        }
      })();
      await waitUntil('the third start', async () => {
        const lines = await project.readLedger('crowd').catch(() => []);
        return lines.filter(([event]) => event === 'start').length >= 3;
      });
      // Both places are taken by commands that run at the kill, so no other start is on its way.
      await project.giveSign('crowd-hold');
      await waitUntil('both places are held', async () => {
        return (await project.readLedger('crowd-held').catch(() => [])).length === PLACES;
      });
      await project.kill();
      const killedAt = Date.now();
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);
      await project.compose('exec', '-T', 'scheduler', 'rm', '/data/crowd-hold');
      const succeeded = async (id: string) =>
        (await project.history(id)).filter(({ state }) => state === 'succeeded').length;
      await waitUntil('two results of every schedule', async () => {
        const counts = await Promise.all(schedules.map(({ id }) => succeeded(id)));
        return counts.every((count) => count >= 2);
      });
      watching.abort();
      await watched;

      const histories = await Promise.all(schedules.map(({ id }) => project.history(id)));
      // Only work with a place gets an attempt, so every attempt starts, also the interrupted. The
      // newest ones are saved a moment before their commands note the start.
      let runs: Awaited<ReturnType<typeof readRuns>> = [];
      const hasStarted = (name: string, { dueAt, attempts = [] }: Json) =>
        runs.filter((run) => run.name === name && run.dueTime === dueAt).length >= attempts.length;
      await waitUntil('every attempt has started', async () => {
        runs = await readRuns('crowd', killedAt);
        return histories.every((history, index) =>
          history.every((entry) => hasStarted(`s${index}`, entry)),
        );
      });
      for (const { from } of runs) {
        const together = runs.filter((other) => other.from <= from && other.to > from).length;
        assert.ok(together <= PLACES, `${together} commands at once`);
      }
      // Only a command that ran during the whole answer has taken a place for certain. Shortly
      // before its first line and after its last one, nobody outside can tell.
      let certain = 0;
      for (const { asked, answered } of noPlace) {
        const taken = runs.filter(({ from, to }) => from <= asked && to >= answered).length;
        if (taken >= PLACES) certain += 1;
        const possible = runs.filter(
          ({ from, to }) => from - TOLERANCE_MS <= answered && to + TOLERANCE_MS >= asked,
        ).length;
        assert.ok(possible >= PLACES, `"no place" while at most ${possible} places were taken`);
      }
      context.diagnostic(
        `"no place": ${certain} certainly right, ${noPlace.length - certain} unclear`,
      );
      assert.ok(certain >= 10, `only ${certain} answers were certainly right`);
      await Promise.all(schedules.map(({ id }) => project.request('DELETE', `/schedules/${id}`)));
    });

    test('whoever is paused or deleted while waiting for a place does not get it', async () => {
      const blocker = (name: string) => ({
        command: `while ! [ -e /data/free-${name} ]; do sleep 0.05; done`,
        intervalSeconds: 1,
      });
      const blockers = await Promise.all([
        project.createSchedule(blocker('one')),
        project.createSchedule(blocker('two')),
      ]);
      const oldest = async (id: string) => (await project.history(id)).at(-1);
      await waitUntil('both places are taken', async () => {
        const entries = await Promise.all(blockers.map(({ id }) => oldest(id)));
        return entries.every((entry) => entry?.state === 'running');
      });
      const create = (name: string, intervalSeconds: number) =>
        project.createSchedule({
          command: `echo "$NAME $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY $(date +%s%3N)" >> /data/withdrawn`,
          intervalSeconds,
          env: { NAME: name },
        });
      const [paused, deleted, other] = await Promise.all([
        create('paused', 2),
        create('deleted', 2),
        create('other', 3),
      ]);
      let newcomers: Json[] = [];
      await waitUntil('all three wait for a place', async () => {
        newcomers = await Promise.all([paused, deleted, other].map(({ id }) => oldest(id)));
        return newcomers.every((entry) => entry?.waiting?.reason === 'no_place');
      });
      for (const { attempts } of newcomers) assert.deepEqual(attempts, [], 'no attempt yet');
      const { dueAt } = await oldest(paused.id);
      const answers = await Promise.all([
        project.post(`/schedules/${paused.id}/pause`, undefined),
        project.request('DELETE', `/schedules/${deleted.id}`),
      ]);
      assert.deepEqual(
        answers.map(({ status }) => status),
        [200, 200],
      );

      // One place becomes free. Both have waited longer than the one that gets it.
      const free = (name: string) =>
        project.compose('exec', '-T', 'scheduler', 'touch', `/data/free-${name}`);
      await free('one');
      const readStarts = () => project.readLedger('withdrawn').catch(() => []);
      await waitUntil('the other one has run twice', async () => (await readStarts()).length >= 2);
      assert.deepEqual([...new Set((await readStarts()).map(([name]) => name))], ['other']);
      assert.equal((await oldest(paused.id)).waiting.reason, 'paused');
      const ended = await oldest(deleted.id);
      assert.deepEqual([ended.state, ended.attempts], ['not_started', []]);

      // Such a due time is skipped by the resume, and that entry says when the resume was decided.
      await waitUntil('a due time passes during the pause', async () => {
        return (await project.get(`/schedules/${paused.id}/history`)).body?.awaiting !== null;
      });
      await project.post(`/schedules/${paused.id}/resume`, undefined);
      const startsOf = async (wanted: string) =>
        (await readStarts()).filter(([name]) => name === wanted);
      await waitUntil('it runs', async () => (await startsOf('paused')).length >= 1);
      const [[, dueTime, key, startedAt] = []] = await startsOf('paused');
      assert.deepEqual([dueTime, key], [dueAt, `${paused.id}/${dueAt}`]);
      const gap = (await project.history(paused.id)).find((entry) => entry.rule?.resumedAt);
      const afterMs = Number(startedAt) - Date.parse(gap?.rule.resumedAt);
      assert.ok(afterMs >= 0, `it started ${-afterMs} ms before the resume`);
      assert.deepEqual(await startsOf('deleted'), []);

      const all = [...blockers, paused, other];
      await Promise.all(all.map(({ id }) => project.request('DELETE', `/schedules/${id}`)));
      await free('two');
    });

    test('a place that is free, or only reserved, is never called taken', async () => {
      const create = (command: string, intervalSeconds: number, retries = 0) =>
        project.createSchedule({ command, intervalSeconds, retries });
      const newest = async (id: string) =>
        (await project.history(id)).find(({ state }) => state === 'waiting')?.waiting.reason;
      await create('sleep 600', 2);
      const leaving = await create('while ! [ -e /data/leave ]; do sleep 0.05; done; exit 1', 2, 1);
      const [next, waiting] = await Promise.all([create('sleep 600', 3), create('true', 4)]);
      const readBoth = () => Promise.all([newest(next.id), newest(waiting.id)]);
      await waitUntil('both wait for a place', async () => {
        return (await readBoth()).every((reason) => reason === 'no_place');
      });

      // The next one gets the free place, but its start cannot be saved until the test allows it.
      await project.sql(
        `create function wait_for_test() returns trigger language plpgsql as $$ begin
           while not pg_try_advisory_xact_lock(77) loop perform pg_sleep(0.05); end loop;
           return new; end $$;
         create trigger held before insert on attempts for each row
           when (new.schedule_id = '${next.id}') execute function wait_for_test()`,
      );
      const release = await project.holdTransaction('select pg_advisory_xact_lock(77)');
      await project.giveSign('leave');
      await waitUntil('its place is free', async () => {
        return (await newest(leaving.id)) === 'planned_time_not_reached';
      });
      const reasons: string[] = [];
      for (let answer = 0; answer < 20; answer += 1) {
        reasons.push(await newest(waiting.id));
        assert.equal(await newest(leaving.id), 'planned_time_not_reached');
        await sleep(50);
      }
      await release();
      assert.deepEqual([...new Set(reasons)], ['unknown'], 'only one command was running');
      await waitUntil('both places are taken again', async () => {
        return (await newest(waiting.id)) === 'no_place';
      });
    });
  });

  describe('go to whoever has waited longest', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    test('whoever has waited longest is next, also after a kill', async () => {
      // Two long runs take both places. Meanwhile others become due, the last created first.
      const once = (work: string) =>
        `[ -e "/data/once-$NAME" ] && exit; ${note('start', 'order')}; ${work}; touch "/data/once-$NAME"`;
      // Only one place becomes free at a time, and the next one only after the start for it was noted.
      // Otherwise two shells could start in the right order and write in the other one.
      const untilStarts = (count: string) =>
        `until [ "$(wc -l < /data/order)" -ge ${count} ]; do sleep 0.05; done`;
      const untilNext = `own=$(grep -n "^start $NAME " /data/order | tail -n 1 | cut -d : -f 1)
        [ "$own" -ge 7 ] || ${untilStarts('$((own + 1))')}`;
      const create = (name: string, intervalSeconds: number, work: string) =>
        project.createSchedule({ command: once(work), intervalSeconds, env: { NAME: name } });
      // Neither ends before both run again after the kill.
      await Promise.all([
        create('long1', 1, untilStarts('4')),
        create('long2', 1, untilStarts('5')),
      ]);
      await create('c', 6, untilNext);
      await create('b', 5, untilNext);
      const last = await create('a', 4, untilNext);
      // All three are due. The long runs are interrupted and have waited longest: since their start.
      await sleep(Date.parse(last.createdAt) + 6_500 - Date.now());
      await project.kill();
      const { length } = await project.readLedger('order');
      assert.equal(length, 2, 'inconclusive: a long run had already ended');
      await project.compose('start', 'scheduler');

      await waitUntil('all have started', async () => {
        return (await project.readLedger('order')).length >= 7;
      });
      const starts = await project.readLedger('order');
      const names = starts.map(([, name]) => name);
      assert.deepEqual(names.slice(0, 2).sort(), ['long1', 'long2']);
      assert.deepEqual(names.slice(2, 4).sort(), ['long1', 'long2'], 'the recoveries first');
      // The machine can be slow between two creations, so only the service knows the due times.
      const others = starts.slice(4).map(([, name, , dueTime = '']) => ({ name, dueTime }));
      assert.deepEqual(others.map(({ name }) => name).sort(), ['a', 'b', 'c'], 'each one once');
      for (const { name, dueTime } of others) {
        assert.ok(Number.isFinite(Date.parse(dueTime)), `${name} has the due time "${dueTime}"`);
      }
      const inOrder = others.toSorted(
        (one, other) => Date.parse(one.dueTime) - Date.parse(other.dueTime),
      );
      const isAsCreated = inOrder.map(({ name }) => name).join() === 'c,b,a';
      assert.ok(!isAsCreated, 'inconclusive: they became due in the order of their creation');
      assert.deepEqual(others, inOrder, 'then by due time');
    });
  });

  describe('are watched', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject();
    });
    after(() => project.remove());

    /** PostgreSQL counts them itself, up to a second late. */
    const countTransactions = async (): Promise<number> => {
      const count = async () =>
        Number(
          await project.sql(
            `select xact_commit + xact_rollback from pg_stat_database
             where datname = current_database()`,
          ),
        );
      const first = await count();
      await sleep(5_000);
      return (await count()) - first;
    };

    test('waiting work is not asked for more often', async (context) => {
      const waiting = await Promise.all(
        Array.from({ length: 22 }, () =>
          project.createSchedule({ command: 'true', intervalSeconds: 15 }),
        ),
      );
      const dueTimes = waiting.map(({ createdAt }) => Date.parse(createdAt) + 15_000);
      const whenIdle = await countTransactions();
      assert.ok(Date.now() < Math.min(...dueTimes) - 4_000, 'nothing was due yet');

      await sleep(Math.min(...dueTimes) - 4_000 - Date.now());
      const [failed] = await Promise.all([
        project.createSchedule({ command: 'exit 1', intervalSeconds: 1, retries: 1 }),
        project.createSchedule({ command: 'sleep 600', intervalSeconds: 3 }),
        project.createSchedule({ command: 'sleep 600', intervalSeconds: 3 }),
      ]);
      await sleep(Math.max(...dueTimes) + 500 - Date.now());
      // Before the count, because the planned time comes 10 s after the failure.
      const reasons = await Promise.all(
        [failed, ...waiting].map(async ({ id }) => {
          return (await project.history(id)).find(({ state }) => state === 'waiting')?.waiting
            .reason;
        }),
      );
      assert.deepEqual(reasons, ['planned_time_not_reached', ...waiting.map(() => 'no_place')]);
      // PostgreSQL counts late, so these requests must not be a part of it.
      await sleep(1_500);
      const whenFull = await countTransactions();
      context.diagnostic(`transactions in 5 s: ${whenIdle} when idle, ${whenFull} when full`);
      assert.ok(whenIdle > 0 && whenFull <= 2 * whenIdle, `${whenFull} instead of ${whenIdle}`);
    });
  });

  // Far less sensitive to a slow machine than a limit in milliseconds, but not independent of it.
  describe('are taken as soon as they are free', () => {
    let project: ComposeProject;
    before(async () => {
      project = await createProject('test/integration/compose.rare-looks.yaml');
    });
    after(() => project.remove());

    test('the next command does not wait for the next regular look', async (context) => {
      // Resuming a schedule that is active changes nothing, but makes the service look at once.
      const lookNow = (id: string) => project.post(`/schedules/${id}/resume`, undefined);
      const blockers = await Promise.all(
        ['sleep 600', 'while ! [ -e /data/release ]; do sleep 0.05; done'].map((command) =>
          project.createSchedule({ command, intervalSeconds: 1 }),
        ),
      );
      await waitUntil('both places are taken', async () => {
        await lookNow(blockers[0]?.id ?? '');
        const histories = await Promise.all(blockers.map(({ id }) => project.history(id)));
        return histories.every(([newest]) => newest?.state === 'running');
      });
      const waiting = await Promise.all(
        Array.from({ length: 20 }, (_, index) =>
          project.createSchedule({
            // Saving the result also wakes the service. So that this comes too early, the clean-up
            // has to take longer: it finds many processes. They do not hold the output open, because
            // the result would then wait for the clean-up.
            command: `${note('start', 'queue')}; for i in $(seq 200); do sleep 60 > /dev/null 2>&1 & done
              ${note('end', 'queue')}`,
            intervalSeconds: 5,
            env: { NAME: `w${index}` },
          }),
        ),
      );
      await waitUntil('all of them wait for a place', async () => {
        await lookNow(blockers[0]?.id ?? '');
        const histories = await Promise.all(waiting.map(({ id }) => project.history(id)));
        return histories.every(([newest]) => newest?.waiting?.reason === 'no_place');
      });

      // One place becomes free. From now on, each command starts when the one before it has ended.
      await project.compose('exec', '-T', 'scheduler', 'touch', '/data/release');
      await waitUntil(
        'all have ended',
        async () => {
          const lines = await project.readLedger('queue').catch(() => []);
          return lines.filter(([event]) => event === 'end').length >= waiting.length;
        },
        150_000,
      );
      const lines = (await project.readLedger('queue')).slice(0, 2 * waiting.length);
      const delays: number[] = [];
      for (const [index, [event, name, time]] of lines.entries()) {
        assert.equal(
          event,
          index % 2 === 0 ? 'start' : 'end',
          `one after the other: ${lines.join(' ')}`,
        );
        const [, nameBefore, timeBefore] = lines[index - 1] ?? [];
        if (event === 'end') assert.equal(name, nameBefore);
        else if (timeBefore) delays.push(Number(time) - Number(timeBefore));
      }
      context.diagnostic(`from an end to the next start: ${delays.join(', ')} ms`);
      assert.equal(delays.length, waiting.length - 1);
      const longest = Math.max(...delays);
      assert.ok(longest < LONGEST_DELAY_MS, `${longest} ms from an end to the next start`);
    });
  });
});
