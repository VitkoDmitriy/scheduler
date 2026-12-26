import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const INTERVAL_MS = 5_000;
const LONG_MS = 20_000;
/** The service cuts a command off 8 s after the signal. The rest is for the way of the signal. */
const CUT_OFF_MS = 10_000;
const NOTE =
  'echo "$SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY $(date +%s%3N)" >> "/data/$NAME"; ' +
  'runs="$(wc -l < "/data/$NAME")"; ';
const states = (entry: Json): string[] => entry.attempts.map(({ state }: Json) => state);

describe('docker compose down and up', () => {
  let project: ComposeProject;
  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove());

  const create = (name: string, work: string, retries = 0) =>
    project.createSchedule({
      name,
      command: NOTE + work,
      intervalSeconds: INTERVAL_MS / 1_000,
      retries,
      env: { NAME: name },
    });
  const readStarts = (name: string) => project.readLedger(name);
  const listSchedules = async (): Promise<Json[]> => {
    const { status, body } = await project.get('/schedules');
    assert.equal(status, 200);
    return body.schedules.map(({ nextDueAt: _changes, ...schedule }: Json) => schedule);
  };
  /** In small pages, so that a page that is lost or repeated would be noticed. */
  const readHistories = async (ids: string[]) =>
    new Map(await Promise.all(ids.map(async (id) => [id, await project.history(id, 2)] as const)));
  /** The due times of a gap can be counted later. */
  const isFinal = (entry: Json) =>
    entry.type === 'skipped' ? entry.dueTimes !== null : hasEnded(entry);

  test('everything goes on where it was, with new containers', async () => {
    const [regular, held] = await Promise.all([
      create('regular', 'true'),
      create('held', 'exit 1', 1),
    ]);
    const newest = async (id: string) => (await project.history(id))[0];
    await waitUntil('the retry of the paused one is planned', async () => {
      return (await newest(held.id))?.waiting?.for === 'retry';
    });
    await project.post(`/schedules/${held.id}/pause`, undefined);
    const container = (await project.compose('ps', '--quiet', 'scheduler')).trim();
    // The long one fails in its second run. That is its first failure, so its retry has to follow.
    // The failed one begins together with them, so that its retry is still far away.
    const [failed, short, long] = await Promise.all([
      create('failed', '[ "$runs" -ge 2 ]', 1),
      create('short', 'sleep 3'),
      create('long', `case "$runs" in 1) sleep ${LONG_MS / 1_000};; 2) exit 1;; esac`, 1),
    ]);
    const all = [regular, failed, held, short, long].map(({ id }) => id);
    await waitUntil('both run, and the retry of the failed one is planned', async () => {
      const entries = await Promise.all([newest(short.id), newest(long.id)]);
      const isRetryPlanned = (await newest(failed.id))?.waiting?.for === 'retry';
      return isRetryPlanned && entries.every((entry) => entry?.state === 'running');
    });
    // From here to the end of the service, only the service is asked: the retry is near.
    const schedulesBefore = await listSchedules();
    const before = await readHistories(all);

    const downAt = Date.now();
    const [longBefore] = before.get(long.id) ?? [];
    const left = Date.parse(longBefore.attempts[0].startedAt) + LONG_MS - downAt;
    assert.ok(left > CUT_OFF_MS + 3_000, `inconclusive: it would end by itself after ${left} ms`);
    const isUndisturbed = before.get(regular.id)?.every(({ type }) => type === 'occurrence');
    assert.ok(isUndisturbed, 'inconclusive: there is a gap already');
    const { attempts: attemptsBefore } = before.get(failed.id)?.at(-1);
    assert.equal(attemptsBefore.length, 1, 'inconclusive: the retry has come already');
    await project.compose('down');
    await sleep(downAt + 3 * INTERVAL_MS - Date.now());
    // The service is there first and has to wait for its database.
    await project.compose('up', '--detach', '--no-deps', 'scheduler', 'observer');
    await project.waitForHealth(503);
    await project.compose('up', '--detach');
    await project.waitForHealth(200);
    assert.notEqual((await project.compose('ps', '--quiet', 'scheduler')).trim(), container);

    const oldest = async (id: string) => (await project.history(id)).at(-1);
    await waitUntil('the long one and the failed one have succeeded', async () => {
      const entries = await Promise.all([oldest(long.id), oldest(failed.id)]);
      return entries.every((entry) => entry.state === 'succeeded');
    });

    // The complete history is still there. What had ended has not changed, and nothing is missing.
    assert.deepEqual(await listSchedules(), schedulesBefore);
    const afterwards = await readHistories(all);
    for (const [id, entries] of before) {
      const now = afterwards.get(id) ?? [];
      const rest = now.slice(now.length - entries.length);
      for (const [index, entry] of entries.entries()) {
        if (isFinal(entry)) assert.deepEqual(rest[index], entry);
        else assert.equal(rest[index]?.dueAt, entry.dueAt);
      }
    }

    const startsOf = async (name: string, dueAt: string) =>
      (await readStarts(name))
        .filter(([dueTime]) => dueTime === dueAt)
        .map(([dueTime, key]) => [dueTime, key]);
    const repeated = (id: string, dueAt: string, times: number) =>
      Array.from({ length: times }, () => [dueAt, `${id}/${dueAt}`]);

    const shortOne = await oldest(short.id);
    assert.deepEqual([shortOne.state, states(shortOne)], ['succeeded', ['succeeded']]);
    const { dueAt: shortDue } = shortOne;
    assert.deepEqual(await startsOf('short', shortDue), repeated(short.id, shortDue, 1));

    const longOne = await oldest(long.id);
    assert.deepEqual(states(longOne), ['interrupted', 'failed', 'succeeded']);
    const { dueAt: longDue } = longOne;
    assert.deepEqual(await startsOf('long', longDue), repeated(long.id, longDue, 3));

    const failedOne = await oldest(failed.id);
    assert.deepEqual(states(failedOne), ['failed', 'succeeded']);
    const { dueAt: failedDue } = failedOne;
    const upSince = Date.parse(await project.serviceStart());
    const retriedAt = Date.parse(failedOne.attempts[1].startedAt);
    assert.ok(retriedAt > upSince, 'inconclusive: the retry came just before the end');
    // The command says the same itself.
    const noted = (await readStarts('failed')).filter(([dueTime]) => dueTime === failedDue);
    const [firstTime, secondTime] = noted.map(([, , time]) => Number(time));
    assert.ok(firstTime && firstTime < downAt, 'it ran for the first time before the end');
    assert.ok(secondTime && secondTime > upSince, 'and again only after the start');
    assert.deepEqual(await startsOf('failed', failedDue), repeated(failed.id, failedDue, 2));

    const heldOne = await oldest(held.id);
    assert.deepEqual([heldOne.waiting.for, heldOne.waiting.reason], ['retry', 'paused']);
    assert.equal((await readStarts('held')).length, 1, 'nothing starts while it is paused');

    // One gap with a reason, and every due time in the old rhythm exactly once.
    const entries = [...(afterwards.get(regular.id) ?? [])].reverse();
    const gaps = entries.filter(({ type }) => type === 'skipped');
    assert.equal(gaps.length, 1);
    assert.equal(gaps[0].rule.reason, 'newer_due_time_accepted');
    assert.ok(gaps[0].dueTimes >= 2, `${gaps[0].dueTimes} due times`);
    assert.ok(Date.parse(gaps[0].lastDueAt) > downAt);
    let due = Date.parse(regular.createdAt);
    for (const { type, dueAt, firstDueAt, lastDueAt, dueTimes } of entries) {
      due += INTERVAL_MS;
      assert.equal(Date.parse(type === 'skipped' ? firstDueAt : dueAt), due);
      if (type === 'skipped') {
        due += (dueTimes - 1) * INTERVAL_MS;
        assert.equal(Date.parse(lastDueAt), due);
      }
    }
  });
});
