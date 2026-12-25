import assert from 'node:assert/strict';
import { test } from 'node:test';
import { planRetry } from '../../src/retries.ts';

test('the wait after the end of a failed attempt starts at 10 s and doubles', () => {
  const failedAt = new Date('2026-12-24T02:00:05.000Z');
  const waits = [1, 2, 3, 4, 5].map((failures) => {
    const { number, plannedAt } = planRetry(failedAt, failures);
    assert.equal(number, failures);
    return (plannedAt.getTime() - failedAt.getTime()) / 1_000;
  });
  assert.deepEqual(waits, [10, 20, 40, 80, 160]);
});
