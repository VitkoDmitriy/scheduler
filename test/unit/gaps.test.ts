import assert from 'node:assert/strict';
import { test } from 'node:test';
import type { DueRule } from '../../src/due-times.ts';
import { findSkippedRange } from '../../src/gaps.ts';

// Due every hour on the hour. The example of DESIGN.md (Q03), with a schedule created at 00:00.
const rule: DueRule = { start: at('00:00'), intervalSeconds: 3_600 };

function at(time: string): Date {
  return new Date(`2026-12-24T${time.length === 5 ? `${time}:00.000` : time}Z`);
}

test('nothing is skipped if the accepted due time is the first undecided one', () => {
  const gap = { first: at('02:00'), before: at('02:00') };
  assert.equal(findSkippedRange(rule, gap), undefined);
});

test('everything before the accepted due time is one gap, whatever happened meanwhile', () => {
  const expected = { first: at('03:00'), last: at('04:00') };
  assert.deepEqual(findSkippedRange(rule, { first: at('03:00'), before: at('05:00') }), expected);
});

test('the end of the gap is exact to the millisecond', () => {
  const first = at('03:00');
  const lastBefore = (before: string) =>
    findSkippedRange(rule, { first, before: at(before) })?.last;
  assert.deepEqual(lastBefore('04:00'), at('03:00'));
  assert.deepEqual(lastBefore('04:00:00.001'), at('04:00'));
});
