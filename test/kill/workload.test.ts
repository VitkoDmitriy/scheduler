import assert from 'node:assert/strict';
import { appendFile } from 'node:fs/promises';
import { availableParallelism, loadavg } from 'node:os';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from '../integration/compose-project.ts';

// Workload A of docs/evidence/q08-crash-loop/criterion-v7.1.md, with the limits decided there. They
// belong to one experiment and are no promise. Everything is due at second 0.

/** From then on, nobody kills the service any more. */
const WINDOW_S = 60;
const SPARE_S = 15;
/** Each result, however unlucky the order of the suspects is. */
const HARD_LIMIT_S = 25;
/** The only one that may be missed, with a warning. A slow machine adds each restart to it. */
const TARGET = { ledger: 'medium', seconds: 17 };
/** Fewer would not show the protection. Without it, 40 and 41 were measured. */
const CRASHES = { fewest: 5, most: 10 };
/** After the third, fourth and fifth interruption that counts against a schedule. */
const WAITS_S = [0, 0, 5, 10, 20];
const HEALTHY = [
  { ledger: 'fast', period: 2, seconds: 0.2, atLeast: { from: 26, until: 60, results: 14 } },
  { ledger: 'medium', period: 6, seconds: 2, atLeast: { from: 30, until: 56, results: 4 } },
  { ledger: 'long', period: 30, seconds: 10 },
];
const CULPRIT = { ledger: 'culprit', period: 3, seconds: 2 };

/** What the answers have shown about one result, in seconds. */
interface Sight {
  /** When the first answer with the success was there. It was saved before. */
  seenAt: number;
  /** When the last question was asked that was answered without it. It was saved later. */
  missingAt: number;
}

interface Shown {
  readonly interruptions: number;
  readonly isSuspect: boolean;
  readonly until: number | null;
}

/** What `GET /schedules` said after a crash. */
interface AfterCrash {
  readonly at: number;
  readonly answersAt: number;
  /** For each ledger, and with the shown end of its wait. */
  readonly shown: Map<string, Shown>;
}

/** In time only if an answer proves it. Also "inconclusive" is a problem, but with its own name. */
function describeLate(sight: Sight, due: number, limit: number): string | undefined {
  const [seen, missing] = [sight.seenAt - due, sight.missingAt - due];
  if (seen <= limit) return undefined;
  const between = `saved between ${missing.toFixed(2)} and ${seen.toFixed(2)} s after it`;
  return missing > limit
    ? `${between}, the limit is ${limit} s`
    : `inconclusive: ${between}, the limit is ${limit} s`;
}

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
    const nameOf = new Map([...ids].map(([ledger, id]) => [id, ledger]));
    const load = [loadavg()[0] ?? NaN];

    // The end of a command is not the moment at which its result is saved. So the history is looked
    // at all the time.
    const sights = new Map(HEALTHY.map(({ ledger }) => [ledger, new Map<number, Sight>()]));
    const look = async (ledger: string) => {
      const askedAt = at(Date.now());
      const { status, body } = await project.get(`/schedules/${ids.get(ledger)}/history?limit=100`);
      if (status !== 200) return;
      const seenAt = at(Date.now());
      const ofLedger = sights.get(ledger);
      for (const { type, dueAt, state } of body.entries) {
        if (type !== 'occurrence') continue;
        const due = at(Date.parse(dueAt));
        const sight = ofLedger?.get(due) ?? { seenAt: Infinity, missingAt: due };
        if (state !== 'succeeded') sight.missingAt = askedAt;
        else if (sight.seenAt === Infinity) sight.seenAt = seenAt;
        ofLedger?.set(due, sight);
      }
    };
    let isLooking = true;
    const looking = Promise.all(
      HEALTHY.map(async ({ ledger }) => {
        for (; isLooking; await sleep(50)) await look(ledger);
      }),
    );

    const crashes: AfterCrash[] = [];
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
      const { status, body } = await project.get('/schedules');
      assert.equal(status, 200);
      const shown = new Map(
        body.schedules.map(({ id, interruptions, isSuspect, waitsAfterInterruptions }: Json) => {
          const until = waitsAfterInterruptions?.until;
          const end = until ? at(Date.parse(until)) : null;
          return [nameOf.get(id), { interruptions, isSuspect, until: end }];
        }),
      ) as AfterCrash['shown'];
      crashes.push({ at: at(killedAt), answersAt: at(answersAt), shown });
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

    const isInWindow = ({ type, dueAt }: Json) =>
      type === 'occurrence' && at(Date.parse(dueAt)) < WINDOW_S;
    await waitUntil('the results of all that was due in the window', async () => {
      const all = await Promise.all(HEALTHY.map(({ ledger }) => read(ledger)));
      return all.flat().filter(isInWindow).every(hasEnded);
    });
    await sleep(500); // Every result has been looked at once more.
    isLooking = false;
    await looking;
    load.push(loadavg()[0] ?? NaN);

    const figures = crashes.map((crash) => `${crash.at.toFixed(1)} s`).join(', ');
    const restarts = crashes.map((crash) => crash.answersAt - crash.at);
    console.log(`${crashes.length} crashes at ${figures}`);
    assert.ok(Math.max(...restarts) <= 15, 'inconclusive: a restart took too long');
    const { fewest, most } = CRASHES;
    const problems: string[] = [];
    const check = (isMet: boolean, what: string) => {
      if (!isMet) problems.push(what);
    };

    check(
      crashes.length >= fewest && crashes.length <= most,
      `${crashes.length} crashes, not ${fewest} to ${most}`,
    );
    const table: string[] = [];
    const target = { slowest: 0, missed: [] as string[] };
    for (const { ledger, period, seconds, atLeast } of HEALTHY) {
      const history = await read(ledger);
      const results = new Map<number, Sight>();
      for (const { dueAt, state } of history.filter(isInWindow)) {
        const due = at(Date.parse(dueAt));
        check(state === 'succeeded', `${ledger}, due at ${due} s: ${state}`);
        const sight = sights.get(ledger)?.get(due) ?? { seenAt: Infinity, missingAt: due };
        results.set(due, sight);
        const isTarget = ledger === TARGET.ledger;
        const limit = isTarget ? HARD_LIMIT_S : SPARE_S + seconds;
        const late = describeLate(sight, due, limit);
        check(!late, `${ledger}, due at ${due} s: ${late}`);
        const missed = isTarget && describeLate(sight, due, TARGET.seconds);
        if (missed) target.missed.push(`due at ${due} s: ${missed}`);
      }
      const delays = [...results].map(([due, { seenAt }]) => seenAt - due);
      const slowest = Math.max(...delays);
      if (ledger === TARGET.ledger) target.slowest = slowest;
      const limits = ledger === TARGET.ledger ? `${TARGET.seconds}, at most ${HARD_LIMIT_S}` : '';
      table.push(
        `| ${ledger} | ${results.size} | ${slowest.toFixed(2)} s | ${limits || SPARE_S + seconds} s |`,
      );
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

      // The limits for the first 40 s. Only what was certainly saved by then counts.
      const saved = [...results.values()]
        .filter(({ seenAt }) => seenAt <= 40)
        .sort((one, other) => one.seenAt - other.seenAt);
      const first = saved[0]?.seenAt ?? Infinity;
      check(first <= 25, `${ledger}: the first result at ${first} s`);
      for (const [due, sight] of results) {
        const late = due <= 15 && describeLate(sight, due, 25);
        check(!late, `${ledger}, due at ${due} s: ${late}`);
      }
      if (!atLeast) continue;
      // From the earliest moment at which one can have been saved to the latest one of the next.
      const gaps = [...saved.map(({ seenAt }) => seenAt), 40].map(
        (time, index) => time - (saved[index - 1]?.missingAt ?? 0),
      );
      check(Math.max(...gaps) <= 25, `${ledger}: ${Math.max(...gaps)} s without a result`);
      const early = dueUntil(0, 40);
      check(saved.length >= Math.floor((early.length + 1) / 2), `${ledger}: ${saved.length} by 40`);
      const tail = early.filter((due) => due >= atLeast.from);
      const done = tail.filter((due) => (results.get(due)?.seenAt ?? Infinity) <= 40);
      check(done.length >= tail.length - 1, `${ledger}: only ${done.join(', ')} by 40 s`);
    }

    const starts = (await readStarts()).map(at);
    assert.ok(starts.length > crashes.length);
    for (const [index, crash] of crashes.entries()) {
      const trouble = crash.at - (crashes[0]?.at ?? 0);
      const down = restarts.slice(0, index).reduce((sum, length) => sum + length, 0);
      const wait = (starts[index + 1] ?? Infinity) - crash.answersAt;
      const limit = Math.max(25, trouble - down);
      check(wait <= limit, `after crash ${index + 1}: next start after ${wait} s, not ${limit} s`);
    }

    // The waits grow. Each counts from the moment at which the service records the interruption:
    // after the kill, and before its log says so.
    const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'scheduler');
    const recorded = log
      .split('\n')
      .filter((line) => line.includes('"an earlier process was interrupted"'))
      .map((line) => at(JSON.parse(line).time));
    assert.equal(recorded.length, crashes.length, 'each crash has interrupted a command');
    const eventsOf = new Map<string, number[]>();
    for (const { ledger } of HEALTHY) {
      const lines = await project.readLedger(ledger);
      eventsOf.set(
        ledger,
        lines.map(([time]) => at(Number(time))),
      );
    }
    const waits: string[] = [];
    let counted = 0;
    for (const [index, { at: killedAt, shown }] of crashes.entries()) {
      const before = crashes[index - 1]?.shown;
      const others = HEALTHY.map(({ ledger }) => ledger).filter((ledger) => {
        const earlier = before?.get(ledger);
        const { interruptions = 0 } = shown.get(ledger) ?? {};
        return earlier?.isSuspect && interruptions > earlier.interruptions;
      });
      const started = starts[index] ?? NaN;
      // The rule for several suspects: the one that has started first gets off.
      const later = others.filter((ledger) =>
        eventsOf.get(ledger)?.some((time) => time > started && time <= killedAt),
      );
      const until = shown.get(CULPRIT.ledger)?.until ?? null;
      const what = `the wait after crash ${index + 1}`;
      if (until === null && counted >= 2 && later.length > 0) {
        waits.push(`none, because ${later.join(' and ')} started later`);
        continue;
      }
      counted += 1;
      const wait = WAITS_S[counted - 1];
      if (wait === undefined) {
        waits.push(until === null ? 'none' : `until ${until.toFixed(1)} s`);
        continue;
      }
      if (wait === 0) {
        waits.push('0 s');
        check(until === null, `${what} is not 0 s`);
        continue;
      }
      if (until === null) {
        waits.push('none');
        check(false, `${what} is missing, it should be ${wait} s`);
        continue;
      }
      const from = until - wait;
      const isFull = from >= killedAt && from <= (recorded[index] ?? NaN);
      // The rule for long waits: they end together with the one of somebody else, but not under 10 s.
      const together = HEALTHY.find(({ ledger }) => shown.get(ledger)?.until === until);
      const isShorter = wait > 10 && together && until >= killedAt + 10;
      waits.push(isFull ? `${wait} s` : `ends together with ${together?.ledger}`);
      check(isFull || Boolean(isShorter), `${what} ends at ${until} s, it should be ${wait} s`);
      const next = starts[index + 1] ?? NaN;
      check(next >= until, `${what} ends at ${until} s, but the start came at ${next} s`);
    }
    check(counted >= 3, `only ${counted} crashes counted against the culprit, so no wait was seen`);

    const { startedAt, endedAt } = last.attempts.at(-1);
    check(Date.parse(endedAt) - Date.parse(startedAt) <= 5_000, 'the last result took too long');
    const states = last.attempts.slice(0, -1).map(({ state }: Json) => state);
    check(
      states.every((state: string) => state === 'interrupted'),
      states.join(', '),
    );

    const report = [
      `| Schedule | Results | Slowest, from the due time to the saved result | Limit |`,
      `|---|---|---|---|`,
      ...table,
      '',
      `- ${crashes.length} crashes at ${figures}`,
      `- Restarts: ${restarts.map((length) => length.toFixed(2)).join(', ')} s`,
      `- Waits of the crashing schedule: ${waits.join('; ')}`,
      `- Load of the machine: ${load.map((value) => value.toFixed(1)).join(' before, ')} after, ` +
        `with ${availableParallelism()} processors`,
      `- Target of ${TARGET.seconds} s: ${target.missed.length > 0 ? `MISSED, ${target.missed.join('; ')}` : 'met'}`,
      `- Everything else: ${problems.length > 0 ? `FAILED, ${problems.join('; ')}` : 'met'}`,
      '',
    ].join('\n');
    console.log(report);
    const summary = process.env['GITHUB_STEP_SUMMARY'];
    if (summary)
      await appendFile(
        summary,
        `### Workload A: a schedule that keeps crashing the service\n\n${report}\n`,
      );
    if (target.missed.length > 0) {
      console.log(
        `::warning title=Workload A::${TARGET.ledger} had its slowest result after ` +
          `${target.slowest.toFixed(2)} s. The target is ${TARGET.seconds} s, the limit ${HARD_LIMIT_S} s.`,
      );
    }
    assert.deepEqual(problems, []);
  });
});
