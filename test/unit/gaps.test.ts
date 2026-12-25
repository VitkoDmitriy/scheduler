import assert from 'node:assert/strict';
import { test } from 'node:test';
import type { DueRule } from '../../src/due-times.ts';
import { findSkippedRanges } from '../../src/gaps.ts';

// Due every hour on the hour. The example of DESIGN.md (Q03), with a schedule created at 00:00.
const rule: DueRule = { start: at('00:00'), intervalSeconds: 3_600 };

function at(time: string): Date {
  return new Date(`2026-12-24T${time.length === 5 ? `${time}:00.000` : time}Z`);
}

test('nothing is skipped if the accepted due time is the first undecided one', () => {
  const gap = { from: at('02:00'), accepted: at('02:00'), busyUntil: at('01:05') };
  assert.deepEqual(findSkippedRanges(rule, gap), []);
});

test('all due times passed while an earlier occurrence was unfinished: one entry', () => {
  const gap = { from: at('03:00'), accepted: at('05:00'), busyUntil: at('05:30') };
  assert.deepEqual(findSkippedRanges(rule, gap), [{ first: at('03:00'), last: at('04:00') }]);
});

test('no earlier occurrence was unfinished: one entry', () => {
  const expected = [{ first: at('02:00'), last: at('04:00') }];
  const gap = { from: at('02:00'), accepted: at('05:00') };
  assert.deepEqual(findSkippedRanges(rule, { ...gap, busyUntil: null }), expected);
  assert.deepEqual(findSkippedRanges(rule, { ...gap, busyUntil: at('01:10') }), expected);
});

test('the earlier occurrence ended within the gap: one entry for each circumstance', () => {
  const gap = { from: at('03:00'), accepted: at('08:00'), busyUntil: at('05:30') };
  assert.deepEqual(findSkippedRanges(rule, gap), [
    { first: at('03:00'), last: at('05:00') },
    { first: at('06:00'), last: at('07:00') },
  ]);
});

test('a due time at the exact moment of the end no longer passed during the occurrence', () => {
  const gap = { from: at('03:00'), accepted: at('06:00') };
  assert.deepEqual(findSkippedRanges(rule, { ...gap, busyUntil: at('04:00') }), [
    { first: at('03:00'), last: at('03:00') },
    { first: at('04:00'), last: at('05:00') },
  ]);
  assert.deepEqual(findSkippedRanges(rule, { ...gap, busyUntil: at('04:00:00.001') }), [
    { first: at('03:00'), last: at('04:00') },
    { first: at('05:00'), last: at('05:00') },
  ]);
  // Only the accepted due time passed after the end.
  assert.deepEqual(findSkippedRanges(rule, { ...gap, busyUntil: at('05:30') }), [
    { first: at('03:00'), last: at('05:00') },
  ]);
});
