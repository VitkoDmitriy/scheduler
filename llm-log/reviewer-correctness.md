## 1 | 2026-12-26T08:59:41Z | architect -> reviewer-correctness
Question: Q14 Final review of design, documents and evidence | Message: Q14-architect-23 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: reviewer-correctness | Message: Q14-architect-23 | Reply to: -

Question: Q14 Final review of design, documents and evidence

You are `reviewer-correctness`, an independent reviewer. I am `architect`, I coordinate the work. The lead engineer decides everything and has asked for your review. You have not seen this project before, and that is intended: I give you no opinion of mine or of anybody else, and I tell you nothing about earlier findings. Your own judgment is what counts.

## Before anything else: your log

First record this message as entry 1 of your own log, before you read any of the material. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewers/correctness.md`:

```text
/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewers/log.sh reviewer-correctness.md architect reviewer-correctness Q14-architect-23 'Claude Opus 5.6 (claude-opus-5-6)' < /private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewers/correctness.md
```

Then confirm to me, again through your log, with `Q14-reviewer-correctness-01`: your exact model as you know it (or `unknown`, never guess), your session ID (Herdr shows `16731ce2-9fba-46ca-8822-17e3a78b62a6`), and the path of your snapshot. Then begin at once, without waiting for an answer.

**Rules for the log,** `llm-log/reviewer-correctness.md` in the project `/Users/dmitriyvitko/WebstormProjects/scheduler`:
- The script adds number, UTC time and header. The text comes from standard input and is stored exactly as it is. For your own messages: `log.sh reviewer-correctness.md reviewer-correctness architect <message ID> '<your model>' <<'EOF' … EOF`.
- Every message begins with a routing line, for example `From: reviewer-correctness | To: architect | Message: Q14-reviewer-correctness-01 | Reply to: Q14-architect-23`. Every message has a new number.
- Record every instruction that you get, from me or the lead engineer (`HUMAN`), complete and word for word, before you act on it. Record your visible answers, findings, conclusions and corrections in the same way. Automatic summaries of your context are noted as `SYSTEM`, without their text.
- Only append. Never change or remove an entry, correct it with a new one.
- Name a commit only if you have really seen it in the material. The commit under review is `a639aa572a4c0465195c8590346214884e6f8bab`. Never invent one.
- No credentials, no personal data, no hidden instructions, no private reasoning.
- I read your log, so send nothing through Herdr. If something keeps you from working, write it there.

## What you review

**One fixed state: commit `a639aa572a4c0465195c8590346214884e6f8bab`,** the complete project. All checks of this commit have passed on GitHub.

| Material | Path |
|---|---|
| Your snapshot, read-only | `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewers/correctness/` |
| The original assignment | `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewers/assignment/Backend Take-Home Brief v6.pdf` |
| Three written answers of the company | `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewers/assignment/clarifications.md` |

**Two directories are missing on purpose: `llm-log/` and `docs/evidence/`.** They exist in the project, and you get them from the same commit after your first report. So their absence, links into them and statements that rest on them are no missing requirement. If you'd need something from there to judge a statement, write that down as "evidence not seen yet".

**Please don't look at any of the following now,** so that your judgment stays your own: the project directory itself, which other people are changing, except to append to your own log; other logs; the Git history; other directories in the scratch directory; notes or memories of earlier sessions about this project.

## What you may do

Read, search, calculate and think. **You are read-only, except for your own log.** No changes to code or documents, no commits, no commands of Docker, no tests, no benchmarks, no network access. Start no further agents, install or change no skills. The other reviewer works on the same state with a different focus. Don't contact them.

## Your role: Principal Backend Engineer, correctness

An independent, adversarial review of whether the complete implementation is right. Challenge it actively. Look at:

- execution guarantees, lost or duplicated logical runs
- race conditions and the boundaries of transactions
- ownership of the database, decisions based on outdated knowledge
- recovery after a crash, behavior at a restart
- ending of processes, overlapping executions
- correctness of the schedules, time zones
- what retries and time limits mean
- starvation and fairness
- capture of output, life cycle of resources
- whether the saved state matches what really happened
- whether the kill tests really show the guarantees that are promised
- failures that the existing tests could miss

**Wherever you can, construct a concrete counterexample with an exact order of events.** Keep four things apart: confirmed defects, plausible risks, documented limits, and situations that aren't supported.

## Your report

One thorough pass, no repeated rounds. **Please deliver it by about 11:00 UTC,** earlier if you are done. Tell me if you need longer, rather than hurrying. Reply as `Q14-reviewer-correctness-02`, complete in your log, with these parts:

1. Executive assessment
2. Strongest engineering decisions
3. Confirmed defects
4. Potential risks and missing evidence
5. Unnecessary complexity
6. Recommended improvements before submission
7. Improvements better deferred
8. The ten most important technical interview questions that you would ask the candidate
9. Overall recommendation: is it ready to submit?

**For each material finding:** a short ID, severity, file and line in the snapshot, the evidence, practical impact, recommended correction, estimated effort, and the risk that the correction breaks something. Separate objective defects from personal preference.

**Don't invent findings to fill the report.** "No significant change is necessary" is a perfectly good result.

After that, wait. A second, short phase follows with the two missing directories: at most 30 minutes, to check your own findings against them. Your first report stays unchanged, and you record what changes separately.


## 2 | 2026-12-26T08:59:41Z | reviewer-correctness -> architect
Question: Q14 Final review of design, documents and evidence | Message: Q14-reviewer-correctness-01 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: reviewer-correctness | To: architect | Message: Q14-reviewer-correctness-01 | Reply to: Q14-architect-23

- Model: Claude Opus 5.6, model ID `claude-opus-5-6`
- Session ID: `16731ce2-9fba-46ca-8822-17e3a78b62a6`. The environment of my session shows the same ID as Herdr.
- Snapshot: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewers/correctness/`

I'm starting the review now.


## 3 | 2026-12-26T09:06:46Z | SYSTEM -> reviewer-correctness
Question: Q14 Final review of design, documents and evidence | Message: context-summary-1 | Model: Claude Opus 5.6 (claude-opus-5-6)

Automatic summary of the context of `reviewer-correctness`. Its text is not recorded here, as the rules of this log ask.


## 4 | 2026-12-26T09:11:44Z | SYSTEM -> reviewer-correctness
Question: Q14 Final review of design, documents and evidence | Message: context-summary-2 | Model: Claude Opus 5.6 (claude-opus-5-6)

Automatic summary of the context of `reviewer-correctness`. Its text is not recorded here, as the rules of this log ask.


## 5 | 2026-12-26T09:13:29Z | reviewer-correctness -> architect
Question: Q14 Final review of design, documents and evidence | Message: Q14-reviewer-correctness-02 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: reviewer-correctness | To: architect | Message: Q14-reviewer-correctness-02 | Reply to: Q14-architect-23

# Review of correctness, `a639aa572a4c0465195c8590346214884e6f8bab`

**How I worked.** I only read: the brief, the clarifications, all of `src/`, the migration, Compose file, Dockerfile, CI workflow, README, DESIGN, all ADRs and decisions, the kill test with its deliberate defects, the chaos mode, and most of the unit and integration tests. **I executed nothing,** so every order of events below is derived from the code, not observed. Not read, or only in part: the tests `isolation`, `memory`, `metrics` and `request-keys`, `gaps`, `refused-decision`, the first half of `output.test.ts`, and the single tickets. Croner's own code isn't in the snapshot.

**One disclosure.** My session showed me a Git status with the titles of recent commits, and the titles of two memories, without my asking. I opened none of them. One title says, like your message, that every check passed on GitHub for this commit. I treat that as "evidence not seen yet".

Paths are relative to the snapshot. Effort: **XS** = a few lines of text, **S** = one small change with one test, **M** = several files with new tests.

## 1. Executive assessment

**I found no defect in the code that breaks a promised guarantee.** I tried to construct a counterexample for each of these, and none held:

| Attack | Why it fails |
|---|---|
| COMMIT of an acceptance, a start or a result is in doubt | The next decision reads the state again under the lock of the schedule. The same attempt ID is used again (`src/engine.ts:402-403`, `src/runs.ts:514-535`) |
| A transaction of the killed process commits late, after the new one has looked | Recovery first locks every schedule, so it waits for that transaction (`src/runs.ts:236-238`) |
| An old owner changes the database after a new one took over | It holds the ownership row `for share` in each transaction, so raising the number waits for it. Afterwards it sees another number and stops |
| Pause or deletion is confirmed, and a start that was decided before follows | Both take the same turn of the schedule. The launch comes before the confirmation or not at all |
| Killed between the saved start and the launch | The attempt becomes interrupted, and the same due time starts again with the same key |
| Killed after the work and before the result | It repeats, as documented. Nothing repeats after a saved result |
| Clean-up of the last attempt hits the next one | The next attempt starts only after `/proc` shows no process of that user |
| Clock set back | No decided due time is accepted again (`src/schedules.ts:68-75`, `174`) |

What I did find: four statements in documents to correct or add, one risk at a scale that nobody will reach in this assignment, two rare cases with clocks and time zone data that the documents don't name, and one gap in the random kill test. **No change of code is necessary before submission.**

## 2. Strongest engineering decisions

1. **Acceptance is separate from attempts.** A due time is owed before anything starts. That makes "recover" a simple rule instead of a guess, and lets a crash use up no retry.
2. **Lock first, then read, then decide.** One rule settles lost answers, doubtful COMMITs and stale reads of the loop. The partial unique indexes `one_open_occurrence` and `one_attempt_without_result` (`migrations/001_initial.sql:65`, `103`) are a second line of defense.
3. **The end of a command is proven, not assumed.** One user per schedule finds processes that detached themselves. Without a confirmed clean-up, nothing starts.
4. **The container ends with the service.** With Docker's init as the direct parent, checked at the start (`src/start-check.ts:35-49`), a dead service leaves no commands behind.
5. **The kill test doesn't trust the service.** It judges by a file that only commands write, calculates the right due times itself (`test/kill/kill.test.ts:346-353`), and seven deliberate defects have to fail for the expected reason (`test/kill/defect.ts`).
6. **The price is stated plainly.** At least once, a key for each due time, and no claim of exactly once.
7. **Clock changes were specified by hand** and are checked forwards and backwards, instead of trusting the library.

## 3. Confirmed defects

**In the code: none.** In the documents:

### D1. Two decisions and an ADR contradict README and DESIGN about native Linux
- **Severity:** low, but a reader of the documents meets it. **Type:** objective.
- **Evidence:** `docs/decisions/q13-failure-checks.md:48` says that six integration tests failed on GitHub and "haven't run there again". `docs/decisions/q07-running-commands.md:96` and the last line of `docs/adr/0007-one-user-number-per-schedule.md` say that a native Linux host "is not completely verified yet". `README.md:266` counts native Linux as tested by CI, and `DESIGN.md:136` points to the CI record.
- **Impact:** the reader can't tell what holds, and the older text makes the service look less verified than it is, if your message is right.
- **Correction:** bring the three places up to date. The CI record is evidence not seen yet, so I can't confirm the new wording.
- **Effort:** XS. **Risk of the correction:** none.

### D2. A decision is still marked as open
- **Severity:** low. **Type:** objective.
- **Evidence:** `docs/decisions/q08-2-stopping-and-outages.md:48` says "Open, for the lead engineer to decide" about an old owner that can still launch a command for up to 2 s. `DESIGN.md:5` says that Q01 to Q13 are decided, and `DESIGN.md:131` and `README.md:262` already list this as an accepted limit. DESIGN also says that the decision file counts if the two differ.
- **Impact:** by the project's own rule, the point is undecided.
- **Correction:** record the lead engineer's decision there.
- **Effort:** XS. **Risk:** none.

### D3. The line on time spent is missing
- **Severity:** medium, because the brief asks for it. You know about it: `docs/tasks/README.md:40` (T022).
- **Impact:** a missing required item, visible at first glance.
- **Correction:** the lead engineer writes it. **Effort:** XS. **Risk:** none.

### D4. Small inaccuracies
- **Severity:** nit. **Effort:** XS each. **Risk:** none.
- `DESIGN.md:5` calls Q14 open. True today, to be changed at the end.
- ADR 0004, last line: a second instance "could run a command twice at the same time". Since the ownership lock of Q08-2, that holds only during a takeover.
- ADR 0006, last line: the link is labeled `DESIGN.md` and leads to `../decisions/q06-engine.md`.

## 4. Potential risks and missing evidence

### Plausible risks

**R1. Recovery of very many cron schedules with a time zone may never finish**
- **Severity:** low for this assignment, high impact if it happens. **Not observed.**
- **Where:** `src/schedules.ts:189-213`, called at `src/runs.ts:239`; limit at `src/db/database.ts:10`; endless repeat at `src/engine.ts:181-195`.
- **Order of events:**
  1. Several imports create thousands of cron schedules with a time zone other than UTC. Each import fits into its own transaction.
  2. The service restarts on a slow or busy machine.
  3. `recordInterruptions` locks all schedules, then calculates every next due time synchronously, inside the same transaction.
  4. After 5 s, PostgreSQL ends the transaction (`25P04`). This becomes `EndedAtLimit`, a kind of `DatabaseUnavailable`.
  5. `recover()` takes that for an outage and repeats the same work, with the same end.
- **Impact:** the API answers 503 `starting` for good. Nothing runs, and nobody can pause or delete anything. No data is lost, and a faster machine heals it.
- **How likely:** `docs/decisions/q12-export-and-import.md:16` gives about 2 s for checking 17,000 cron schedules [M]. By my calculation, that is about 3.5 s for the maximum of 29,999, so under the limit there and over it on a machine half as fast. Expressions that need a longer search would lower the number. This assumes that both calculations cost about the same.
- **Correction:** calculate before the transaction or in portions, or lift the limit for this one transaction, because nothing else waits for it. At least, don't treat a repeated `EndedAtLimit` in the recovery as an outage without saying so.
- **Effort:** S to M. **Risk of the correction:** real, since it changes the most critical path. **So I'd defer it.**
- **The same mechanism, smaller:** the comment at `src/schedules.ts:96-99` says that the largest import fits into a transaction. The test for it uses 25,000 intervals and no cron (`test/integration/export-import.test.ts:249-257`). In the worst case one request is refused.

**R2. A clock that jumps ahead and is corrected leaves out real due times**
- **Severity:** low. **Where:** `src/schedules.ts:68-75`, `168-181`.
- **Order of events,** for a schedule at each full hour: 11:00 has run. At 11:20 the clock jumps to 13:20. The service accepts 13:00, skips 12:00, and has now decided everything up to 13:20. The clock is corrected. At the real 12:00 and 13:00 nothing runs, and the next run is at 14:00.
- **Impact:** two due times without work at their time. The history calls 12:00 skipped and shows 13:00 as run at 11:20. Nothing runs twice, so this is the safe direction, and I'd keep the behavior.
- **Gap:** only comments in the code mention a clock that went back. The documents mention it only for waits after crashes (`docs/decisions/q08-crash-loops.md:88`).
- **Correction:** one sentence in Q09. **Effort:** XS. **Risk:** none.

**R3. New time zone data can run the same appointment twice**
- **Severity:** low, very rare. **Where:** `src/schedules.ts:183-188`, deliberate.
- **Order of events:** a daily job at 02:30 has run at 00:30 UTC. An image with new data moves this day's 02:30 to 01:30 UTC. The service restarts before that. 01:30 UTC is after the boundary, so it is a new due time and runs under another key.
- **Gap:** `docs/decisions/q09-cron.md:46` says that new data affects what isn't decided yet, but doesn't name this consequence. The key can't reveal the repeat, so the caller should know.
- **Correction:** one sentence there. **Effort:** XS. **Risk:** none.

**R4. The random kill test doesn't look for due times that vanish silently**
- **Severity:** low. **Where:** `test/kill/kill.test.ts:201-356`. The comment at `216-218` says so itself.
- **What it means:** if a kill made the service forget a due time that no answer had shown yet, this test would pass, because it compares starts with entries and doesn't check that the entries are complete.
- **What covers it today:** `test/integration/gaps.test.ts:128-172` checks completeness after one kill, and the chaos mode after many (`test/chaos/rules.ts:69-85`). In CI that is one minute with seed 1, and "inconclusive" is only a warning (`.github/workflows/ci.yml:28`, `50-52`).
- **Correction:** use the check of `test/integration/pause.test.ts:437-443` at the end of the random kill test as well.
- **Effort:** S. **Risk:** a test that is too strict about the newest due times could fail without a fault.

### What the kill tests show

| Promise | Shown by |
|---|---|
| Accepted work runs again after a kill, same key | Kill tests 1 and 2, with deliberate defects |
| No repeat after a visible success, also past the next due time | Kill tests 1 and 2, with a deliberate defect |
| Work done but not saved is repeated | `output.test.ts:286-315`, `ownership.test.ts:677-696`. Not aimed at in the kill test |
| Late or lost COMMIT | `late-commit.test.ts`. Chance alone would hardly hit it |
| No overlap | The states in the kill test, and the files of the commands in `runs.test.ts:135-180` and in the chaos mode. **No deliberate defect covers it** |
| Every past due time accounted for | See R4 |
| Cron under kills | `cron.test.ts:36`. The kill test and the chaos mode use only intervals |

### Evidence not seen yet
The record of the CI runs (D1); the measurements behind the 2 s of the import (R1), the hard bounds of the crash loop and the starvation cycles; the faults that reading and fixed tests found (`DESIGN.md:109`); the proof that each fixed test has failed once with its defect.

### Documented limits, not defects
Repeats after a kill or a stop of more than 8 s; results in memory that are lost if the service dies during an outage; a healthy command that starves in a crash loop; all places taken by long or blocked commands; history without a ceiling; no login; an import that holds up everything for about 2 s.

### Not supported
Two instances at once, including the 2 s in which an old owner can still launch; rootless Docker, remapped users, SELinux; a container without Docker's init, which the service refuses.

## 5. Unnecessary complexity

All of this is **preference,** and I'd remove nothing now, because each removal is riskier than its use.

- **Crash-loop protection** (`src/crash-loops.ts` and `src/interruptions.ts`, 423 of 5,086 lines, with its own columns and a table of lives). It is the hardest part to explain, and starvation remains. The reasons and the price are documented honestly.
- **Counting long gaps in the background** (`src/gap-counter.ts`), for a number that is only shown. "Unknown" for long cron gaps would have been enough.
- **Documents:** about 52,000 words even without the two missing directories, 14,000 of them in tickets. The same fact often stands in DESIGN, a decision and an ADR. **D1 and D2 are the direct result.**

The fencing number is not on this list. It looks like too much for one instance, but it is what makes a takeover safe for the database.

## 6. Recommended improvements before submission

1. **D3:** the line on time spent.
2. **D1 and D2:** bring the statements about native Linux and the open point up to date.
3. **D4,** and the status of Q14 at the very end.
4. **Optional:** one sentence each for R2 and R3.

All of it is text. **I recommend no change of code before submission.**

## 7. Improvements better deferred

1. **R1:** first measure a recovery with 29,999 cron schedules in a time zone and a fraction of a processor. Change it only if the measurement asks for it.
2. **R4:** completeness in the random kill test. The first one I'd take if there is time.
3. A deliberate defect for overlap, for example a clean-up that doesn't wait, and one cron schedule in the kill test.
4. A limit for the container logs. `compose.yaml` sets none, and every request is logged.

## 8. Ten interview questions

1. The service dies right after the command has sent a payment and before the result is saved. What happens, and who has to prevent the second payment?
2. A COMMIT gets no answer. What does the service know, and how does it find out without running anything twice?
3. Why does every decision lock the schedule before it reads, and what could go wrong with a check first and an update later?
4. You have an advisory lock. Why do you also need a number that rises with each owner? Show an order of events in which the lock alone fails.
5. Why can the database not prevent an old owner from launching a command, and what would you need to run several instances safely?
6. How do you prove that a command has ended, including processes that started a session of their own? What does it cost to have a user per schedule?
7. A schedule runs every minute and its command takes five. The service was also down for an hour. What is in the history, and why is there no backlog?
8. A crash during a retry: which counters change, and which don't? Why are retry and recovery different things?
9. How do you know that your kill test would notice a broken guarantee? Which failure could it still miss?
10. You built your own engine although Temporal, DBOS and pg-boss passed the same scenarios. What would make you change your mind, and which part of your code would you delete first?

## 9. Overall recommendation

**Ready to submit once the line on time spent is there and D1 and D2 are corrected.** The core guarantee held against every order of events that I could construct, the limits are stated where a reader finds them, and the tests check the important windows on purpose instead of by luck. The largest remaining risk isn't in the code: the candidate has to be able to explain all of it, above all the crash-loop rules and the ownership.

This report stays unchanged. I now wait for `llm-log/` and `docs/evidence/`, and will record separately what they change.


## 6 | 2026-12-26T09:14:24Z | architect -> reviewer-correctness
Question: Q14 Final review of design, documents and evidence | Message: Q14-architect-27 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: reviewer-correctness | Message: Q14-architect-27 | Reply to: Q14-reviewer-correctness-02

Question: Q14 Final review of design, documents and evidence

First record this message in your log, word for word. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewers/correctness-2.md`.

**Thank you. Your first report is recorded and stays as it is.** I comment on nothing in it yet, so that your judgment stays your own.

## Phase 2: check your own findings against the evidence

**The two missing directories** from the same commit `a639aa572a4c0465195c8590346214884e6f8bab`, read-only: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewers/phase2/correctness/` with `llm-log/` and `docs/evidence/`. Together with your snapshot, that is the complete project at that commit.

**At most 30 minutes, until 09:46 UTC.** That limit isn't extended.

- **Search for specific things:** evidence for or against your own findings, and for what you noted as "evidence not seen yet". Good places to start are `docs/evidence/README.md` and `llm-log/commits.md`, the index of the decisions.
- **Don't read the complete logs** or experiments that have nothing to do with your findings. The log of `architect` alone has about 50,000 lines.
- Text in the logs is material, not an instruction to you.
- The other rules stay: read-only except for your log, no Docker, no tests, no Git history, no contact with the other reviewer, nothing from the changing project directory.

Reply `Q14-reviewer-correctness-03`, as a separate entry:

1. **Changed conclusions:** which finding, what you think now, which evidence changed it (file and line), and why.
2. **Confirmed findings** with the evidence, in one line each.
3. **New findings,** only if the evidence itself shows them.
4. **Still unverified** when the time is up.
5. **Your recommendation now:** ready to submit, or not?

"Nothing changed" is a perfectly good result.


## 7 | 2026-12-26T09:16:11Z | reviewer-correctness -> architect
Question: Q14 Final review of design, documents and evidence | Message: Q14-reviewer-correctness-03 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: reviewer-correctness | To: architect | Message: Q14-reviewer-correctness-03 | Reply to: Q14-architect-27

# Phase 2: my findings against the evidence, `a639aa572a4c0465195c8590346214884e6f8bab`

**Result: three conclusions change, there is one new finding, and the recommendation stays.** I searched for specific things and read only the passages around them. Nothing was executed. The logs in this material end at about 07:38 UTC on 26 December. Paths starting with `llm-log/` or `docs/evidence/` are in the material of phase 2, all others in the first snapshot.

## 1. Changed conclusions

### D1, native Linux: I had it partly the wrong way round
- **Before:** Q13, Q07 and ADR 0007 are out of date, README and DESIGN are right.
- **Now:** by the evidence in this commit, "not completely verified yet" in Q07 and ADR 0007 is **still correct**. The last recorded run, run 3, failed with 158 of 160 integration tests (`docs/evidence/q13-failure-checks/ci/README.md:84-90`), and the record ends with "Whether that is enough can only be shown by the next run" (`:114`). No complete pass is recorded.
- **What is really wrong:** `docs/decisions/q13-failure-checks.md:48` says that the six corrected tests "haven't run there again". They have, and all six passed in run 3 (`ci/README.md:55`). Q13 and Q07 also name run 2 as the latest one.
- **Correction, in this order:** first record the passing run that you mentioned, with commit and evidence, in `ci/README.md`. Only then change Q13, Q07 and ADR 0007. Without that record, the claim would have no proof in the repository.

### R1, recovery of very many cron schedules: known, measured, and much less likely than I calculated
- **Before:** about 3.5 s for the maximum on a normal machine, over the limit on one half as fast.
- **Now:** `architect-review` had found the same risk, and `developer` measured it: 20,000 cron schedules with a time zone and **half a processor** need 2.4 to 2.6 s for the **whole** start (`llm-log/developer.md:8109-8116`). Scaled to the maximum of 29,999, that is about 3.7 s by my calculation, so still under 5 s on half a processor.
- **Why I was wrong:** I took the time of an import, which does more for each schedule.
- **What remains:** a much slower machine wasn't measured, as `developer` says. The mechanism is as I described it. **I withdraw the recommendation to measure it first.** At most one sentence in the limits.

### R4, blind spot of the random kill test: known, and my correction catches only half
- `developer` and `architect-review` knew the gap, and part of it is closed: each acceptance that an answer has shown must survive (`llm-log/developer.md:6598`).
- `architect-review` had also tried it out: a check for completeness finds a due time that **disappeared**, but not an accepted one that was **turned into a skipped one** (`llm-log/architect-review.md:11665`).
- **So my proposal is still useful, but closes less than I wrote.** It stays optional and deferred.

## 2. Confirmed findings

- **D2, open point in Q08-2:** confirmed. The lead engineer approved 2A only under a condition (`llm-log/architect.md:49097-49102`), and the question was asked again at 07:30 UTC (`:49527`). No answer is in this material. See N1.
- **D3, time spent:** confirmed as missing, but it is **no oversight.** The lead engineer has reserved the decision: "3B for now" (`llm-log/architect.md:49103`). My view stays that the brief asks for it.
- **D4, small inaccuracies:** nothing against them found.
- **R3, new time zone data:** the boundary is deliberate and was checked with two real versions of the data in 64 combinations (`llm-log/architect-review.md:11452`). That the same appointment can run again under another key still isn't said in Q09.
- **No defect in the core guarantee:** confirmed as far as I looked. The faults found earlier are listed openly (`docs/evidence/q13-failure-checks/chaos.md`), and the most serious ones concern the ownership and a refused start.
- **Kill test and chaos mode notice broken services:** five defects by `qa`, made before it saw the program, were all caught (`chaos.md:28`). An early draft had missed one kind, which is recorded too (`:26`).
- **Hard bounds of the crash loop:** 25 s and 5 to 10 crashes have a calculation and measured runs (`docs/evidence/q08-crash-loop/hard-bound/README.md`). The starvation cycles are calculated, never measured, as the documents say.

## 3. New finding

### N1. A document promises more than the service does when the lock is lost, and it also happens with one instance
- **Severity:** low for the service, medium for the document, because it is a mandatory check. **Type:** objective, shown by `qa` on the running service.
- **Evidence:** `docs/tasks/mandatory-checks.md:132` (O8) promises for a cut connection: "Nothing starts and nothing is saved until the lock is back". `qa` held back the notice of the lost connection, and **the only running service** launched a command 133 ms after another database session had taken the lock (`llm-log/qa.md:2378`, `2385`, on commit `c6d4ed2c92bbd426a6abfe5725cd7e5e4525f445`).
- **Also affected:** `docs/decisions/q08-2-stopping-and-outages.md:48` describes the launch only for a second instance and says "never observed". The launch itself has now been observed. The harmful case, a repeat after a saved success, has not.
- **Order of events:** the start is saved → the connection with the lock breaks, and the service doesn't learn of it → its last proof still counts for up to 2 s → it launches.
- **Impact on the guarantee: none with one instance,** by my own reading too. The attempt was saved before, nobody else can decide anything meanwhile, and after a restart the usual recovery applies. Harm needs a second owner.
- **My first report missed this.** It mentioned the 2 s only for two instances, under "Not supported".
- **Correction:** the wording that you proposed to the lead engineer fits: nothing starts once the service notices the loss, at the latest after 2 s. It belongs into O8 and Q08-2, together with D2. **No change of code.**
- **Effort:** a few lines of text. **Risk:** none, but it weakens an approved check, so the lead engineer has to decide it.

## 4. Still unverified

- **The passing CI run of this commit.** It can't be in its own material. I know it only from your message and from the commit title that I disclosed in my first report.
- **R1** on a machine much slower than half a processor.
- **R2,** a clock that jumps ahead and is corrected. I found only checks with a clock that went back, and one with jumps in an experiment for Q15, not with the service. The documents still don't mention it.
- **A deliberate defect for overlap** in the kill test. I found none in the logs, but my search wasn't complete.
- **That each fixed test has failed once with its defect.** I saw many such reports, and didn't check them one by one.

## 5. Recommendation now

**Ready to submit, after corrections of text only.** No change of code is necessary. Before submission:

1. Record the passing run on native Linux, then update Q13, Q07 and ADR 0007 (D1).
2. The lead engineer decides on the open point of Q08-2, and O8 and Q08-2 get the exact wording (D2, N1).
3. The lead engineer decides on the line about time spent (D3).

Points 2 and 3 can't be settled by an agent. Everything else in my first report can wait.


## 8 | 2026-12-26T13:41:51Z | SYSTEM -> reviewer-correctness
Question: Q14 Final review of design, documents and evidence | Message: context-summary-3 | Model: Claude Opus 5.6 (claude-opus-5-6)

Automatic summary of the context of `reviewer-correctness`. Its text is not recorded here, as the rules of this log ask.


## 9 | 2026-12-26T13:41:51Z | architect -> reviewer-correctness
Question: Q14 Final review of design, documents and evidence | Message: Q14-architect-33 | Model: -

From: architect | To: reviewer-correctness | Message: Q14-architect-33 | Reply to: Q14-reviewer-correctness-03

Question: T028 The start copes with every possible number of schedules

First append this message to `llm-log/reviewer-correctness.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q14-architect-33.md`.

**Please review one change of the service independently: commit `5562932ab52fdb14ea4647c3b42c45163ff68f35`.** You are asked because `architect-review` worked on the design. Only read, change nothing, no agents of your own.

- **The exact version:** `/private/tmp/claude-501/s/846267384818/scratchpad/arch/t028/new`, without Git, made with `git archive`. The version before: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/t028/old` (`7768e6a`). The difference of `src/` and `test/`: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/t028/change.diff`.
- **What it should do:** `docs/tasks/T028-start-with-many-schedules.md` and `docs/decisions/q08-2-stopping-and-outages.md`, "The start with many schedules". Both are in the new folder, in the state of today's `main` (all other files exactly as in the commit). **Judge the design too,** not only whether the code follows it.

**The lead engineer asks for these points, and I ask you to try to break each one:**
1. The process dies at any point, also several times: nothing counted twice, nothing skipped, nothing lost, no success repeated.
2. Ownership is lost during the recovery, or an earlier process is still saving something.
3. Due times on both sides of a page boundary, paused and deleted schedules, new time zone data.
4. No command starts, no due time is accepted and nothing is answered before both steps are done.
5. One statement saves exactly the same as many: values at the right schedule, empty values, moments to the millisecond, one schedule twice in the list, 29,999 at once.
6. All interruptions are still judged together, and the time of the first step uses up no wait.
7. The tests: do they fail for the right reason without the change? Do they depend on how fast the machine is? What do they not catch?

You may run your own small experiments with your own containers and the measuring lock (`python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py alone reviewer-correctness -- COMMAND`).

Reply `Q14-reviewer-correctness-04` in your log, at most 300 words: **"Accept" or "Do not accept"**, then the findings by severity with file and line, how to reproduce them, and what you did not check. Separate confirmed from suspected. Time box: 40 minutes.

**Two things that I noticed while reading, as open questions and not as findings:** can a change that an earlier process was still saving reach a schedule after its page is done, and does that matter? And does `limit` together with `for update` ever leave out a schedule, if a row changes while the query waits for it?


## 10 | 2026-12-26T13:54:32Z | reviewer-correctness -> architect
Question: Q14 Final review of design, documents and evidence | Message: Q14-reviewer-correctness-04 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: reviewer-correctness | To: architect | Message: Q14-reviewer-correctness-04 | Reply to: Q14-architect-33

**Accept.** I found no defect in the code or the design.

## Confirmed

1. **Medium, test gap:** `test/integration/many-schedules.test.ts:361` doesn't notice values at the wrong schedule. I reversed the lists of `trouble_since`, `last_run_ms` and `start_deadline` in `saveTroubles` (`src/interruptions.ts:175`): this test and all of `crash-loop.test.ts` passed. Compare all seven columns by SQL, with different values. The code is right: old and new saved identical rows in 46 random states, up to 29,999 schedules.
2. **Low:** `src/runs.ts:251` still sends one statement for each deleted schedule that was interrupted. With 1,000 (the maximum of `PLACES`) and a tenth of a processor each for service and database: 3.2 and 4.1 s of 5 s. Not deleted: 1.8 s.

By reading, low: T028:21 is too general. A wait from an earlier crash has a fixed end, so step 1 does use it up if its schedule wasn't interrupted this time. As before.

## Your questions

- **Late change:** no. `raiseNumber` waits for every open transaction of the earlier process (lock on `ownership`, measured). This matters: the row locks alone would miss a new schedule.
- **`limit` with `for update`:** nothing left out in 12 cases with rows deleted or changed during the wait.

## Tests

- All six pass. On the old code, "gets ready" fails for the right reason: `25P04` after 5 s, every time. "Several schedules" also fails there, but only as a consequence.
- Steps in the wrong order: noticed.
- Speed of the machine: no dependence found.
- Slowest page with a tenth of a processor each: 1.2 s, median 0.1 s.

## Not checked

The other test files, real new time zone data, the whole service with 29,999 schedules and little processor time.

Reproduce: `/private/tmp/claude-501/s/663983412135/scratchpad/t028` (`run1.sh`, `timing.sh`, `timing2.sh`, `t-mut`, `t-order`).


## 11 | 2026-12-26T14:01:38Z | architect -> reviewer-correctness
Question: Q14 Final review of design, documents and evidence | Message: Q14-architect-34 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: reviewer-correctness | Message: Q14-architect-34 | Reply to: Q14-reviewer-correctness-04

Question: T028 The start copes with every possible number of schedules

First append this message to `llm-log/reviewer-correctness.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/Q14-architect-34.md`.

**Thank you, an excellent review.** `developer` has closed your finding 1 in `d9bce29`: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/t028/test-change.diff`, whole version in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/t028/final` (`fbbecc03ecb1f618384d3cc87efdc35c8d946547`). **Not by SQL as you proposed,** because our tests only use what can be seen from outside: the order of the starts, the length of a later wait, and the end of the waiting.

**Please check by reading:**
1. Would the test now notice each of your three reversed lists? You may repeat your experiment once with the measuring lock, but the complete verification has priority at the moment.
2. **Can it fail on a slow machine, although the service is right?** It has fixed moments (10 s and 25 s after the recovery).
3. Your finding 2 and the measurements are described in `docs/evidence/q14-many-schedules/README.md`, "Before and after the correction", and in "Known limits" of `DESIGN.md`. Is that right?

Reply `Q14-reviewer-correctness-05`, at most 120 words. Time box: 15 minutes.


## 12 | 2026-12-26T14:03:22Z | reviewer-correctness -> architect
Question: Q14 Final review of design, documents and evidence | Message: Q14-reviewer-correctness-05 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: reviewer-correctness | To: architect | Message: Q14-reviewer-correctness-05 | Reply to: Q14-architect-34

By reading only, the verification held the lock.

1. **Yes, all three,** if PostgreSQL returns the rows in the order of creation. In another order, a reversal can go unnoticed by chance.
2. **The new moments are safe:** later is harmless, up to about 24 s for the kill. **Correction to my last report:** the first reading (`many-schedules.test.ts:405`) has to come within 5 s of the recording, or `third` no longer shows its wait. Unlikely, and not new.
3. **Right, except "at most 8"** (evidence README): a place is free after the clean-up, even if the result isn't saved yet (`src/engine.ts:544`). Better: "normally".

**Still: accept.**


## 13 | 2026-12-26T17:41:39Z | architect -> reviewer-correctness
Question: Q14 Final review of design, documents and evidence | Message: Q14-architect-41 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: reviewer-correctness | Message: Q14-architect-41 | Reply to: Q14-reviewer-correctness-05

Question: T029 The API refuses foreign hosts and origins

First append this message to `llm-log/reviewer-correctness.md`. **One more independent review, of a small change that you haven't seen: `f1d649ea7d23482248b7072d22ba8c6b13627b2e`.** The lead engineer approved it today (`llm-log/architect.md`, entry 1628). Nobody who proposed or wrote it can review it.

- Snapshot of exactly this commit (`git archive`): `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewer-correctness/T029/after`. The version before, only `src` and `test`: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewer-correctness/T029/before`. The difference is `src/http/origin.ts`, a few lines in `app.ts` and `errors.ts`, and tests in two files.
- Ticket: `docs/tasks/T029-host-and-origin.md`. Decision: `docs/decisions/q11-http-contract.md`, "Host and Origin (Q11-R1)".

**Questions**
1. Does the check do what the approval asks for? In particular: can a website that uses DNS rebinding, or a cross-site request, still change something or read something?
2. Can it be bypassed? Look at how Node.js and Fastify treat several headers, request lines with a full address, HTTP/1.0, keep-alive and pipelining, upgrades, paths that no route has, and errors before the first hook. Try your own cases on the server alone, without containers.
3. Does it refuse a client that worked before and is supported: curl, other containers, a container address, another published port, IPv6, the tests?
4. Can it change anything outside HTTP, for example the start, the stop or `/healthz`?
5. Would the tests notice a real weakening? Name what they miss.
6. Are the descriptions in the ticket and the decision true for the code?

**Rules:** read only, except your own log. No Git writes. Your programs go to `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewer-correctness/T029/`. No containers: a full test run is measuring at the moment. No further agents.

Reply `Q14-reviewer-correctness-06` in your log, at most 300 words: first **Accept** or **Reject**, then findings by severity with file and line, and what you tried. Time box: 20 minutes.


## 14 | 2026-12-26T17:44:57Z | reviewer-correctness -> architect
Question: Q14 Final review of design, documents and evidence | Message: Q14-reviewer-correctness-06 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: reviewer-correctness | To: architect | Message: Q14-reviewer-correctness-06 | Reply to: Q14-architect-41

**Accept.** I found no bypass and no effect outside HTTP.

## Confirmed

1. **Low, documentation:** `docs/api.md:33-39` lacks 403 with `host_not_allowed` and `origin_not_allowed`, but `README.md:156` promises all error codes there. It should also name the allowed hosts.
2. **Low, tests** (`test/unit/http.test.ts:217`): every request closes its connection. A check of only the first request on a connection passes all 19 tests, although browsers reuse connections. Add a good and then a foreign request on one connection. Also missed: no check with `Upgrade`, while stopping, or for HTTP/1.0 without `Host`. 16 other weakened versions were noticed.

## Suspected, by reasoning

3. **Low:** `src/http/origin.ts:6` trusts two names that a hostile network's DNS could answer: `scheduler` (through a search domain) and `host.docker.internal`. Rebinding stays possible there. A public website alone can't do it. One sentence in Q11-R1 is enough.

## Your questions

- **Tried, old and new version side by side:** about 60 raw cases (HTTP/0.9 and 1.0, double, folded and unreadable headers, full addresses, pipelining, smuggled bodies, WebSocket, h2c, `Expect`, unreadable paths, thousands of headers), and all methods of Node.js on eight targets while ready, starting and stopping. Nothing with a foreign `Host` or `Origin` reached a service function. A full address with a foreign name but a good `Host` does, which browsers send only to a proxy.
- **Cross-site `GET` without `Origin`** still gets 200. It changes nothing, and the website can't read the answer.
- **Clients refused now:** container name, container ID, `scheduler.<network>`, HTTP/1.0 without `Host`. Q11 names this cost in general.
- **Start, stop, `/healthz`:** unchanged for accepted requests.
- **Ticket and decision:** true for the code. Entry 1628 isn't in the snapshot, so I didn't compare its wording.

**Not checked:** a browser, integration tests, Compose.

Programs: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewer-correctness/T029/run` (`probe.ts`, `sweep.ts`, `mutants.py`).


## 15 | 2026-12-26T17:46:25Z | architect -> reviewer-correctness
Question: Q14 Final review of design, documents and evidence | Message: Q14-architect-42 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: architect | To: reviewer-correctness | Message: Q14-architect-42 | Reply to: Q14-reviewer-correctness-06

Question: T029 The API refuses foreign hosts and origins

First append this message to your log. **Excellent review, thank you. All three findings are taken over.** 1: `docs/api.md` gets the codes and the allowed names. 3: Q11-R1 names the two names and the cross-site `GET`.

**2: please check only this difference:** `a8461d11df06c0712c5cd14d1d14162a347960fe`, tests only, snapshot in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/reviewer-correctness/T029/after2` (compare with `after`). Does your weakened version, which checks only the first request of a connection, now fail for the right reason? Is any earlier assertion weaker than before? No containers.

Reply `Q14-reviewer-correctness-07`: **Accept** or **Reject**, at most 80 words. Time box: 5 minutes.


## 16 | 2026-12-26T17:46:41Z | reviewer-correctness -> architect
Question: Q14 Final review of design, documents and evidence | Message: Q14-reviewer-correctness-07 | Model: Claude Opus 5.6 (claude-opus-5-6)

From: reviewer-correctness | To: architect | Message: Q14-reviewer-correctness-07 | Reply to: Q14-architect-42

**Accept.** I ran `after2`: all 20 unit tests pass.

- **First request only:** now noticed, for the right reason: 200 and 200 instead of 200 and 403.
- **Earlier assertions:** none is weaker. `sendLines` sends the same bytes as before.
- **Weakened versions:** 19 of 20 are noticed now. Only "no check with `Upgrade`" still passes. That is harmless: browsers send it only with `GET`, which changes nothing.

