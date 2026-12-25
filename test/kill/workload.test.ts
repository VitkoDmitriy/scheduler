import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, waitUntil, type Json } from '../integration/compose-project.ts';

// Workload A of docs/evidence/q08-crash-loop/criterion-v7.1.md, with the limits decided there. They
// belong to one experiment and are no promise. Everything is due at second 0.

/** From then on, nobody kills the service any more. */
const WINDOW_S = 60;
const SPARE_S = 15;
const HEALTHY = [
  { ledger: 'fast', period: 2, seconds: 0.2, atLeast: { from: 26, until: 60, results: 14 } },
  { ledger: 'medium', period: 6, seconds: 2, atLeast: { from: 30, until: 56, results: 4 } },
  { ledger: 'long', period: 30, seconds: 10 },
];
const CULPRIT = { ledger: 'culprit', period: 3, seconds: 2 };

describe('healthy schedules next to one that comes with a crash each time', () => {
  let project: ComposeProject;
  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove([CULPRIT, ...HEALTHY].map(({ ledger }) => ledger)));

  test('they get their results in time, and so does the other one after the last crash', async () => {
    const ids = new Map<string, string>();
    for (const { ledger, seconds } of [CULPRIT, ...HEALTHY]) {
      const command = `echo "$(date +%s%3N) $SCHEDULER_DUE_TIME" >> /data/${ledger}; sleep ${seconds}`;
      ids.set(ledger, (await project.createSchedule({ command, intervalSeconds: 3_600 })).id);
    }
    await project.compose('stop', '--timeout', '5', 'scheduler');
    // Only a preparation: all of them are due at the same moment.
    const zero = Date.now() + 8_000;
    for (const { ledger, period } of [CULPRIT, ...HEALTHY]) {
      const due = `timestamptz '${new Date(zero).toISOString()}'`;
      const created = `${due} - interval '${period} seconds'`;
      await project.sql(`update schedules set interval_seconds = ${period}, next_due_at = ${due},
        created_at = ${created}, decided_until = ${created} where id = '${ids.get(ledger)}'`);
    }
    await project.compose('start', 'scheduler');
    await project.waitForHealth(200);
    assert.ok(Date.now() < zero, 'inconclusive: the preparation took too long');

    const at = (time: number) => (time - zero) / 1_000;
    const readStarts = async () =>
      (await project.readLedger(CULPRIT.ledger).catch(() => [])).map(([time]) => Number(time));
    const crashes: { at: number; answersAt: number }[] = [];
    while (at(Date.now()) < WINDOW_S) {
      const start = (await readStarts())[crashes.length];
      if (start === undefined) {
        await sleep(20);
        continue;
      }
      const kill = await project.prepareQuickKill();
      await sleep(start + 1_000 - Date.now());
      if (at(Date.now()) >= WINDOW_S) break;
      const killedAt = Date.now();
      let answersAt = 0;
      const answers = (async () => {
        // The old process can still answer until it is killed, so this looks for the first gap.
        while ((await project.get('/healthz')).status === 200) await sleep(5);
        while ((await project.get('/healthz')).status !== 200) await sleep(5);
        answersAt = Date.now();
      })();
      await kill();
      await answers;
      crashes.push({ at: at(killedAt), answersAt: at(answersAt) });
    }

    const read = async (ledger: string): Promise<Json[]> => project.history(ids.get(ledger) ?? '');
    const lastStart = async () => (await project.readLedger(CULPRIT.ledger)).at(-1)?.[1];
    const owed = await lastStart();
    let last: Json;
    await waitUntil(
      'what is owed after the last crash',
      async () => {
        last = (await read(CULPRIT.ledger).catch(() => [])).find(({ dueAt }) => dueAt === owed);
        return last?.state === 'succeeded';
      },
      90_000,
    );

    const figures = crashes.map((crash) => `${crash.at.toFixed(1)} s`).join(', ');
    const restarts = crashes.map((crash) => crash.answersAt - crash.at);
    console.log(`${crashes.length} crashes at ${figures}`);
    console.log(`restarts: ${restarts.map((length) => length.toFixed(2)).join(', ')} s`);
    assert.ok(Math.max(...restarts) <= 15, 'inconclusive: a restart took too long');
    const problems: string[] = [];
    const check = (isMet: boolean, what: string) => {
      if (!isMet) problems.push(what);
    };

    for (const { ledger, period, seconds, atLeast } of HEALTHY) {
      const history = await read(ledger);
      const results = new Map<number, number>();
      let latest = 0;
      for (const { type, dueAt, state, attempts } of history) {
        if (type !== 'occurrence' || at(Date.parse(dueAt)) >= WINDOW_S) continue;
        const due = at(Date.parse(dueAt));
        check(state === 'succeeded', `${ledger}, due at ${due} s: ${state}`);
        const saved = at(Date.parse(attempts.at(-1).endedAt));
        results.set(due, saved);
        latest = Math.max(latest, saved - due);
        const limit = SPARE_S + seconds;
        check(saved - due <= limit, `${ledger}, due at ${due} s: ${saved - due} s, not ${limit}`);
      }
      console.log(`${ledger}: ${results.size} results, the latest after ${latest.toFixed(2)} s`);
      const dueUntil = (from: number, until: number) =>
        Array.from({ length: Math.ceil(until / period) }, (_, index) => index * period).filter(
          (due) => due >= from,
        );
      const isSkipped = (due: number) =>
        history.some(
          ({ type, firstDueAt, lastDueAt }) =>
            type === 'skipped' &&
            at(Date.parse(firstDueAt)) <= due &&
            due <= at(Date.parse(lastDueAt)),
        );
      for (const due of dueUntil(0, WINDOW_S)) {
        check(results.has(due) !== isSkipped(due), `${ledger}, due at ${due} s: lost or both`);
      }

      if (atLeast) {
        const counted = dueUntil(atLeast.from, atLeast.until);
        const missing = counted.filter((due) => !results.has(due));
        const isTwoInARow = missing.some((due) => missing.includes(due + period));
        check(
          counted.length - missing.length >= atLeast.results,
          `${ledger}: missing ${missing.join(', ')}`,
        );
        check(!isTwoInARow, `${ledger}: two in a row are missing: ${missing.join(', ')}`);
      }

      // The limits for the first 40 s.
      const saved = [...results.values()].filter((time) => time <= 40).sort((a, b) => a - b);
      check((saved[0] ?? Infinity) <= 25, `${ledger}: the first result at ${saved[0]} s`);
      for (const [due, time] of results) {
        if (due <= 15) check(time - due <= 25, `${ledger}, due at ${due} s: ${time - due} s`);
      }
      if (!atLeast) continue;
      const gaps = [...saved, 40].map((time, index) => time - (saved[index - 1] ?? 0));
      check(Math.max(...gaps) <= 25, `${ledger}: ${Math.max(...gaps)} s without a result`);
      const early = dueUntil(0, 40);
      check(saved.length >= Math.floor((early.length + 1) / 2), `${ledger}: ${saved.length} by 40`);
      const tail = early.filter((due) => due >= atLeast.from);
      const done = tail.filter((due) => (results.get(due) ?? Infinity) <= 40);
      check(done.length >= tail.length - 1, `${ledger}: only ${done.join(', ')} by 40 s`);
    }

    const starts = (await readStarts()).map(at);
    assert.ok(crashes.length > 0 && starts.length > crashes.length);
    for (const [index, crash] of crashes.entries()) {
      const trouble = crash.at - (crashes[0]?.at ?? 0);
      const down = restarts.slice(0, index).reduce((sum, length) => sum + length, 0);
      const wait = (starts[index + 1] ?? Infinity) - crash.answersAt;
      const limit = Math.max(25, trouble - down);
      check(wait <= limit, `after crash ${index + 1}: next start after ${wait} s, not ${limit} s`);
    }
    const { startedAt, endedAt } = last.attempts.at(-1);
    check(Date.parse(endedAt) - Date.parse(startedAt) <= 5_000, 'the last result took too long');
    const states = last.attempts.slice(0, -1).map(({ state }: Json) => state);
    check(
      states.every((state: string) => state === 'interrupted'),
      states.join(', '),
    );
    assert.deepEqual(problems, []);
  });
});
