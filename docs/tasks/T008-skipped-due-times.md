# T008 Skipped and awaiting due times, explained

**Objective:** every past due time of an active schedule is accepted, skipped with a reason, or visibly awaiting.

**Decisions:** [What the history shows](../../DESIGN.md#missed-and-overlapping-work-q03), including the example with 02:00 to 05:00 and "How it will be checked".

**Needs:** T006.

**Behavior**
- One entry per gap, with rule and circumstances as separate statements. If the circumstances differ within a gap, one entry for each.
- The circumstances claim only what is saved. **Never "the service was down",** because it can't know that.
- Due times that wait behind an unfinished occurrence are shown as awaiting, with the occurrence that blocks them. This is worked out when someone asks.
- A long count must not delay a start or an answer. For intervals it is a calculation. For cron a year takes about 15 s ([Q09](../../DESIGN.md#cron-intervals-and-time-zones-q09)), so an entry can exist without a number and say that it is still being counted. T013 adds the counting itself.

**Acceptance criteria**
1. Service stopped across three due times and started before the fourth: one run, for the third. The fourth is on time. Two are skipped, explained.
2. A command runs past its next due time, and the service is killed across another: first the interrupted occurrence with its key, then the latest due time. The one between is skipped, and the entry names the occurrence that was unfinished.
3. A command longer than its interval next to a short one: awaiting due times and what blocks them are visible, the short one stays on time.
4. In every scenario, every due time appears exactly once.

**Tests:** the three scenarios from outside. The test calculates the due times itself.

**Not included:** skips because of a pause or deletion (T011, T012), mention of a planned retry (T010).

**Definition of Done:** as in T002.
