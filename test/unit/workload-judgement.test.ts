import assert from 'node:assert/strict';
import { describe, test } from 'node:test';
import {
  judge,
  unseen,
  type AfterCrash,
  type Entry,
  type Evidence,
  type Recorded,
  type Sight,
  type Start,
} from '../kill/workload-judgement.ts';

// Gives recorded evidence to the judging part of workload A. It is made up, but close to a real run
// with six crashes. All times are in seconds, and everything is due at second 0.

const STARTS = [0.05, 1.55, 3.05, 16.7, 28.3, 49.9];
const WAITS = [0, 0, 5, 10, 20, 40];

type Attempt = Extract<Entry, { type: 'occurrence' }>['attempts'][number];

/** Undefined: skipped. Otherwise when the first answer with the success was there. */
type SeenAt = number | undefined;

interface Changes {
  /** Only what differs from the good run, by due time. */
  readonly medium?: Readonly<Record<number, SeenAt>>;
  /** From the last start of the crashing schedule to its visible result. */
  readonly completedAfter?: number;
  readonly lastStart?: number;
  readonly change?: (evidence: Evidence) => Evidence;
}

/** The last of these attempts has succeeded, all others were interrupted. */
function succeeded(due: number, startedAt: readonly number[]): Entry {
  const attempts = startedAt.map((time, index) => {
    const isLast = index === startedAt.length - 1;
    return { state: isLast ? 'succeeded' : 'interrupted', startedAt: time };
  });
  return { type: 'occurrence', due, dueTime: `T${due}`, state: 'succeeded', attempts };
}

/** What a command writes at its start. */
const line = (ledger: string, at: number, due: number): Start => {
  return { at, due, dueTime: `T${due}`, key: `id-of-${ledger}/T${due}` };
};

function record(
  ledger: string,
  period: number,
  seconds: number,
  seen: readonly SeenAt[],
): Recorded {
  const entries: Entry[] = [];
  const lines: { at: number; due: number; seenAt: number }[] = [];
  for (const [index, seenAt] of seen.entries()) {
    const due = index * period;
    if (seenAt === undefined) {
      entries.push({ type: 'skipped', first: due, last: due });
      continue;
    }
    // In whole milliseconds, like every recorded time.
    const at = Math.round(Math.max(due, seenAt - seconds - 0.05) * 1_000) / 1_000;
    entries.push(succeeded(due, [at]));
    lines.push({ at, due, seenAt });
  }
  const sights = lines.map(({ due, seenAt }, index) => {
    return [due, { seenAt, missingAt: seenAt - 0.07, linesAtSuccess: index + 1 }] as const;
  });
  const starts = lines.map(({ at, due }) => line(ledger, at, due));
  return { id: `id-of-${ledger}`, entries, sights: new Map(sights), starts };
}

function evidence({ medium = {}, completedAfter = 2.1, lastStart = 91.35, change }: Changes = {}) {
  const crashes: AfterCrash[] = STARTS.map((start, index) => {
    const at = start + 1;
    const decidedAt = at + 0.4;
    const until = index < 2 ? null : decidedAt + (WAITS[index] ?? 0);
    const culprit = { interruptions: index + 1, isSuspect: index >= 1, until };
    return { at, answersAt: at + 0.5, decidedAt, shown: new Map([['culprit', culprit]]) };
  });
  const mediumSeen: SeenAt[] = [16.6, undefined, 20.4, 22.6, 26.2, 32.1, 38.2, 44.2, 50.2, 56.1];
  for (const [due, seenAt] of Object.entries(medium)) mediumSeen[Number(due) / 6] = seenAt;
  const fastSeen = Array.from({ length: 30 }, (_, index) => {
    const due = index * 2;
    const crash = crashes.find(({ at }) => due + 0.25 > at && due < at + 0.5);
    return (crash ? crash.at + 0.5 : due) + 0.26;
  });
  const seenAt = lastStart + completedAfter;
  const culprit: Recorded = {
    id: 'id-of-culprit',
    entries: [succeeded(0, [...STARTS, lastStart])],
    sights: new Map([[0, { seenAt, missingAt: seenAt - 0.07, linesAtSuccess: 7 }]]),
    starts: [...STARTS, lastStart].map((at) => line('culprit', at, 0)),
  };
  const schedules = new Map([
    ['culprit', culprit],
    ['fast', record('fast', 2, 0.2, fastSeen)],
    ['medium', record('medium', 6, 2, mediumSeen)],
    ['long', record('long', 30, 10, [14.6, 40.2])],
  ]);
  const complete: Evidence = { crashes, schedules, owed: 0 };
  return change ? change(complete) : complete;
}

/** The same evidence with other records of one schedule. */
const withRecord =
  (ledger: string, change: (recorded: Recorded) => Partial<Recorded>) => (given: Evidence) => {
    const recorded = given.schedules.get(ledger);
    assert.ok(recorded);
    const changed = { ...recorded, ...change(recorded) };
    return { ...given, schedules: new Map([...given.schedules, [ledger, changed]]) };
  };

const problemsOf = (changes: Changes) => judge(evidence(changes)).problems;

describe('the judgement of workload A', () => {
  test('a good run has no problem, also if one result is missing', () => {
    const { problems, missedTarget, waits } = judge(evidence());
    assert.deepEqual([problems, missedTarget], [[], []]);
    assert.deepEqual(waits, ['0 s', '0 s', '5 s', '10 s', '20 s', 'until 91.3 s']);
    assert.deepEqual(problemsOf({ medium: { 48: undefined } }), []);
  });

  test('a target that is missed is only a warning, the limit is not', () => {
    const { problems, missedTarget } = judge(evidence({ medium: { 0: 17.25 } }));
    assert.deepEqual([problems.length, missedTarget.length], [0, 1]);
    const late = { 0: 25.2, 12: undefined, 18: undefined, 24: 27.5 };
    assert.match(problemsOf({ medium: late })[0] ?? '', /medium, due at 0 s.*limit is 25 s/);
  });

  test('a result that was saved after the window does not count for it', () => {
    assert.deepEqual(problemsOf({ medium: { 48: undefined, 54: 61 } }), [
      'medium: missing 48, 54',
      'medium: two in a row are missing: 48, 54',
    ]);
  });

  test('the last result counts from the start to the saved success, not to the end', () => {
    const [problem, ...others] = problemsOf({ completedAfter: 6 });
    assert.match(problem ?? '', /the last result, from its start: saved between 5\.93 and 6\.00 s/);
    assert.deepEqual(others, []);
    // The first line of the command came later than its launch, as the history shows it.
    const change = withRecord('culprit', () => ({ entries: [succeeded(0, [...STARTS, 91.31])] }));
    assert.match(problemsOf({ completedAfter: 4.99, change })[0] ?? '', /the last result, from/);
    // The last question without it was asked in time, so nobody knows.
    assert.match(problemsOf({ completedAfter: 5.03 })[0] ?? '', /inconclusive/);
  });

  test('a start after a visible success', () => {
    const repeat = withRecord('medium', ({ starts }) => ({
      starts: [...starts, line('medium', 51.52, 48)],
    }));
    assert.deepEqual(problemsOf({ change: repeat }), [
      'medium, due at 48 s: started again at 51.52 s, after its success',
      'medium, due at 48 s: a start at 51.52 s without an attempt',
    ]);
  });

  test('a success without a start', () => {
    const remove = withRecord('medium', ({ starts }) => ({
      starts: starts.filter(({ due }) => due !== 54),
    }));
    assert.deepEqual(problemsOf({ change: remove }), [
      'medium, due at 54 s: a success without a start of its own in the file',
    ]);
  });

  describe('of one due time, in the history and in the ledger', () => {
    /** Changes the entry, the sight and the starts of one due time. */
    const story = (
      ledger: string,
      due: number,
      change: (one: { attempts: Attempt[]; starts: Start[]; sight: Sight }) => void,
    ) =>
      problemsOf({
        change: withRecord(ledger, ({ entries, sights, starts }) => {
          const entry = entries.find((one) => one.type === 'occurrence' && one.due === due);
          const all = structuredClone(new Map(sights));
          const sight = all.get(due);
          assert.ok(entry?.type === 'occurrence' && sight);
          const attempts = structuredClone([...entry.attempts]);
          const changed = { attempts, starts: [...starts], sight };
          change(changed);
          // An additional line also counts for every success after it.
          for (const other of all.values()) {
            if (other !== sight) other.linesAtSuccess += changed.starts.length - starts.length;
          }
          return {
            entries: entries.map((one) => (one === entry ? { ...entry, attempts } : one)),
            sights: all,
            starts: changed.starts,
          };
        }),
      });
    const SUCCESS = 'medium, due at 0 s: a success without a start of its own in the file';

    test('an interrupted attempt before the success is right, with and without a line', () => {
      const early = { state: 'interrupted', startedAt: 0.05 };
      assert.deepEqual(
        story('medium', 0, ({ attempts }) => void attempts.unshift(early)),
        [],
      );
      const withLine = story('medium', 0, ({ attempts, starts, sight }) => {
        attempts.unshift(early);
        starts.unshift(line('medium', 0.06, 0));
        sight.linesAtSuccess += 1;
      });
      assert.deepEqual(withLine, []);
    });

    test('the line of an interrupted attempt is no evidence for the success', () => {
      const problems = story('medium', 0, ({ attempts, starts }) => {
        attempts.unshift({ state: 'interrupted', startedAt: 0.05 });
        starts[0] = line('medium', 0.06, 0);
      });
      assert.deepEqual(problems, [SUCCESS]);
    });

    test('a success whose attempts were all interrupted', () => {
      const problems = story('medium', 0, ({ attempts }) => {
        attempts.splice(0, 1, { state: 'interrupted', startedAt: 14.55 });
      });
      assert.ok(problems.includes('medium, due at 0 s: succeeded, but its attempts: interrupted'));
    });

    test('two starts without a kill between them, also before the first answer', () => {
      for (const at of [54.06, 56.05]) {
        const problems = story('medium', 54, ({ starts, sight }) => {
          starts.push(line('medium', at, 54));
          sight.linesAtSuccess += 1;
        });
        assert.deepEqual(problems, ['medium, due at 54 s: 2 starts without a kill between them']);
      }
    });

    describe('a success that only the final history shows, after the last regular answer', () => {
      const last = (...lines: number[]) =>
        withRecord('fast', ({ entries, sights, starts }) => ({
          entries: [...entries, succeeded(94, [94.01])],
          sights: new Map([...sights, [94, { ...unseen(94), missingAt: 94.15 }]]),
          starts: [...starts, ...lines.map((at) => line('fast', at, 94))],
        }));

      test('its only start is no repetition', () => {
        assert.deepEqual(problemsOf({ change: last(94.02) }), []);
      });

      test('a second start is still found', () => {
        assert.deepEqual(problemsOf({ change: last(94.02, 94.25) }), [
          'fast, due at 94 s: 2 starts without a kill between them',
        ]);
      });
    });

    test('a retry, although none is configured', () => {
      const problems = story('medium', 0, ({ attempts, starts, sight }) => {
        attempts.unshift({ state: 'failed', startedAt: 0.05 });
        starts.unshift(line('medium', 0.06, 0));
        sight.linesAtSuccess += 1;
      });
      assert.deepEqual(problems, [
        'medium, due at 0 s: succeeded, but its attempts: failed, succeeded',
      ]);
    });

    test('a start that no attempt explains', () => {
      const problems = story('medium', 0, ({ starts, sight }) => {
        starts.unshift(line('medium', 0.06, 0));
        sight.linesAtSuccess += 1;
      });
      assert.deepEqual(problems, ['medium, due at 0 s: a start at 0.06 s without an attempt']);
    });

    test('a success that is shown before the command can have ended', () => {
      const problems = story('medium', 54, ({ sight }) => {
        Object.assign(sight, { seenAt: 55, missingAt: 54.95 });
      });
      assert.deepEqual(problems, ['medium, due at 54 s: a success after 0.95 s of 2 s']);
    });

    test('a visible success that changes, in a later answer or in the final history', () => {
      const inAnswer = story('medium', 54, ({ sight }) => void (sight.changedAt = 58));
      assert.deepEqual(inAnswer, ['medium, due at 54 s: it has changed at 58 s']);
      const change = withRecord('medium', ({ entries }) => ({
        entries: entries.map((entry): Entry =>
          entry.type === 'occurrence' && entry.due === 54
            ? { type: 'skipped', first: 54, last: 54 }
            : entry,
        ),
      }));
      const GONE = 'medium, due at 54 s: accepted once, but gone at the end';
      assert.ok(problemsOf({ change }).includes(GONE));
      const failed = withRecord('medium', ({ entries }) => ({
        entries: entries.map((entry): Entry =>
          entry.type === 'occurrence' && entry.due === 54 ? { ...entry, state: 'failed' } : entry,
        ),
      }));
      const CHANGED = 'medium, due at 54 s: succeeded once, but failed at the end';
      assert.ok(problemsOf({ change: failed }).includes(CHANGED));
    });

    test('accepted, and skipped after a kill', () => {
      const change = (given: Evidence) =>
        withRecord('medium', ({ sights }) => ({
          sights: new Map([...sights, [48, { ...unseen(48), missingAt: 48.1 }]]),
        }))(given);
      assert.deepEqual(problemsOf({ medium: { 48: undefined }, change }), [
        'medium, due at 48 s: accepted once, but gone at the end',
      ]);
    });

    test('an interruption without a death of the service', () => {
      // After the last kill, and between two kills.
      for (const [due, startedAt] of [
        [54, 54.01],
        [36, 36.01],
      ] as const) {
        const problems = story('medium', due, ({ attempts }) => {
          attempts.unshift({ state: 'interrupted', startedAt });
        });
        const what = `medium, due at ${due} s: interrupted, although nobody killed the service`;
        assert.deepEqual(problems, [what]);
      }
    });

    test('the key of another due time', () => {
      const problems = story('medium', 54, ({ starts }) => {
        starts.splice(-1, 1, { ...line('medium', 54.05, 54), key: 'id-of-medium/T48' });
      });
      assert.deepEqual(problems, ['medium, due at 54 s: a start at 54.05 s with a wrong key']);
    });

    test('a repetition that gets the same due time written in another way', () => {
      const change = withRecord('culprit', ({ id, starts }) => ({
        starts: starts.with(-1, { at: 91.35, due: 0, dueTime: 'T0.0', key: `${id}/T0.0` }),
      }));
      const what = 'culprit, due at 0 s: a start at 91.35 s with';
      assert.deepEqual(problemsOf({ change }), [
        `${what} T0.0 instead of T0`,
        `${what} a wrong key`,
      ]);
    });

    test('a start for a due time that is not in the history', () => {
      const problems = problemsOf({
        change: withRecord('medium', ({ starts }) => ({
          starts: [...starts, line('medium', 58.5, 6)],
        })),
      });
      assert.deepEqual(problems, [
        'medium, due at 6 s: a start at 58.5 s, but it was never accepted',
      ]);
    });

    test('a start while an earlier due time is still unfinished', () => {
      const problems = story('medium', 54, ({ attempts, starts }) => {
        attempts.splice(0, 1, { state: 'succeeded', startedAt: 50 });
        starts.splice(-1, 1, line('medium', 50.01, 54));
      });
      assert.ok(
        problems.includes('medium, due at 54 s: started at 50.01 s, while 48 s was unfinished'),
      );
      // Its command needs 2 s, whatever the answers have shown.
      const early = story('medium', 48, ({ attempts, starts, sight }) => {
        attempts.splice(0, 1, { state: 'succeeded', startedAt: 52.99 });
        starts.splice(-2, 1, line('medium', 53, 48));
        Object.assign(sight, { seenAt: 55, missingAt: 54 });
      });
      assert.deepEqual(early, [
        'medium, due at 54 s: started at 54.05 s, while 48 s was unfinished',
      ]);
    });
  });

  test('a due time that is skipped, although nothing stood in its way', () => {
    const change = withRecord('long', () => record('long', 30, 10, [14.6, undefined]));
    assert.deepEqual(problemsOf({ change }), [
      'long, due at 30 s: skipped, although nothing of it ran for 30.0 s',
    ]);
  });

  test('a success that no answer has shown', () => {
    const remove = withRecord('medium', ({ sights }) => ({
      sights: new Map([...sights].filter(([due]) => due !== 54)),
    }));
    assert.match(problemsOf({ change: remove })[0] ?? '', /medium, due at 54 s: inconclusive/);
  });

  test('another due time, although the interrupted one is still owed', () => {
    const replace = (given: Evidence): Evidence => ({
      ...withRecord('culprit', ({ starts }) => ({
        entries: [
          succeeded(27, [49.9, 91.35]),
          {
            type: 'occurrence',
            due: 0,
            dueTime: 'T0',
            state: 'waiting',
            attempts: STARTS.slice(0, 5).map((at) => ({ state: 'interrupted', startedAt: at })),
          },
        ],
        sights: new Map([[27, { seenAt: 93.4, missingAt: 93.3, linesAtSuccess: 7 }]]),
        starts: starts.map(({ at }, index) => line('culprit', at, index < 5 ? 0 : 27)),
      }))(given),
      owed: 27,
    });
    assert.deepEqual(problemsOf({ change: replace }), [
      'after crash 5: it goes on with 27 s, but 0 s is still owed',
    ]);
  });

  test('a start before the shown end of any wait', () => {
    assert.match(
      problemsOf({ lastStart: 71.5 })[0] ?? '',
      /culprit, after crash 6: it waits until/,
    );
    assert.equal(problemsOf({ lastStart: 71.5 }).length, 1);
    // Launched too early, but its first line came after the wait.
    const change = withRecord('culprit', () => ({ entries: [succeeded(0, [...STARTS, 91.2])] }));
    assert.match(problemsOf({ change })[0] ?? '', /but started at 91\.2 s/);
  });

  test('a wait that is a little shorter or longer than decided', () => {
    for (const difference of [-0.4, 0.1]) {
      const change = (given: Evidence): Evidence => ({
        ...given,
        crashes: given.crashes.map((crash, index) => {
          const shown = crash.shown.get('culprit');
          if (index !== 2 || !shown?.until) return crash;
          const changed = { ...shown, until: shown.until + difference };
          return { ...crash, shown: new Map([['culprit', changed]]) };
        }),
      });
      const [problem, ...others] = problemsOf({ change });
      assert.match(problem ?? '', /the wait after crash 3 ends at .*, it should be 5 s/);
      assert.deepEqual(others, []);
    }
  });

  test('too few and too many crashes', () => {
    const change = (given: Evidence): Evidence => ({
      ...given,
      crashes: given.crashes.slice(0, 4),
    });
    assert.ok(problemsOf({ change }).includes('4 crashes, not 5 to 10'));
  });
});
