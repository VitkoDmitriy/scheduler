import assert from 'node:assert/strict';
import { test } from 'node:test';
import { upcomingDueTime } from '../../src/schedules.ts';

function at(time: string): Date {
  return new Date(`2026-12-24T${time}:00.000Z`);
}

// Due every hour on the hour. Everything before 12:00 is decided.
const schedule = {
  createdAt: at('00:00'),
  cron: null,
  intervalSeconds: 3_600,
  timezone: 'UTC',
  undecidedFrom: at('12:00'),
};

test('the next due time is the first one after now', () => {
  assert.deepEqual(upcomingDueTime(schedule, at('11:30')), at('12:00'));
  assert.deepEqual(upcomingDueTime(schedule, at('12:00')), at('13:00'));
  assert.deepEqual(upcomingDueTime(schedule, at('14:30')), at('15:00'));
});

test('after the clock went back, it is not one that is already decided', () => {
  assert.deepEqual(upcomingDueTime(schedule, at('10:30')), at('12:00'));
  assert.deepEqual(upcomingDueTime(schedule, at('09:00')), at('12:00'));
});
