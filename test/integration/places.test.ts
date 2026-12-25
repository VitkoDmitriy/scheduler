import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from './compose-project.ts';

const PLACES = 2;
/** The shell needs a moment until it writes its first line, and the clean-up one after the last. */
const TOLERANCE_MS = 400;
const note = (event: string, ledger: string) =>
  `echo "${event} $NAME $(date +%s%3N) $SCHEDULER_DUE_TIME" >> /data/${ledger}`;

/** Each of the two needs the places for itself. */
const createProject = async (): Promise<ComposeProject> => {
  const project = await ComposeProject.create(
    'test/integration/compose.observer.yaml',
    'test/integration/compose.two-places.yaml',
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
      const runs = await readRuns('crowd', killedAt);
      for (const { from } of runs) {
        const together = runs.filter((other) => other.from <= from && other.to > from).length;
        assert.ok(together <= PLACES, `${together} commands at once`);
      }
      // Only work with a place gets an attempt, so every attempt has started, also the interrupted.
      for (const [index, history] of histories.entries()) {
        for (const { dueAt, attempts = [] } of history) {
          const own = runs.filter(({ name, dueTime }) => name === `s${index}` && dueTime === dueAt);
          assert.ok(own.length >= attempts.length, `s${index} due ${dueAt}`);
        }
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
      const release = await project.holdTransaction(
        `select from schedules where id = '${next.id}' for update`,
      );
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
      const create = (name: string, intervalSeconds: number, work: string) =>
        project.createSchedule({ command: once(work), intervalSeconds, env: { NAME: name } });
      // They end one after the other, so that the places become free one after the other as well.
      await Promise.all([create('long1', 1, 'sleep 9'), create('long2', 1, 'sleep 9.5')]);
      await create('c', 6, 'sleep 1');
      await create('b', 5, 'sleep 1');
      const last = await create('a', 4, 'sleep 1');
      // All three are due. The long runs are interrupted and have waited longest: since their start.
      await sleep(Date.parse(last.createdAt) + 6_500 - Date.now());
      await project.kill();
      const { length } = await project.readLedger('order');
      assert.equal(length, 2, 'inconclusive: a long run had already ended');
      await project.compose('start', 'scheduler');

      await waitUntil('all have started', async () => {
        return (await project.readLedger('order')).length >= 7;
      });
      const names = (await project.readLedger('order')).map(([, name]) => name);
      assert.deepEqual(names.slice(0, 2).sort(), ['long1', 'long2']);
      assert.deepEqual(names.slice(2, 4).sort(), ['long1', 'long2'], 'the recoveries first');
      assert.deepEqual(names.slice(4), ['a', 'b', 'c'], 'then by due time');
    });
  });
});
