import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { describe, test } from 'node:test';
import {
  afterAcceptance,
  afterResume,
  afterSuccess,
  chooseStarts,
  isHeld,
  isSuspect,
  judgeInterruptions,
  type Trouble,
} from '../../src/crash-loops.ts';

const NONE: Trouble = {
  strikes: 0,
  interruptions: 0,
  since: null,
  lastInterruptedAt: null,
  lastRunMs: null,
  deadline: null,
  heldUntil: null,
};
const HOUR_MS = 3_600_000;
const around = { lives: [], longestLimitMs: HOUR_MS, othersHeldUntil: [] };

/** One interruption after the other, each 1 s after a start and followed by a restart of 1 s. */
function interrupt(times: number, longestLimitMs = HOUR_MS): { trouble: Trouble; now: number } {
  let trouble = NONE;
  let now = 0;
  for (let count = 0; count < times; count += 1) {
    const startedAt = Math.max(now, trouble.heldUntil ?? 0);
    const one = { trouble, startedAt };
    const diedAt = startedAt + 1_000;
    now = diedAt + 1_000;
    const judged = judgeInterruptions([one], { ...around, longestLimitMs, diedAt, now }).get(one);
    assert.ok(judged);
    trouble = judged;
  }
  return { trouble, now };
}

describe('crash loops', () => {
  test('the wait grows with each interruption, and never beyond the trouble', () => {
    const waits = Array.from({ length: 9 }, (_, index) => {
      const { trouble, now } = interrupt(index + 1);
      return trouble.heldUntil === null ? 0 : (trouble.heldUntil - now) / 1_000;
    });
    assert.deepEqual(waits.slice(0, 5), [0, 0, 5, 10, 20]);
    for (const [index, wait] of waits.slice(5).entries()) {
      const { trouble } = interrupt(index + 6);
      const troubleMs = (trouble.lastInterruptedAt ?? 0) - (trouble.since ?? 0);
      assert.ok(wait * 1_000 <= Math.max(25_000, troubleMs), `${wait} s`);
    }
  });

  test('nobody waits longer than decided, also if all time limits are short', () => {
    // 25 s, or the longest time limit and 15 s. Waits for others are included.
    for (const [limitS, longestS] of [
      [1, 25],
      [10, 25],
      [14, 29],
      [15, 30],
      [60, 75],
    ] as const) {
      for (let times = 2; times <= 12; times += 1) {
        const { trouble, now } = interrupt(times, limitS * 1_000);
        const one = { trouble, isRetry: false };
        const chosen = chooseStarts([one], { now: now + longestS * 1_000, isSuspectRunning: true });
        assert.deepEqual(chosen, [one], `limit ${limitS} s, ${times} interruptions`);
      }
    }
  });

  test('if several suspects ran, the one that started first gets no strike', () => {
    const suspect = interrupt(2).trouble;
    const [first, second] = [
      { trouble: suspect, startedAt: 100_000 },
      { trouble: suspect, startedAt: 101_000 },
    ];
    const bystander = { trouble: NONE, startedAt: 90_000 };
    const judged = judgeInterruptions([second, bystander, first], {
      ...around,
      diedAt: 102_000,
      now: 103_000,
    });
    const strikes = [first, second, bystander].map((one) => judged.get(one)?.strikes);
    assert.deepEqual(strikes, [2, 3, 0]);
    const interruptions = [first, second, bystander].map((one) => judged.get(one)?.interruptions);
    assert.deepEqual(interruptions, [3, 3, 1], 'all of them are shown');
  });

  test('one suspect starts at a time, and it holds up nobody else', () => {
    const { trouble, now } = interrupt(2);
    const long = { id: 'long', trouble: { ...trouble, lastRunMs: 9_000 }, isRetry: false };
    const short = { id: 'short', trouble, isRetry: false };
    const other = { id: 'other', trouble: NONE, isRetry: false };
    const choose = (isSuspectRunning: boolean, at = now) =>
      chooseStarts([long, other, short], { now: at, isSuspectRunning }).map(({ id }) => id);
    assert.deepEqual(choose(false), ['other', 'short']);
    assert.deepEqual(choose(true), ['other']);
    assert.deepEqual(choose(true, trouble.deadline ?? 0), ['long', 'other', 'short']);
  });

  test('a planned retry and a resume do not wait', () => {
    const { trouble, now } = interrupt(4);
    assert.ok(isHeld({ trouble, isRetry: false }, now));
    assert.ok(!isHeld({ trouble, isRetry: true }, now));
    const resumed = { trouble: afterResume(trouble, now), isRetry: false };
    assert.deepEqual(chooseStarts([resumed], { now, isSuspectRunning: true }), [resumed]);
  });

  test('a success at the first attempt clears the strikes, a recovery does not', () => {
    const { trouble } = interrupt(4);
    const endedAt = 200_000;
    const recovered = afterSuccess(trouble, { ...around, endedAt, isFirstAttempt: false });
    assert.ok(isSuspect(recovered));
    assert.equal(recovered.heldUntil, endedAt + 10_000, 'the next due time waits as well');
    // Many crashes in a short time, for example after resumes: 25 s at most.
    const short = { ...trouble, strikes: 8, since: 0, lastInterruptedAt: 12_000 };
    const longest = afterSuccess(short, { ...around, endedAt, isFirstAttempt: false });
    assert.equal(longest.heldUntil, endedAt + 25_000);
    const cleared = afterSuccess(recovered, { ...around, endedAt, isFirstAttempt: true });
    assert.deepEqual([cleared.strikes, cleared.interruptions, cleared.heldUntil], [0, 0, null]);
    assert.notEqual(cleared.since, null, 'it can still be the same trouble');
    const late = { ...around, endedAt: 2 * HOUR_MS, isFirstAttempt: true };
    assert.equal(afterSuccess(cleared, late).since, null);
  });

  test('every rule decides like the version that was measured', () => {
    // Recorded from docs/evidence/q08-crash-loop/measured/app/policy.mjs with MODE=r3d. For time
    // limits under 15 s, that one waits up to 5 s too long. See the test above for those.
    const file = new URL('crash-loops.measured.json', import.meta.url);
    const cases = JSON.parse(readFileSync(file, 'utf8'));
    const rules: Record<string, (first: any, second: any) => unknown> = {
      judgeInterruptions: (list, given) => [...judgeInterruptions(list, given).values()],
      afterAcceptance,
      afterSuccess,
      chooseStarts: (list, given) => chooseStarts<any>(list, given).map(({ id }) => id),
    };
    assert.ok(cases.length > 50);
    for (const [index, { rule, input, expected }] of cases.entries()) {
      assert.deepEqual(rules[rule]?.(input[0], input[1]), expected, `case ${index}, ${rule}`);
    }
  });
});
