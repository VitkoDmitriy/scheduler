import assert from 'node:assert/strict';
import { test } from 'node:test';
import { waitsSince } from '../../src/waiting-order.ts';

// The table "Waits since" of DESIGN.md (Q07, places).

function at(time: string): Date {
  return new Date(`2026-12-24T${time}:00.000Z`);
}

test('newly accepted work waits since its due time', () => {
  const work = {
    dueAt: at('11:00'),
    previousEndedAt: at('10:05'),
    interruptedAt: null,
    retryAt: null,
  };
  assert.deepEqual(waitsSince(work), at('11:00'));
  assert.deepEqual(waitsSince({ ...work, previousEndedAt: null }), at('11:00'));
});

test('or since the end of the last run, if that is later', () => {
  const work = {
    dueAt: at('11:00'),
    previousEndedAt: at('11:20'),
    interruptedAt: null,
    retryAt: null,
  };
  assert.deepEqual(waitsSince(work), at('11:20'));
});

test('an interrupted run waits since the start of the interrupted attempt', () => {
  const work = {
    dueAt: at('11:00'),
    previousEndedAt: at('11:20'),
    interruptedAt: at('11:25'),
    retryAt: null,
  };
  assert.deepEqual(waitsSince(work), at('11:25'));
});

test('a retry waits since its planned time', () => {
  const work = { dueAt: at('11:00'), previousEndedAt: at('11:20'), interruptedAt: null };
  assert.deepEqual(waitsSince({ ...work, retryAt: at('11:40') }), at('11:40'));
});
