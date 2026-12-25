import assert from 'node:assert/strict';
import { test } from 'node:test';
import { countDueTimes, latestDueTime, nextDueTime, type DueRule } from '../../src/due-times.ts';

// Created at 10:00:00.250, every 10 minutes: due at 10:10:00.250, 10:20:00.250, 10:30:00.250 and so on.
const rule: DueRule = { start: at('10:00:00.250'), intervalSeconds: 600 };

function at(time: string): Date {
  return new Date(`2026-12-24T${time}Z`);
}

test('the first due time is one interval after the creation', () => {
  assert.deepEqual(nextDueTime(rule, at('10:00:00.250')), at('10:10:00.250'));
  assert.equal(latestDueTime(rule, at('10:00:00.250')), undefined);
});

test('exactly on a due time, it has passed and the next one follows', () => {
  assert.deepEqual(latestDueTime(rule, at('10:20:00.250')), at('10:20:00.250'));
  assert.deepEqual(nextDueTime(rule, at('10:20:00.250')), at('10:30:00.250'));
});

test('1 ms before a due time, it has not passed', () => {
  assert.deepEqual(latestDueTime(rule, at('10:20:00.249')), at('10:10:00.250'));
  assert.deepEqual(nextDueTime(rule, at('10:20:00.249')), at('10:20:00.250'));
  assert.equal(latestDueTime(rule, at('10:10:00.249')), undefined);
});

test('1 ms after a due time, it is still the latest', () => {
  assert.deepEqual(latestDueTime(rule, at('10:20:00.251')), at('10:20:00.250'));
  assert.deepEqual(nextDueTime(rule, at('10:20:00.251')), at('10:30:00.250'));
});

test('a clock before the creation finds the first due time and none that has passed', () => {
  assert.deepEqual(nextDueTime(rule, at('09:00:00.000')), at('10:10:00.250'));
  assert.equal(latestDueTime(rule, at('09:00:00.000')), undefined);
});

test('a range leaves out its beginning and includes its end', () => {
  assert.equal(countDueTimes(rule, { after: at('10:10:00.250'), upTo: at('10:40:00.250') }), 3);
  assert.equal(countDueTimes(rule, { after: at('10:10:00.249'), upTo: at('10:40:00.249') }), 3);
  assert.equal(countDueTimes(rule, { after: at('10:10:00.250'), upTo: at('10:20:00.249') }), 0);
  assert.equal(countDueTimes(rule, { after: at('10:00:00.250'), upTo: at('10:10:00.250') }), 1);
  assert.equal(countDueTimes(rule, { after: at('10:20:00.250'), upTo: at('10:20:00.250') }), 0);
});

test('a gap of 7 days with a due time every second', () => {
  const everySecond: DueRule = { start: at('00:00:00.000'), intervalSeconds: 1 };
  const weekLater = new Date('2026-12-31T00:00:00.400Z');

  assert.deepEqual(latestDueTime(everySecond, weekLater), new Date('2026-12-31T00:00:00.000Z'));
  assert.equal(
    countDueTimes(everySecond, { after: at('00:00:00.000'), upTo: weekLater }),
    7 * 24 * 60 * 60,
  );
});
