import assert from 'node:assert/strict';
import { test } from 'node:test';
import { findCronProblem, isTimeZone } from '../../src/cron.ts';
import {
  countDueTimes,
  DueTimeCount,
  latestDueTime,
  nextDueTime,
  type DueRule,
} from '../../src/due-times.ts';

const utc = (time: string) => new Date(`2026-${time}:00.000Z`);

/**
 * Every due time between two moments, worked out by hand in UTC from the time zone data and not
 * with the library. The clocks change on 29 March and 25 October in Berlin (01:00 UTC), on 8 March
 * (07:00 UTC) and 1 November (06:00 UTC) in New York, on 4 April (15:00 UTC) and 3 October (15:30
 * UTC) by 30 minutes on Lord Howe, and on 29 March (01:00 UTC) in Nuuk.
 */
const CASES: {
  name: string;
  timezone: string;
  cron: string;
  from: string;
  to: string;
  due: string[];
}[] = [
  {
    name: 'Berlin, spring, a fixed time that is missing runs after the gap',
    timezone: 'Europe/Berlin',
    cron: '30 2 * * *',
    from: '03-28T00:00',
    to: '03-30T12:00',
    due: ['03-28T01:30', '03-29T01:00', '03-30T00:30'],
  },
  {
    name: 'Berlin, spring, two fixed times that are missing run once',
    timezone: 'Europe/Berlin',
    cron: '0,30 2 * * *',
    from: '03-28T00:00',
    to: '03-30T12:00',
    due: ['03-28T01:00', '03-28T01:30', '03-29T01:00', '03-30T00:00', '03-30T00:30'],
  },
  {
    name: 'Berlin, spring, a step follows the clock and has no run',
    timezone: 'Europe/Berlin',
    cron: '*/30 2 * * *',
    from: '03-28T00:00',
    to: '03-30T12:00',
    due: ['03-28T01:00', '03-28T01:30', '03-30T00:00', '03-30T00:30'],
  },
  {
    name: 'Berlin, autumn, a fixed time runs the first time only',
    timezone: 'Europe/Berlin',
    cron: '30 2 * * *',
    from: '10-24T00:00',
    to: '10-26T12:00',
    due: ['10-24T00:30', '10-25T00:30', '10-26T01:30'],
  },
  {
    name: 'Berlin, autumn, two fixed times run once each',
    timezone: 'Europe/Berlin',
    cron: '0,30 2 * * *',
    from: '10-24T12:00',
    to: '10-26T12:00',
    due: ['10-25T00:00', '10-25T00:30', '10-26T01:00', '10-26T01:30'],
  },
  {
    name: 'Berlin, autumn, a step follows the clock and has four runs',
    timezone: 'Europe/Berlin',
    cron: '*/30 2 * * *',
    from: '10-24T12:00',
    to: '10-26T12:00',
    due: ['10-25T00:00', '10-25T00:30', '10-25T01:00', '10-25T01:30', '10-26T01:00', '10-26T01:30'],
  },
  {
    name: 'New York, spring, a fixed time that is missing runs after the gap',
    timezone: 'America/New_York',
    cron: '30 2 * * *',
    from: '03-07T00:00',
    to: '03-09T12:00',
    due: ['03-07T07:30', '03-08T07:00', '03-09T06:30'],
  },
  {
    name: 'New York, spring, two fixed times that are missing run once',
    timezone: 'America/New_York',
    cron: '0,30 2 * * *',
    from: '03-07T00:00',
    to: '03-09T12:00',
    due: ['03-07T07:00', '03-07T07:30', '03-08T07:00', '03-09T06:00', '03-09T06:30'],
  },
  {
    name: 'New York, spring, a step follows the clock and has no run',
    timezone: 'America/New_York',
    cron: '*/30 2 * * *',
    from: '03-07T00:00',
    to: '03-09T12:00',
    due: ['03-07T07:00', '03-07T07:30', '03-09T06:00', '03-09T06:30'],
  },
  {
    name: 'New York, autumn, 02:30 is after the repeated hour',
    timezone: 'America/New_York',
    cron: '30 2 * * *',
    from: '10-31T00:00',
    to: '11-02T12:00',
    due: ['10-31T06:30', '11-01T07:30', '11-02T07:30'],
  },
  {
    name: 'New York, autumn, two fixed times in the repeated hour run once each',
    timezone: 'America/New_York',
    cron: '0,30 1 * * *',
    from: '10-31T12:00',
    to: '11-02T12:00',
    due: ['11-01T05:00', '11-01T05:30', '11-02T06:00', '11-02T06:30'],
  },
  {
    name: 'New York, autumn, a step in the repeated hour has four runs',
    timezone: 'America/New_York',
    cron: '*/30 1 * * *',
    from: '10-31T12:00',
    to: '11-02T12:00',
    due: ['11-01T05:00', '11-01T05:30', '11-01T06:00', '11-01T06:30', '11-02T06:00', '11-02T06:30'],
  },
  {
    name: 'Lord Howe, spring, 30 minutes are missing',
    timezone: 'Australia/Lord_Howe',
    cron: '15 2 * * *',
    from: '10-02T00:00',
    to: '10-05T00:00',
    due: ['10-02T15:45', '10-03T15:30', '10-04T15:15'],
  },
  {
    name: 'Lord Howe, autumn, a fixed time in the repeated 30 minutes runs once',
    timezone: 'Australia/Lord_Howe',
    cron: '45 1 * * *',
    from: '04-03T00:00',
    to: '04-06T00:00',
    due: ['04-03T14:45', '04-04T14:45', '04-05T15:15'],
  },
  {
    name: 'Lord Howe, autumn, a step has the repeated 30 minutes twice',
    timezone: 'Australia/Lord_Howe',
    cron: '*/15 1 * * *',
    from: '04-04T00:00',
    to: '04-05T00:00',
    due: ['04-04T14:00', '04-04T14:15', '04-04T14:30', '04-04T14:45', '04-04T15:00', '04-04T15:15'],
  },
  {
    name: 'Nuuk, spring, the known exception: the gap ends at midnight, so this day has no run',
    timezone: 'America/Nuuk',
    cron: '15 23 * * *',
    from: '03-27T12:00',
    to: '03-30T12:00',
    due: ['03-28T01:15', '03-30T00:15'],
  },
];

for (const { name, timezone, cron, from, to, due } of CASES) {
  test(`${name}: ${cron}`, () => {
    const rule: DueRule = { cron, timezone };
    const expected = due.map(utc);

    const forwards: Date[] = [];
    let next = nextDueTime(rule, utc(from));
    while (next <= utc(to)) {
      forwards.push(next);
      next = nextDueTime(rule, next);
    }
    assert.deepEqual(forwards, expected);

    // Backwards, as after an outage: the latest one is always the last of the same sequence.
    const backwards: Date[] = [];
    let latest = latestDueTime(rule, utc(to));
    while (latest && latest > utc(from)) {
      backwards.unshift(latest);
      latest = latestDueTime(rule, new Date(latest.getTime() - 1));
    }
    assert.deepEqual(backwards, expected);
    const range = { after: utc(from), upTo: utc(to) };
    const counting = new DueTimeCount(rule, range);
    counting.continue(Infinity);
    assert.equal(counting.count, expected.length);
    // On a busy machine it can take too long to wait for it. But it is never a wrong number.
    assert.ok([expected.length, null].includes(countDueTimes(rule, range)));

    for (const [index, dueAt] of expected.entries()) {
      const previous = expected[index - 1];
      const following = expected[index + 1];
      const beside = (ms: number) => new Date(dueAt.getTime() + ms);
      assert.deepEqual(latestDueTime(rule, dueAt), dueAt);
      assert.deepEqual(latestDueTime(rule, beside(1)), dueAt);
      assert.deepEqual(nextDueTime(rule, beside(-1)), dueAt);
      if (previous) assert.deepEqual(latestDueTime(rule, beside(-1)), previous);
      if (following) {
        assert.deepEqual(nextDueTime(rule, dueAt), following);
        assert.deepEqual(nextDueTime(rule, beside(1)), following);
      }
    }
  });
}

test('a long count is not finished at once, and complete after enough pieces', () => {
  const everyMinute: DueRule = { cron: '* * * * *', timezone: 'Europe/Berlin' };
  // 30 days across the change of the clocks, which changes nothing about minutes.
  const range = { after: utc('03-10T00:00'), upTo: utc('04-09T00:00') };
  assert.equal(countDueTimes(everyMinute, range), null);
  const counting = new DueTimeCount(everyMinute, range);
  let pieces = 0;
  while (!counting.isComplete) {
    counting.continue(10);
    pieces += 1;
  }
  assert.equal(counting.count, 30 * 24 * 60);
  assert.ok(pieces > 5, `${pieces} pieces`);
});

test('expressions with five fields of numbers, *, lists, ranges and steps are accepted', () => {
  for (const cron of [
    '0 2 * * *',
    '*/5 * * * *',
    '0,30 9-17 * * 1-5',
    '0 0 1 * *',
    '0 0 * * 0',
    '0 0 * * 7',
    '0 0 29 2 *',
    '1-59/2 * * * *',
  ]) {
    assert.equal(findCronProblem(cron), undefined, cron);
  }
});

test('everything else is refused and the message says what is allowed', () => {
  // Nothing of the library, which allows six and seven fields too.
  const onlyFive = /^must have five fields [^:]*$/;
  const cases: [cron: string, message: RegExp][] = [
    ['0 0 * * 1foo', /five fields/],
    ['0 0 * * MON-FRI', /five fields/],
    ['@daily', /five fields/],
    ['0 0 0 * * *', onlyFive],
    ['0 0 * *', onlyFive],
    ['', onlyFive],
    ['0 0 L * *', /five fields/],
    ['0 0 15W * *', /five fields/],
    ['0 0 * * 1#2', /five fields/],
    ['0 0 ? * *', /five fields/],
    ['0\t0 * * *', /five fields/],
    ['60 * * * *', /five fields.*60/],
    ['*/0 * * * *', /five fields/],
    ['5-1 * * * *', /five fields/],
    ['0 0 1 * 1', /both the day of month and the day of week/],
    ['0 0 */2 * 1-5', /both the day of month and the day of week/],
    ['0 0 31 2 *', /never/],
  ];
  for (const [cron, message] of cases) assert.match(findCronProblem(cron) ?? '', message, cron);
});

test('a time zone is UTC or a name with its area', () => {
  for (const name of [
    'UTC',
    'Europe/Kyiv',
    'America/Nuuk',
    'America/Argentina/Buenos_Aires',
    'America/Port-au-Prince',
  ]) {
    assert.ok(isTimeZone(name), name);
  }
  for (const name of [
    'EST',
    '+02:00',
    'Etc/GMT+2',
    'Etc/UTC',
    'GMT',
    'CET',
    'Europe/Nowhere',
    '',
  ]) {
    assert.ok(!isTimeZone(name), name);
  }
});
