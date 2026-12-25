import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Turns } from '../../src/turns.ts';

test('turns of one schedule run one after the other, in the order in which they were asked for', async () => {
  const turns = new Turns();
  const events: string[] = [];
  const first = Promise.withResolvers<void>();

  const one = turns.take('a', async () => {
    events.push('1 begins');
    await first.promise;
    events.push('1 ends');
  });
  const two = turns.take('a', async () => {
    events.push('2');
  });
  const other = turns.take('b', async () => {
    events.push('b');
  });

  await other;
  assert.deepEqual(events, ['1 begins', 'b']);
  first.resolve();
  await Promise.all([one, two]);
  assert.deepEqual(events, ['1 begins', 'b', '1 ends', '2']);
});

test('a turn passes on its result or error, and an error does not stop the next turn', async () => {
  const turns = new Turns();
  const failing = turns.take('a', () => Promise.reject(new Error('broken')));
  const next = turns.take('a', () => Promise.resolve(42));

  await assert.rejects(failing, /broken/);
  assert.equal(await next, 42);
});
