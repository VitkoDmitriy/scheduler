import assert from 'node:assert/strict';
import { appendFile } from 'node:fs/promises';
import { availableParallelism, loadavg } from 'node:os';
import { after, before, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { isDeepStrictEqual } from 'node:util';
import { ComposeProject, hasEnded, waitUntil, type Json } from '../integration/compose-project.ts';
import {
  CLOCKS_S,
  CULPRIT,
  HARD_LIMIT_S,
  HEALTHY,
  judge,
  TARGET,
  WINDOW_S,
  type AfterCrash,
  type Entry,
  type Recorded,
  type Shown,
  type Sight,
} from './workload-judgement.ts';

// Runs workload A and records it. What it has to show is in workload-judgement.ts.

const ALL = [CULPRIT, ...HEALTHY];

describe('healthy schedules next to one that comes with a crash each time', () => {
  let project: ComposeProject;
  before(async () => {
    project = await ComposeProject.create('test/integration/compose.observer.yaml');
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
  });
  after(() => project.remove(ALL.map(({ ledger }) => ledger)));

  test('they get their results in time, and so does the other one after the last crash', async () => {
    const ids = new Map<string, string>();
    for (const { ledger, seconds } of ALL) {
      const command = `echo "$(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/${ledger}; sleep ${seconds}`;
      ids.set(ledger, (await project.createSchedule({ command, intervalSeconds: 3_600 })).id);
    }
    await project.compose('stop', '--timeout', '5', 'scheduler');
    // Only a preparation: all of them are due at the same moment.
    const zero = Date.now() + 8_000;
    for (const { ledger, period } of ALL) {
      const due = `timestamptz '${new Date(zero).toISOString()}'`;
      const created = `${due} - interval '${period} seconds'`;
      await project.sql(`update schedules set interval_seconds = ${period}, next_due_at = ${due},
        created_at = ${created}, decided_until = ${created} where id = '${ids.get(ledger)}'`);
    }
    await project.compose('start', 'scheduler');
    await project.waitForHealth(200);
    assert.ok(Date.now() < zero, 'inconclusive: the preparation took too long');

    const at = (time: number) => (time - zero) / 1_000;
    const readStarts = async (ledger: string) =>
      (await project.readLedger(ledger)).map(([time, dueTime = '', key = '']) => {
        return { at: at(Number(time)), due: at(Date.parse(dueTime)), dueTime, key };
      });
    const nameOf = new Map([...ids].map(([ledger, id]) => [id, ledger]));
    const load = [loadavg()[0] ?? NaN];

    // The end of a command is not the moment at which its result is saved. So the history is looked
    // at all the time.
    const sights = new Map(ALL.map(({ ledger }) => [ledger, new Map<number, Sight>()]));
    const readings: Promise<void>[] = [];
    // Every occurrence as it was shown last. It stays one for ever, and a success never changes.
    const occurrences = new Map(ALL.map(({ ledger }) => [ledger, new Map<string, Json>()]));
    const compare = (ledger: string, entries: Json[]) => {
      const shown = occurrences.get(ledger);
      for (const [dueAt, earlier] of shown ?? []) {
        const now = entries.find((entry) => entry.type === 'occurrence' && entry.dueAt === dueAt);
        const isKept = now?.acceptedAt === earlier.acceptedAt;
        const isSame = earlier.state !== 'succeeded' || isDeepStrictEqual(now, earlier);
        const sight = sights.get(ledger)?.get(at(Date.parse(dueAt)));
        if (sight && !(isKept && isSame)) sight.changedAt ??= at(Date.now());
      }
      for (const entry of entries) {
        if (entry.type === 'occurrence') shown?.set(entry.dueAt, entry);
      }
    };
    const look = async (ledger: string) => {
      const askedAt = at(Date.now());
      const { status, body } = await project.get(`/schedules/${ids.get(ledger)}/history?limit=100`);
      if (status !== 200) return;
      const seenAt = at(Date.now());
      compare(ledger, body.entries);
      const ofLedger = sights.get(ledger);
      for (const { type, dueAt, state } of body.entries) {
        if (type !== 'occurrence') continue;
        const due = at(Date.parse(dueAt));
        const sight = ofLedger?.get(due) ?? {
          seenAt: Infinity,
          missingAt: due,
          linesAtSuccess: 0,
        };
        if (state !== 'succeeded') sight.missingAt = askedAt;
        else if (sight.seenAt === Infinity) {
          sight.seenAt = seenAt;
          // Only after the answer. Then every later line of this due time is a repetition.
          const reading = project.readLedger(ledger).then(({ length }) => {
            sight.linesAtSuccess = length;
          });
          reading.catch(() => undefined);
          readings.push(reading);
        }
        ofLedger?.set(due, sight);
      }
    };
    let isLooking = true;
    const looking = Promise.all(
      ALL.map(async ({ ledger }) => {
        for (; isLooking; await sleep(50)) await look(ledger);
      }),
    );

    const crashes: Omit<AfterCrash, 'decidedAt'>[] = [];
    // There is no file before the first start. From then on, one that cannot be read is an error.
    let starts: Recorded['starts'] = [];
    await waitUntil('the first start', async () => {
      starts = await readStarts(CULPRIT.ledger).catch(() => []);
      return starts.length > 0;
    });
    while (at(Date.now()) < WINDOW_S) {
      starts = await readStarts(CULPRIT.ledger);
      const start = starts[crashes.length];
      if (start === undefined) {
        await sleep(20);
        continue;
      }
      const kill = await project.prepareQuickKill();
      await sleep((start.at + 1 - at(Date.now())) * 1_000);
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
      ) as Map<string, Shown>;
      crashes.push({ at: at(killedAt), answersAt: at(answersAt), shown });
    }

    const read = async (ledger: string): Promise<Json[]> => project.history(ids.get(ledger) ?? '');
    const owed = (await readStarts(CULPRIT.ledger)).at(-1)?.due ?? NaN;
    let last: Json;
    await waitUntil(
      'what is owed after the last crash',
      async () => {
        last = (await read(CULPRIT.ledger).catch(() => [])).find(
          ({ dueAt }) => at(Date.parse(dueAt)) === owed,
        );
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
    await Promise.all(readings);
    load.push(loadavg()[0] ?? NaN);

    const figures = crashes.map((crash) => `${crash.at.toFixed(1)} s`).join(', ');
    const restarts = crashes.map((crash) => crash.answersAt - crash.at);
    console.log(`${crashes.length} crashes at ${figures}`);
    assert.ok(Math.max(...restarts) <= 15, 'inconclusive: a restart took too long');
    const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'scheduler');
    const decided = log
      .split('\n')
      .filter((line) => line.includes('"an earlier process was interrupted"'))
      .map((line) => at(Date.parse(JSON.parse(line).decidedAt)));
    assert.equal(decided.length, crashes.length, 'each crash has interrupted a command');
    for (const [index, { at: killedAt, answersAt }] of crashes.entries()) {
      const moment = decided[index] ?? NaN;
      assert.ok(moment >= killedAt && moment <= answersAt + CLOCKS_S, 'decided after the kill');
    }
    const readEntry = (entry: Json): Entry =>
      entry.type === 'skipped'
        ? {
            type: 'skipped',
            first: at(Date.parse(entry.firstDueAt)),
            last: at(Date.parse(entry.lastDueAt)),
          }
        : {
            type: 'occurrence',
            due: at(Date.parse(entry.dueAt)),
            state: entry.state,
            attempts: entry.attempts.map(({ state, startedAt }: Json) => {
              return { state, startedAt: at(Date.parse(startedAt)) };
            }),
          };
    const schedules = new Map<string, Recorded>();
    for (const { ledger } of ALL) {
      // Before the file, so that the starts of everything that has ended are in it.
      const history = await read(ledger);
      compare(ledger, history);
      const entries = history.map(readEntry);
      const starts = await readStarts(ledger);
      schedules.set(ledger, {
        id: ids.get(ledger) ?? '',
        entries,
        starts,
        sights: sights.get(ledger) ?? new Map(),
      });
    }
    const { problems, missedTarget, slowest, waits } = judge({
      crashes: crashes.map((crash, index) => ({ ...crash, decidedAt: decided[index] ?? NaN })),
      schedules,
      owed,
    });

    const report = [
      `| Schedule | Results | Slowest, from the due time to the saved result | Limit |`,
      `|---|---|---|---|`,
      ...[...slowest].map(
        ([ledger, { results, seconds, limit }]) =>
          `| ${ledger} | ${results} | ${seconds.toFixed(2)} s | ${limit} s |`,
      ),
      '',
      `- ${crashes.length} crashes at ${figures}`,
      `- Restarts: ${restarts.map((length) => length.toFixed(2)).join(', ')} s`,
      `- Waits of the crashing schedule: ${waits.join('; ')}`,
      `- Load of the machine: ${load.map((value) => value.toFixed(1)).join(' before, ')} after, ` +
        `with ${availableParallelism()} processors`,
      `- Target of ${TARGET.seconds} s: ${missedTarget.length > 0 ? `MISSED, ${missedTarget.join('; ')}` : 'met'}`,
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
    if (missedTarget.length > 0) {
      console.log(
        `::warning title=Workload A::${TARGET.ledger} had its slowest result after ` +
          `${slowest.get(TARGET.ledger)?.seconds.toFixed(2)} s. The target is ${TARGET.seconds} s, the limit ${HARD_LIMIT_S} s.`,
      );
    }
    assert.deepEqual(problems, []);
  });
});
