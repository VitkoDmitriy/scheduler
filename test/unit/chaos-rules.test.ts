import assert from 'node:assert/strict';
import { describe, test } from 'node:test';
import { Ledgers, type LedgerLine } from '../chaos/ledgers.ts';
import { cleanUpAfter, Violation, type Outcome } from '../chaos/results.ts';
import { judgeChange, judgeHistory, judgeStarts, judgeState, type Judged } from '../chaos/rules.ts';
import type { ComposeProject, Json } from '../integration/compose-project.ts';

// The chaos mode has to notice a broken promise. Here it gets histories and ledgers that are wrong.

const CREATED = Date.parse('2026-01-01T00:00:00Z');
const at = (seconds: number) => new Date(CREATED + seconds * 1_000).toISOString();

const attempt = (number: number, kind: string, state: string, from: number, to?: number): Json => ({
  number,
  kind,
  state,
  reason: state === 'failed' ? 'exit_code' : null,
  startedAt: at(from),
  endedAt: to === undefined ? null : at(to),
});
const occurrence = (due: number, state: string, attempts: Json[]): Json => {
  return { type: 'occurrence', dueAt: at(due), state, reason: null, attempts };
};
const line = (event: string, id: string, seconds: number, due: number): LedgerLine => {
  const time = CREATED + seconds * 1_000;
  return { event, id, time, key: `s/${at(due)}`, dueTime: at(due), lock: 'free' };
};

/** Every 10 s with one retry: a retry after a failure, a recovery after a kill, and a gap. */
function goodRun() {
  return {
    name: 'one',
    schedule: { createdAt: at(0), deletedAt: null, intervalSeconds: 10, retries: 1 } as Json,
    entries: [
      occurrence(40, 'succeeded', [
        attempt(1, 'first', 'interrupted', 40),
        attempt(2, 'recovery', 'succeeded', 42, 43),
      ]),
      { type: 'skipped', firstDueAt: at(20), lastDueAt: at(30), dueTimes: 2 },
      occurrence(10, 'failed', [
        attempt(1, 'first', 'failed', 10, 11),
        attempt(2, 'retry', 'failed', 21, 22),
      ]),
    ] as Json[],
    awaiting: { firstDueAt: at(50), lastDueAt: at(50), dueTimes: 1 } as Json,
    lines: [
      line('start', 'a', 10.1, 10),
      line('failed', 'a', 11, 10),
      line('start', 'b', 21.1, 10),
      line('failed', 'b', 22, 10),
      line('start', 'c', 40.1, 40),
      line('start', 'd', 42.1, 40),
      line('ok', 'd', 43, 40),
    ],
    now: CREATED + 55_000,
    unclear: [] as string[],
    seen: new Set<string>(),
  };
}

function judge(run: Judged): void {
  judgeHistory(run);
  judgeStarts(run);
}

function brokenRule(change: (run: ReturnType<typeof goodRun>) => void): string | undefined {
  const run = goodRun();
  change(run);
  return ruleOf(() => judge(run));
}

function ruleOf(judge: () => void): string | undefined {
  try {
    judge();
  } catch (error) {
    if (error instanceof Violation) return error.rule;
    throw error;
  }
  return undefined;
}

describe('the rules of the chaos mode for a history', () => {
  test('a right one passes', () => {
    assert.equal(
      brokenRule(() => undefined),
      undefined,
    );
  });

  const DUE_TIMES = 'every past due time exactly once';
  const ONE_TO_ONE = 'starts and attempts one to one';
  const OWED = 'an owed retry or recovery comes';
  const KIND = 'only a retry after a failure, and a recovery after an interruption';
  const USED_UP = 'nothing after the last allowed failure';
  const cases: [string, string, Parameters<typeof brokenRule>[0]][] = [
    ['a gap is missing', DUE_TIMES, ({ entries }) => entries.splice(1, 1)],
    ['a gap counts too few', DUE_TIMES, ({ entries }) => (entries[1].dueTimes = 1)],
    ['a due time is there twice', DUE_TIMES, ({ entries }) => entries.push(entries[2])],
    ['the newest due time is missing', DUE_TIMES, (run) => (run.awaiting = null)],
    ['a start is in no attempt', ONE_TO_ONE, ({ lines }) => lines.push(line('start', 'e', 44, 40))],
    [
      'a start for a skipped one',
      ONE_TO_ONE,
      ({ lines }) => lines.push(line('start', 'e', 30, 30)),
    ],
    ['an attempt never started', ONE_TO_ONE, ({ lines }) => lines.splice(2, 2)],
    [
      'it was not started, but did run',
      ONE_TO_ONE,
      ({ entries }) => {
        entries[0].attempts[1].state = 'not_started';
        entries[0].state = 'not_started';
      },
    ],
    [
      'a failure is shown as a success',
      'the result is the one of the command',
      ({ lines }) => (lines[6] = line('failed', 'd', 43, 40)),
    ],
    [
      'a retry comes too early',
      'a retry at least 10 s after the failure',
      // The line can come much later than the start itself.
      ({ entries }) => (entries[2].attempts[1].startedAt = at(20.95)),
    ],
    [
      'an early retry is called a recovery',
      KIND,
      ({ entries }) =>
        Object.assign(entries[2].attempts[1], { kind: 'recovery', startedAt: at(15) }),
    ],
    [
      'a recovery is called a retry',
      KIND,
      ({ entries }) => (entries[0].attempts[1].kind = 'retry'),
    ],
    [
      'one retry too many',
      USED_UP,
      ({ entries, lines }) => {
        entries[2].attempts.push(attempt(3, 'retry', 'failed', 33, 34));
        lines.push(line('start', 'e', 33.1, 10), line('failed', 'e', 34, 10));
      },
    ],
    [
      'one retry too many, and it succeeds',
      USED_UP,
      ({ entries, lines }) => {
        entries[2].attempts.push(attempt(3, 'retry', 'succeeded', 33, 34));
        entries[2].state = 'succeeded';
        lines.push(line('start', 'e', 33.1, 10), line('ok', 'e', 34, 10));
      },
    ],
    [
      'the retry never came',
      OWED,
      ({ entries, lines }) => {
        entries[2].attempts.pop();
        lines.splice(2, 2);
      },
    ],
    [
      'given up after a kill',
      OWED,
      ({ entries, lines }) => {
        entries[0].attempts.pop();
        entries[0].state = 'failed';
        lines.splice(5, 2);
      },
    ],
    [
      'again after a success',
      KIND,
      ({ entries, lines }) => {
        entries[0].attempts.push(attempt(3, 'recovery', 'succeeded', 45, 46));
        lines.push(line('start', 'e', 45.1, 40), line('ok', 'e', 46, 40));
      },
    ],
    [
      'an old one is still open',
      'one occurrence after the other',
      ({ entries }) => (entries[2].state = 'waiting'),
    ],
    [
      'it has succeeded, but stays open',
      'an occurrence ends with its last attempt',
      ({ entries }) => (entries[0].state = 'waiting'),
    ],
  ];
  for (const [what, rule, change] of cases) {
    test(what, () => assert.equal(brokenRule(change), rule));
  }

  describe('a limit that comes before the first line', () => {
    const withoutLine = (run: ReturnType<typeof goodRun>) => {
      run.entries[0].attempts[1] = {
        ...attempt(2, 'recovery', 'failed', 42, 44),
        reason: 'time_limit',
        timeLimit: { reached: true },
      };
      run.entries[0].state = 'waiting';
      run.lines.splice(5, 2);
    };

    test('proves nothing, and is told', () => {
      const run = goodRun();
      withoutLine(run);
      judge(run);
      assert.equal(run.unclear.length, 1);
      assert.match(run.unclear[0] ?? '', /attempt 2, failed, 0 starts/);
    });

    test('hides nothing else that is wrong', () => {
      const others: [string, Parameters<typeof brokenRule>[0]][] = [
        [DUE_TIMES, ({ entries }) => entries.splice(1, 1)],
        [ONE_TO_ONE, ({ lines }) => lines.push(line('start', 'e', 30, 30))],
        [KIND, ({ entries }) => (entries[0].attempts[0].state = 'succeeded')],
        // Its own last allowed failure, and still another start.
        [
          USED_UP,
          ({ schedule, entries }) => {
            schedule.retries = 0;
            entries.splice(2, 1, occurrence(10, 'failed', [attempt(1, 'first', 'failed', 10, 11)]));
            entries[0].attempts.push(attempt(3, 'retry', 'succeeded', 54, 55));
          },
        ],
      ];
      for (const [rule, change] of others) {
        const broken = brokenRule((run) => {
          withoutLine(run);
          change(run);
          run.lines.push(line('ok', 'c', 41, 40));
        });
        assert.equal(broken, rule);
      }
    });
  });
});

describe('what a run has seen', () => {
  test('a signal that nobody has noted leaves the cause open', () => {
    // The helper that ends a command at its limit can report too late.
    const run = goodRun();
    const [first] = run.entries[2].attempts;
    Object.assign(first, { reason: 'signal', timeLimit: { reached: true } });
    run.lines.splice(1, 1);
    judge(run);
    assert.equal(run.unclear.length, 1);
    assert.match(run.unclear[0] ?? '', /attempt 1, failed, 1 starts: nobody has noted/);
  });

  test('a signal is wrong if the command has noted another end', () => {
    const change = ({ entries }: ReturnType<typeof goodRun>) =>
      (entries[2].attempts[0].reason = 'signal');
    assert.equal(brokenRule(change), 'the result is the one of the command');
  });

  test('a retry counts only with its start', () => {
    const run = goodRun();
    judge(run);
    assert.deepEqual([...run.seen].sort(), ['failed command', 'interruption', 'retry']);

    const without = goodRun();
    without.entries[2].attempts = [
      attempt(1, 'first', 'failed', 10, 11),
      attempt(2, 'retry', 'interrupted', 21),
      attempt(3, 'recovery', 'succeeded', 23, 24),
    ];
    without.entries[2].state = 'succeeded';
    without.lines.splice(2, 2, line('start', 'b', 23.1, 10), line('ok', 'b', 24, 10));
    judge(without);
    assert.equal(without.seen.has('retry'), false);
  });

  test('a change that is confirmed has to be there', () => {
    const wanted = { id: 'a', name: 'one', state: 'deleted' };
    const shown = (answer: Json) => ruleOf(() => judgeState(wanted, answer));
    assert.equal(shown({ id: 'a', state: 'deleted' }), undefined);
    for (const answer of [{ id: 'a', state: 'paused' }, { id: 'b', state: 'deleted' }, undefined]) {
      assert.equal(shown(answer), 'a confirmed change has happened');
    }
  });

  test('stays proven if the clean-up fails', async () => {
    const after = async (outcome: Outcome) => {
      const cleanUp = () => Promise.reject(new Error('no Docker'));
      return cleanUpAfter({ outcome, reason: 'before' }, cleanUp);
    };
    const reason = 'before, but the clean-up failed: Error: no Docker';
    assert.deepEqual(await after('FAIL'), { outcome: 'FAIL', reason });
    assert.deepEqual(await after('PASS'), { outcome: 'ERROR', reason });
    assert.deepEqual(await after('INCONCLUSIVE'), { outcome: 'ERROR', reason });
  });
});

describe('what an answer has shown', () => {
  const shown = (state: string, attempts: Json[]) => {
    return { ...occurrence(10, state, attempts), acceptedAt: at(10) };
  };
  const failed = attempt(1, 'first', 'failed', 10, 11);
  const succeeded = attempt(2, 'retry', 'succeeded', 21, 22);
  const running = shown('running', [failed, attempt(2, 'retry', 'running', 21)]);
  const done = shown('succeeded', [failed, succeeded]);
  const change = (earlier: Json, now: Json | undefined) =>
    ruleOf(() => judgeChange('one', earlier, now));

  test('may go on', () => {
    assert.equal(change(shown('waiting', []), running), undefined);
    assert.equal(change(running, done), undefined);
    assert.equal(change(done, structuredClone(done)), undefined);
  });

  test('never changes once it has ended', () => {
    const RULE = 'what has ended never changes';
    // Exactly what a restart does that opens the last run again. The schedule may be deleted before
    // the command starts again, so the ledger alone does not show it.
    const reopened = shown('waiting', [failed, attempt(2, 'retry', 'interrupted', 21)]);
    assert.equal(change(done, reopened), RULE);
    assert.equal(
      change(done, shown('succeeded', [failed, { ...succeeded, endedAt: at(23) }])),
      RULE,
    );
    const otherFailure = { ...failed, endedAt: at(12) };
    assert.equal(change(running, shown('running', [otherFailure, running.attempts[1]])), RULE);
    assert.equal(change(running, shown('running', [])), RULE);
  });

  test('is accepted for ever', () => {
    const RULE = 'accepted once, and in the history for ever';
    assert.equal(change(running, undefined), RULE);
    assert.equal(change(running, { ...running, acceptedAt: at(11) }), RULE);
  });
});

describe('the ledgers of the chaos mode', () => {
  const START = `start a 1 s/${at(10)} ${at(10)} free\n`;
  const OTHER = `start b 2 s/${at(20)} ${at(20)} free\n`;

  function ledgerWith(first: string) {
    let text = first;
    const project = { compose: async () => (text === '' ? '' : `= one\n${text}`) };
    const ledgers = new Ledgers(project as unknown as ComposeProject);
    ledgers.add('s', 'one');
    return { ledgers, write: (next: string) => (text = next) };
  }
  const broken = (rule: string) => (error: unknown) =>
    error instanceof Violation && error.rule === rule;

  test('a start after a visible success is wrong, one of the next due time is not', async () => {
    const { ledgers, write } = ledgerWith(START);
    await ledgers.noteSuccesses([{ scheduleId: 's', dueAt: at(10) }]);
    write(START + OTHER);
    await ledgers.read();
    write(START + OTHER + START);
    await assert.rejects(ledgers.read(), broken('no start after a visible success'));
  });

  test('a start after a pause is wrong until the resume', async () => {
    const { ledgers, write } = ledgerWith(START);
    await ledgers.noteQuiet('s');
    await ledgers.endQuiet('s');
    write(START + OTHER);
    await ledgers.noteQuiet('s');
    // A deletion after the pause must not move the limit.
    write(START + OTHER + START);
    await assert.rejects(
      ledgers.noteQuiet('s'),
      broken('no start after a confirmed pause or deletion'),
    );
  });

  test('a foreign key and an overlap are wrong', async () => {
    const foreign = ledgerWith(START.replace('s/', 'other/'));
    await assert.rejects(foreign.ledgers.read(), broken('own key and due time'));
    const overlap = ledgerWith(START.replace('free', 'taken'));
    await assert.rejects(
      overlap.ledgers.read(),
      broken('no overlap, also not with a process left behind'),
    );
  });

  test('a ledger that is gone or shorter is an error, never proof', async () => {
    for (const rest of ['', OTHER]) {
      const { ledgers, write } = ledgerWith(START);
      await ledgers.read();
      write(rest);
      await assert.rejects(ledgers.read(), (error) => {
        return !(error instanceof Violation) && /has lost lines/.test(String(error));
      });
      // Its old lines are still known, but must not be judged against a newer history.
      assert.throws(() => ledgers.assertReadable('s'), /has lost lines/);
    }
    const { ledgers } = ledgerWith('');
    await ledgers.read();
    assert.throws(() => ledgers.assertReadable('s'), /no ledger one/);
  });
});
