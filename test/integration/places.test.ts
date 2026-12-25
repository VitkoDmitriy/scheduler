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
  describe('are shared', () => {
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
            command: `${note('start', 'crowd')}; sleep 1; ${note('end', 'crowd')}`,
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
      await sleep(300);
      await project.compose('kill', '--signal', 'SIGKILL', 'scheduler');
      const killedAt = Date.now();
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);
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
      assert.ok(noPlace.length >= 10, `only ${noPlace.length} answers said that no place was free`);
      for (const { asked, answered } of noPlace) {
        const taken = runs.filter(
          ({ from, to }) => from - TOLERANCE_MS <= answered && to + TOLERANCE_MS >= asked,
        ).length;
        assert.ok(taken >= PLACES, `"no place" while ${taken} commands were running`);
      }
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
      await Promise.all([create('long1', 1, 'sleep 7'), create('long2', 1, 'sleep 7.5')]);
      await create('c', 6, 'sleep 1');
      await create('b', 5, 'sleep 1');
      const last = await create('a', 4, 'sleep 1');
      // All three are due. The long runs are interrupted and have waited longest: since their start.
      await sleep(Date.parse(last.createdAt) + 6_500 - Date.now());
      await project.compose('kill', '--signal', 'SIGKILL', 'scheduler');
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
