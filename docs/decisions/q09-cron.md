# Cron, intervals and time zones (Q09)

## What was proposed

- **Library:** Croner (chosen), cron-parser, cron-schedule, or cron, which cannot search backwards.
- **Accepted expressions:** everything the library knows, or five numeric fields with a clear error for the rest (chosen).
- **When the clocks change:** follow the clock in every case, or run fixed times once a day (chosen).

## What we will do

**The library is Croner 11.2.1,** pinned to this exact version, with `mode: '5-part'` and `fixedTimeRule: 'no-wildcard'`. It reads the expressions and calculates the due times. We only refuse what we don't want to support.

**Accepted:** five fields with numbers, `*`, lists, ranges and steps. Sunday is 0 or 7. Refused when the schedule is created, with a message that says what is allowed:

- names such as `MON`, macros such as `@daily`, seconds, and `L`, `W`, `#`, `?`,
- restricting day of month **and** day of week, because cron implementations disagree on its meaning,
- an expression that never fires, such as 31 February.

**Time zone:** `UTC`, which is the default, or an IANA name of the form Area/Place that Node.js knows. `+02:00`, `EST` and `Etc/GMT+2` are refused, although Node.js accepts them. The name is stored as given.

**When the clocks change**

| Minute and hour contain | Example, Berlin | Spring, 02:00 to 03:00 is missing | Autumn, 02:00 to 03:00 comes twice |
|---|---|---|---|
| Only numbers, lists and ranges: **fixed times** | `30 2 * * *` | Runs at 03:00, the first moment after the gap | Runs once, the first time |
| | `0,30 2 * * *` | Both fall on 03:00, one run | Two runs, not four |
| `*` or a step: **follows the clock** | `*/30 2 * * *` | No run | Four runs |

- **The text decides,** so `0,30` and `*/30` behave differently. The expression is stored and evaluated exactly as given, never rewritten.
- **Known exception:** a fixed time moves only within its date. In Nuuk the gap ends at midnight, so a daily 23:15 job has no run on that one day. This due time never exists, so it isn't in the history either.

**Due times are moments in UTC.** The two 02:30 of an autumn night therefore have different keys.

**One calculation decides.** Next due time, latest due time and the count of a gap come from the same sequence of the library, also in a recovery. The latest one up to a moment is searched backwards from one millisecond after it. `match()` is never used: it says "no" to a run that was moved to 03:00.

**Counting never holds anything up.** Finding the latest due time takes about a millisecond, counting a year of a schedule that runs every minute about 15 seconds. The counter pauses as long as it works, so that is about half a minute, and longer on a busy or slower machine: 184.5 s with a fifth of a processor [M]. So acceptance and start don't wait for the count. Short gaps are counted at once, for at most 5 ms. The rest runs afterwards in short pieces, and until then the history shows `dueTimes: null`, also across a restart.

**`dueTimes: null` means "not known", never zero and never "about".** Two cases look the same to a caller:
- **Not known yet:** the usual case. The number follows as soon as the gap is counted.
- **Never known:** the gap can't be counted any more, because new time zone data leaves no due time in it. The service tries such a gap once after each start and then leaves it alone, so it neither runs in circles nor holds up other gaps.

So a caller must not wait for the number. `scheduler_skipped_due_times_total` contains only gaps that were counted, so it can be lower than the real total.

**Intervals** are whole seconds, from 1 to 1,000,000,000. The rhythm starts at the creation, and the first run comes one interval later. Pause, restart and clock changes don't move it, and a time zone has no effect.

**What is saved stays.** Accepted due times and gaps are never calculated again. New time zone data affects only what isn't decided yet. For that, the next due time is calculated again at every start. **One known limitation, accepted by the lead engineer:** if a long gap is still being counted when the service is ended, and it comes back with other time zone data, `dueTimes` of this gap is counted by the new data and can be wrong. **How far off is not bounded.** In the calculated examples it was 2,760 instead of 2,820, and in another one no due time was left at all, so the number stays unknown for good. First and last due time and the reason were saved before and stay right. The number is only shown, in the history and in the total of `/metrics`. No decision about a start, a retry or a recovery uses it.

**Two consequences of "what is saved stays":**
- **New time zone data can run the same appointment twice.** A daily run at 02:30 is finished. Then the service restarts with new data, by which this day's 02:30 is a later moment that is still ahead. That is a new due time, with another key, so the key doesn't reveal the repeat. Very rare: the new data has to change that very day.
- **A clock that jumps ahead can leave out due times.** An hourly schedule has run at 11:00. At 11:20 the clock jumps to 13:20. The service accepts 13:00, which starts as soon as a place is free, and records 12:00 as skipped. If the clock is then corrected, nothing new is due at the real 12:00 and 13:00, and the next due time is 14:00. If it is corrected before the service has decided anything, nothing is left out. This follows from the code and was not tested.

## Why

The lead engineer approved the library, the syntax, the rules for clock changes and the anchored intervals, and asked to keep fixed times and steps apart, to decide with the calculation of the library instead of `match()`, and to keep long counts off the critical path.

The team's analysis:

| In 72 checks around clock changes | Croner | cron-parser | cron-schedule |
|---|---|---|---|
| Wrong or contradictory | **0** | 15 | 0 |
| Accepts `1foo` | No | – | Yes, as Monday |

- A fixed time is an appointment: a nightly report should come once. A step is a rhythm that should go on.
- Croner has no dependencies and its own types.

**Limitations we accept:** existing cron jobs with names have to be rewritten. Croner 11 is recent, so an update needs the tests below. `architect-audit` first preferred to accept more syntax.

Evidence: [comparison and edge cases](../evidence/q09-cron/README.md).

## How it will be checked

The expected times are written into the tests by hand, not calculated with Croner: spring gap, repeated hour, Lord Howe with its 30 minutes, the exact millisecond of a due time and the ones next to it, and an outage across a clock change, where forwards and backwards must agree. On the real service: what is refused, and that a long count delays no start.
