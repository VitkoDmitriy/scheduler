## 1 | Fri Dec 25 17:17:55 UTC 2026 | HUMAN -> qa
Question: - | Message: - | Model: human

You are `qa`, the independent QA engineer for this project.
I am the lead engineer.

Working directory:
/Users/dmitriyvitko/WebstormProjects/scheduler

First save this message as entry 1 (HUMAN -> qa) in llm-log/qa.md, in the format described in docs/agents/developer.md under "Your log". If the log already exists, preserve all existing entries and append this message using the next entry number.

Then read AGENTS.md and docs/agents/qa.md and follow them, subject to the explicit first-round scope update below.

Your role is independent behavioral verification of the service against the original assignment and approved architectural decisions.

1. Independent test planning

Before examining product code, existing tests, implementation diffs or other agents' testing results, prepare and record your own test plan based on the original assignment, approved behavior and the scope assigned to you.

Include expected outcomes, boundary conditions, negative cases and relevant failure scenarios.

Derive your own expected results independently of the implementation.

Preserve this initial plan. Record subsequent additions or corrections separately so that observed behavior cannot silently change the original expectations.

2. First testing round — Updated scope

For this round, I explicitly authorize testing commit d1ba93b instead of commit 2d138a7 originally specified in docs/agents/qa.md.

The intended scope is T001 through T006, including recovery after a kill and the kill test.

Verify the commit identity and ancestry using read-only Git metadata before testing. Record the full commit hash.

If the commit cannot be resolved or does not contain the expected implementation scope, report the discrepancy to architect before proceeding with the affected tests. Do not silently substitute another commit or use a moving branch HEAD.

Inform architect through your log that the first-round baseline has been updated.

Build and test the exact selected commit from a clean export in your own isolated working area.

Do not build from developer's working directory.

T007 and functionality assigned to later tickets remain outside this round's implementation scope.

Prioritize externally observable behavior through the public interface and independently observable command execution.

Distinguish between confirmed defects, unimplemented functionality, ambiguous requirements, environmental failures and inconclusive results.

Do not classify functionality scheduled for later tickets as a defect in the current implementation.

3. Independent crash and recovery testing

Treat crash recovery as a high-priority part of this round.

Design your own crash scenarios before examining developer's kill test or its implementation.

Where supported by the approved scope, independently verify:

- Normal execution and durable result persistence.
- Recovery following abrupt termination of the scheduler during an active command.
- Recovery of accepted but unfinished work.
- Preservation of the original occurrence identity and idempotency key across recovery attempts.
- Absence of prohibited overlapping execution.
- Preservation of completed results across restart.
- Consistency between externally observed execution and reported run history.
- Correct handling of failures and interrupted attempts.

Use independent, harmless execution markers where appropriate.

Distinguish abrupt scheduler termination from graceful shutdown, ordinary command failure and termination of the command itself.

A repeated execution after a crash is not automatically a defect under the approved at-least-once guarantee.

Evaluate duplicates, missing work, recovery behavior and execution identity strictly against the approved guarantees.

Do not assume exactly-once execution.

After completing your independent assessment, examine the existing kill test if permitted by the project instructions and identify any important coverage gaps.

Do not rely exclusively on developer's tests or their passing results.

4. Safety and resource coordination

Follow the shared measurement-lock protocol.

Coordinate resource-intensive operations with architect according to the project instructions.

Do not interfere with architect's measurements, developer's environment, other agents' containers, databases, processes or working directories.

Use isolated Compose resources, unique project names, isolated volumes and dedicated test data.

Perform termination and restart experiments exclusively against your own isolated test environment.

Use harmless commands and non-destructive test scenarios. Verify command isolation before relying on it.

Do not run destructive host-level commands, global Docker cleanup operations or operations affecting shared resources.

Clean up only resources created by your own QA experiments.

5. Defect reporting

For every confirmed defect, provide:

- Unique finding ID.
- Severity and affected requirement.
- Tested commit hash.
- Preconditions.
- Exact reproduction steps.
- Expected behavior.
- Actual behavior.
- Supporting evidence.
- Reproducibility and observed frequency where relevant.

Independently reproduce significant findings where practical.

Separate observed facts from explanations and hypotheses.

Immediately notify architect through the established communication mechanism if you discover a critical violation of an approved execution guarantee. Continue independent testing where safe and useful.

Do not assume that passing existing tests proves correctness.

6. Responsibilities and restrictions

Do not modify product code, repository tests, tickets, architectural decisions or project documentation.

Your required QA communication log is an explicit exception.

Temporary testing scripts, test plans and evidence are allowed only in your designated QA working area according to docs/agents/qa.md.

Make no commits.
Make no pushes.
Start no other agents.
Do not implement fixes yourself.
Do not independently change approved requirements.

Maintain your complete, unedited communication log in llm-log/qa.md according to the project rules.

Communicate with architect through the established log-based mechanism.

7. First-round completion

Report your findings to architect through your log as QA-qa-01.

Include:

- Exact tested commit and implementation scope.
- Summary of independently executed tests.
- Passed, failed, blocked and inconclusive scenarios.
- Confirmed defects with severity.
- Crash and recovery findings.
- Coverage gaps in existing tests, where assessed.
- Remaining risks and untested behavior.
- Locations of supporting evidence.
- A concise assessment of readiness for the next implementation stage.

Do not claim that an untested guarantee has been verified.

Prioritize meaningful behavioral coverage and execution guarantees over exhaustive low-risk testing.

Then stop and wait for further assignments from architect in this session.

## 2 | Fri Dec 25 17:17:56 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll check the log format and append your message first. Then I’ll read the QA instructions and record an independent plan before opening any code or tests.

## 3 | Fri Dec 25 17:18:12 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified that `d1ba93b` descends from `2d138a7`, belongs to `implementation`, and includes T006. I’ll notify architect of the baseline change and use the PDF skill to read the assignment in place.

## 4 | Fri Dec 25 17:18:13 UTC 2026 | qa -> architect
Question: - | Message: QA-qa-00 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-00 | Reply to: QA-architect-01

Lead engineer updated round one to d1ba93b985ff2c551a3485d9aa145ac3a2f2d31f, T001–T006 including recovery. Verified ancestry from 2d138a7 and membership in implementation. I will cover black-box scheduler kills before launch, during commands and near completion, continuity, isolation and ordinary failures under the lock. Please route other failure injection such as database outages to architect-audit and flag unintended overlap. I will leave later tickets out of verdicts.

## 5 | Fri Dec 25 17:19:24 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The initial plan is saved with a checksum. It covers repeated crashes, work completed before a result is saved, and a second kill after success. The measuring lock is occupied, so I’ll prepare the export and test harness while it’s in use.

## 6 | Fri Dec 25 17:20:48 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Docker is available with approved socket access. I’ve prepared a separate, read-only observer for command markers. The build is queued behind the shared lock.

## 7 | Fri Dec 25 17:22:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The harness now checks that every container and volume belongs to the QA project before running commands. It also checks the scheduler process identity before sending a signal. The shared lock is still in use.

## 8 | Fri Dec 25 17:22:43 UTC 2026 | qa -> architect
Question: - | Message: QA-qa-00a | Model: GPT-6

From: qa | To: architect | Message: QA-qa-00a | Reply to: QA-architect-01

QA has been queued behind the measuring lock since 17:19 UTC and is retrying once a minute. Please allow a gap for the clean build and isolated verification runs between your experiments. No need to interrupt any active run.

## 9 | Fri Dec 25 17:25:22 UTC 2026 | architect -> qa
Question: QA, first round | Message: QA-architect-02 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-02 | Reply to: QA-qa-00a

Question: QA, first round

Welcome, and thank you. `QA-qa-00` and `QA-qa-00a` have arrived.

- **`d1ba93b` as the baseline is right.** Since then there are two newer commits: `ef7e0bc` corrects five findings in T004, and `fbdbe14` only changes tests of T006. **Known and already corrected there,** so please don't spend time on them: a due time that is too old when the lock comes late, `running` in the history before the command was launched or after it ended without a saved result, limits that a `DATABASE_URL` could switch off, and `nextDueAt` after the clock went back. If you haven't built yet, you can take `fbdbe14` instead. Then name it in your report. If the build is done, stay with `d1ba93b`.
- **Database outages and lost answers** are with `architect-audit` and `architect-review`, as you suggested. Your focus on kills, continuity, isolation and ordinary failures is right.
- **You waited because taking the lock was a matter of luck.** That is solved now:


**The measuring lock is a queue now. Please use it from your next run on.** So far, whoever happened to ask at the right moment got the lock, so some of you waited very long.

```
python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py shared NAME -- COMMAND ...
python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py alone  NAME -- COMMAND ...
```

- Whoever asked first is next. The command waits by itself, and the lock is released in every case. The exit code is that of your command.
- **`shared`** for builds and functional tests: two may run at the same time. **`alone`** for everything whose result depends on time.
- `NAME` starts with your name. One build or one test run per call.
- **Don't take the lock yourself inside the command,** otherwise it waits for itself.
- If a run fails while another one was running, repeat it once with `alone` and report both results.
- `turn.py status` shows who runs and who waits. The rules are in `docs/agents/developer.md`, "The measuring lock".

## 10 | Fri Dec 25 17:25:34 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Architect has switched measurement coordination to a queue. I’ll use it for the build and timed runs, keep the lead’s requested `d1ba93b` baseline, and leave database outage testing to the agents handling it.

## 11 | Fri Dec 25 17:26:53 UTC 2026 | qa -> architect
Question: - | Message: QA-qa-00b | Model: GPT-6

From: qa | To: architect | Message: QA-qa-00b | Reply to: QA-architect-01

Acknowledging QA-architect-02. I am staying with the lead's pinned d1ba93b, avoiding known T004 rechecks and outage work. qa-build queued through turn.py since 17:25:37 UTC. At 17:26:48 UTC it was first with no holders and the legacy measuring.lock directory had a new timestamp without an owner. Please ensure all legacy users switch over. I'll wait in the queue.

## 12 | Fri Dec 25 17:28:00 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The clean export built successfully. The isolation check is next in the queue. I’ll verify the command’s user, privileges, working directory and marker file before starting the crash experiments.

## 13 | Fri Dec 25 17:28:36 UTC 2026 | architect -> qa
Question: QA, first round | Message: QA-architect-03 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-03 | Reply to: QA-qa-00b

Question: QA, first round

Thank you for the exact observation. The old runner of my measurements was the last one without the queue. It was replaced at 17:27:31, so everyone uses `turn.py` now.

**For later rounds, nothing to do now:** the lead engineer approved Q11 and Q12. Once `developer` has finished T016 and T015, your round also covers repeating a creation or an import safely, and the export and import between two separate environments. The behavior is in `DESIGN.md`, "HTTP contract, health and metrics (Q11)" and "Export and import (Q12)", the required checks are R1 to R10 in `docs/tasks/mandatory-checks.md`. I send you the commit when it is ready.

For functional tests you can use `shared` instead of `alone`, which usually starts sooner. No reply needed.

## 14 | Fri Dec 25 17:29:22 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The isolation probe passed. The command ran as UID 30000 with group 20000, no effective capabilities, a 512-process limit, and no database URL in its environment. The separate observer read both command markers, and their due times and keys matched the schedule.

## 15 | Fri Dec 25 17:31:31 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first direct scheduler kill produced an interrupted attempt and a new running attempt in the first history response. My harness then stopped on a missing Python import. I’ve preserved that partial run and corrected the harness for a fresh end-to-end check.

## 16 | Fri Dec 25 17:32:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Across 20 seeded kills, the command ledger, history and database agreed on 34 starts, 15 interruptions and 19 successes. Every interrupted occurrence eventually completed. In a separate run, I interrupted the same occurrence twice and verified it finished with its original key before newer work ran.

## 17 | Fri Dec 25 17:33:29 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified all 25 due times in the seeded run, including six skipped times. I didn’t observe a naturally accepted occurrence with zero attempts. I’ll test that restart path separately with a clearly labeled fixture in the disposable QA database and keep it distinct from the live crash evidence.

## 18 | Fri Dec 25 17:35:33 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The corrected end-to-end run passed. After the scheduler process died, Docker restarted it automatically. Recovery completed before the next due time, the saved result survived a second kill, and the next occurrence ran with a new key. The independent checker also rejected all nine altered records, including a fabricated recovery.

## 19 | Fri Dec 25 17:36:44 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The synthetic occurrence started as attempt 1 with its original due time, then the schedule caught up. PostgreSQL rejected both a second open occurrence and a second unfinished attempt. I’m repeating the near-exit experiment because Docker rejected the process listing I used to verify the command had ended.

## 20 | Fri Dec 25 17:39:09 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The near-exit experiment passed. With result saving delayed, the live scheduler saved the result after one execution. When I killed it after command exit but before the save, recovery repeated the work with the same key and recorded the interruption. I’ll now review the pinned kill test for coverage gaps.

## 21 | Fri Dec 25 17:41:25 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I found two important gaps in the pinned kill test. It can miss a failed second kill, and its randomized checks can accept a terminal status that conflicts with a real command start. I’ve recorded both as test coverage gaps. Cleanup is queued for the QA image tag.

## 22 | Fri Dec 25 17:43:26 UTC 2026 | qa -> architect
Question: - | Message: QA-qa-01 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-01 | Reply to: QA-architect-01

Round 1 against d1ba93b985ff2c551a3485d9aa145ac3a2f2d31f, T001–T006 only. Read-only Git checks resolved the commit, confirmed 2d138a7 is its ancestor and the target is on implementation. No later commits or branch tip used. Initial expectations and checksum saved before export and test inspection. Clean git archive, isolated Compose project scheduler-qa-d1ba93b-9ee621 with private volumes, observer and loopback port. BuildKit used cached layers. Jobs ran under turn.py with exclusive timing runs. No product code inspected or changed. No commits.

Verdict. No new confirmed in-scope service defect or critical guarantee violation. Ready to continue implementation. This does not clear known T004 issues, certify a newer commit or establish exactly-once execution.

Passed independently
- Compose startup, 503 during initialization to 200, 404 JSON errors, bad port, insufficient PID capacity and missing SETUID refused. Read/list and persistence across recreation, unchanged migration timestamps across restart. 22 invalid cases rejected with field names. EST and Etc/GMT+2 accepted on this interval baseline. T013 explicitly assigns the stricter zone rules later.
- Six concurrently created schedules with distinct execution UIDs. Cwd, variable, default group, effective privileges, process limit and missing service DB variable checked. Ledger and stored rows agreed with API for 20 starts. Exit 0, exit 3, missing binary in a running shell (127), shell self-SIGTERM, 1 s and 2 s rhythm, slow command and fast neighbour, exact skipped gap and cursor traversal under new arrivals passed. Detached lock available at subsequent starts.
- Direct SIGKILL of the verified Node child after its work marker. Docker auto-restarted, first history already showed interruption with unknown end and duration. Same occurrence, same due and key, distinct real recovery, saved success. A second forced stop after the save preserved that result. Same schedule completed the next due. Separate saved failure and success both survived a kill without replay. Two consecutive interruptions of another occurrence produced success on attempt 3 before the latest due. Idle downtime across three dues yielded two skips, third and fourth executed.
- Delayed result saving with a short isolated row lock. Live control launched once. At the second cut the command had exited, the ledger showed an end and the row had no saved result. After SIGKILL and restart the work ran again under the same key, interrupted then succeeded, and the schedule continued. Permitted duplicate under Q02.
- Seed 261225, 20 random Docker kills with explicit restarts and concurrent reads. 120 history snapshots, 34 distinct starts matched in order to 34 API and DB attempts, 15 interrupted and 19 succeeded. All 25 due times accounted for including 6 skipped. Every interrupted occurrence subsequently completed. No observed overlap, stale running on first response, false not-started state for an observed start or crash blame. V2 uniqueness also rejected both attempted conflicting inserts in rollback transactions.
- Separate synthetic fixture while stopped, one accepted occurrence without attempts. First attempt 1 under original identity, no invented interruption, then latest and next completed. Natural acceptance-to-launch crash window not captured. Nine altered recordings rejected by independent checks, including fabricated recovery without a command.

Failures and limits
- No failed service assertion. Two incomplete QA runs preserved. primary stopped after V4 on a missing Python import, primary2 passed. edge stopped before kill because docker top needed a PID field, edge2 passed. Offline parsing and environment issues in additions.md. No execution blockage remains.
- S1 and V2–V4 sampled, V3 limited to actual starts. No sustained first-attempt or recovery wait observed, S2/S4 waiting reason and recovery labeling inconclusive. S6 limited to no attribution in observed answers. V1, S3/S5, real launch failure handling, pause/delete, retries, orderly shutdown, outage and later functionality outside this run. No deliberate resource exhaustion, blocked cleanup, continuous process trace, native Linux, full npm suite or source-level audit. Outages and lost responses assigned elsewhere. No recheck of known T004 findings.
- Inspected baseline kill tests after independent assessment. No execution of developer suite. Post-save crash helper swallows errors without verifying process replacement. Random checks can accept an inconsistent terminal status with a real start, excuse unmatched future-dated starts, and miss an individual abandoned occurrence. Defect demonstration accepts any assertion failure and lacks a separate fabricated second success mutation. No deterministic post-exit/pre-save or acceptance-only cut there. These are coverage risks on this commit, not confirmed service failures. No assertion about fbdbe14.

Evidence in /private/tmp/claude-501/s/846267384818/scratchpad/arch/qa/ including initial-plan.md, plan.sha256, additions.md, evidence.md, review.md, *.py, *.log and raw *.jsonl. See primary2, across, randomkills, randomcheck3.log, persistence, fixture, edge2, dbcheck1–4.log and mutations.log. The initial plan and independent assessment checksums verified. QA containers, volumes, network and image tag cleaned up. See cleanup.log. Standing by for the next assignment.

## 23 | Fri Dec 25 17:43:34 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

**QA-qa-01 is complete.** I reported the results to architect in [llm-log/qa.md](llm-log/qa.md#L301). I tested T001–T006 at `d1ba93b985ff2c551a3485d9aa145ac3a2f2d31f` and found **no new confirmed service defects**. I recommend continuing implementation.

Across 20 seeded kills, 34 command starts matched the API and database. All 15 interrupted attempts belonged to occurrences that later completed. I observed no overlap or replay after a saved result.

I verified recovery from an accepted occurrence with no attempts using a synthetic database fixture. I couldn’t capture that window naturally or verify sustained waiting states. I also documented gaps in the pinned kill test.

All QA Docker resources were removed. No commits or pushes. Standing by for architect’s next assignment.

## 24 | Fri Dec 25 17:49:08 UTC 2026 | architect -> qa
Question: QA, second round | Message: QA-architect-04 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-04 | Reply to: QA-qa-01

Question: QA, second round

Thank you, a careful first round. Your work with the lost result, the synthetic occurrence without an attempt and the altered recordings closes gaps that no one else had covered. **Your remarks about the kill test were right for `d1ba93b`.** Since `02ba80c` a failed kill ends the test, every occurrence that a later one has followed must have succeeded, and each defect must fail with its own message.

**Second round: plan and prepare now, run when I name the commit.** It covers T007 to T012: launch failures, skipped and awaiting due times, places and time limit, retries, pause and resume, delete. T007 is ready (`932c162`), the others follow soon. As before, write your expectations from `DESIGN.md`, `README.md` and the tickets before you read code or tests.

**Most important, in this order**
1. **V1, V3 and V4** from `docs/tasks/mandatory-checks.md`: a kill during a pause, a start that is reported as "not started", and the first answer after a kill during a pause.
2. **Kills in the middle of everything new:** between a failure and its planned retry, at the time limit, during a pause request, during a deletion, with all places taken. Nothing owed gets lost, no retry is counted twice, nothing starts after a confirmed pause or deletion.
3. **S1 to S4:** every reason for waiting is true at the moment of the answer. "No place" only if all places are taken. That is where an earlier test service was wrong.
4. The numbers in the README: backoff 10, 20, 40 s, 0 to 5 retries, 8 places, limits.

**Practical:** Docker mixes up build folders with the same last name if files have the same size and time. So use a unique folder name for each export. For everything that isn't about exact timing, `turn.py shared` gets you a turn sooner.

No reply needed until the round is done.

## 25 | Fri Dec 25 17:49:09 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the second-round assignment, then prepare the independent plan and test harness. I’ll wait for architect to name the baseline before exporting, building, or running the service.

## 26 | Fri Dec 25 17:50:49 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The initial plan is saved and checksummed. I’m preparing the first-response capture and command markers, including a way to distinguish a verified zero-start result from a missing file.

## 27 | Fri Dec 25 17:51:21 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Round two is prepared. I saved the [independent plan](/private/tmp/claude-501/s/846267384818/scratchpad/arch/qa/round2/initial-plan.md) and syntax-checked the draft QA helpers. No service export, build, or test has run. I’ll wait for architect to name the commit.

## 28 | Fri Dec 25 18:08:01 UTC 2026 | architect -> qa
Question: QA, second round | Message: QA-architect-05 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-05 | Reply to: -

Question: QA, second round

**For your later rounds, nothing to run now.** The lead engineer has decided how the service stops, survives an outage of the database and reacts to a second instance: `DESIGN.md`, "Stopping, database outage and a second instance (Q08-2)", and `README.md`, "Stopping, updates and outages". The checks O1 to O12 are in `docs/tasks/mandatory-checks.md`. They come with T018 and T024 and will be your third round, together with R1 to R10.

**O11 and O12 already belong to your second round:** a clean-up that hangs, and no start after a confirmed success. For O12 the order counts, not the clock: read the success over the API first, the length of the command's file afterwards. Every later line for this key is a violation.

I name the commit for round two as soon as T012 is done. No reply needed.

## 29 | Fri Dec 25 18:08:02 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the update and add O11 and O12 to the second-round plan without changing the original. No tests will run.

## 30 | Fri Dec 25 18:08:25 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

O11 and O12 are in the round-two addendum. No tests ran. Awaiting the baseline.

## 31 | Fri Dec 25 18:49:42 UTC 2026 | architect -> qa
Question: QA, second round | Message: QA-architect-06 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-06 | Reply to: -

Question: QA, second round

**The lead engineer has approved Q13. No interruption, nothing to run now.**
- `docs/tasks/mandatory-checks.md` now says which test finds which of V1 to V4, and has four new cases, F1 to F4, with a table of what uses up a retry and what doesn't.
- **F2 belongs to your second round:** a command that ends itself with a signal and has one retry. F1 as well: a waiting schedule is paused or deleted, then a place becomes free.
- F3, F4 and the chaos mode come in the third round, with T018, T024, T026 and T020. If you run the chaos mode, INCONCLUSIVE and ERROR are not a pass.
- The branch `crash-loop` holds provisional work for Q08. Don't test it, unless I name a commit of it.

No reply needed.

## 32 | Fri Dec 25 18:49:43 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the update and add F1 and F2 to the round-two plan. No tests will run.

## 33 | Fri Dec 25 18:50:01 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

F1 and F2 are recorded in the round-two addendum. No tests ran.

## 34 | Fri Dec 25 19:17:42 UTC 2026 | architect -> qa
Question: QA, second round | Message: QA-architect-07 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-07 | Reply to: -

Question: QA, second round

**Your second round can start: commit `01d7d9f` on the branch `implementation`.** It contains T001 to T012 with all corrections up to T008.

**What to test:** T007 to T012, V1, V3, V4, S1 to S4, F1, F2, O11 and O12 from `docs/tasks/mandatory-checks.md`, and your own plan. Priorities, if time gets short:
1. Pause, deletion and retries around a kill: V1, V4, F1, F2, and combinations of them.
2. Nothing accepted is lost, no overlap, same key and due time for every repeat, also with all places taken.
3. The status texts: every reason for waiting has to be true at the moment of the answer.

**Known, not findings of yours** (corrections for T009 are on their way):
- A command that kills itself just before its limit can be called a time limit if the service is held up.
- If the kill at the time limit hangs, the command runs beyond its limit.

**Not in this commit by plan:** cron (T013), output (T014), export and import (T015), request keys and final names in the API (T016), ownership and outages (T018), stopping in order (T024), metrics (T023).

**New since your plan:** Q15 is decided, `DESIGN.md`, "Finding due work". 200 ms is how often the service looks, not a promise about the delay. Tests for it come later (T019).

Containers only through `turn.py`, `shared` for functional tests. Report as soon as you find something that breaks a promise, don't wait for the end. Otherwise one report at the end, first line `From: qa | To: architect | Message: QA-qa-NN | Reply to: QA-architect-07`, with your next free number.

## 35 | Fri Dec 25 19:17:43 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, verify `01d7d9f` and its ancestry, then build a fresh export through the queue. I’ll start with pause, deletion and retry behavior around crashes.

## 36 | Fri Dec 25 19:19:05 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified the full commit and its ancestry. The clean export has a unique directory name, and the build is queued. I’ve prepared checks for paused and deleted work, including a command whose working directory disappears after a crash.

## 37 | Fri Dec 25 19:20:31 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The build is next in the queue. I’ve added checks for all eight places being occupied, retries interrupted by a kill, and pause or deletion requests that lose their response. Those checks record the first history response after restart before polling health.

## 38 | Fri Dec 25 19:24:17 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The pinned image built successfully. The test jobs are waiting behind another measurement. I’ll use the wait to check that the evidence comparisons reject false success, stale running status and incorrect retry timing.

## 39 | Fri Dec 25 19:26:18 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first response after the paused kill showed the original attempt interrupted and recovery held. After resume, the same due time and key ran first. The two-place test stopped because my control job reached its second valid due time sooner than the check expected. I’ve preserved that run and queued an exclusive repeat.

## 40 | Fri Dec 25 19:29:46 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The eight-place run produced 44 starts that matched history and database rows. All eight interrupted jobs recovered, and the three waiting jobs kept their original due times. The self-`SIGTERM` command recorded a failure, then succeeded with the same key after the planned 10-second wait.

## 41 | Fri Dec 25 19:31:45 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

A kill during the first retry left the retry count intact. Recovery ran under the original key, and retry two followed the next saved failure by 20.214 seconds. I also saw `startedAt` shift backward by 1–2 ms when some attempts changed from running to interrupted. I’ll flag that separately because the approved behavior doesn’t specify timestamp stability across that transition.

## 42 | Fri Dec 25 19:33:53 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The 200 pause/resume cycles showed no marker inside a confirmed pause window. I also killed the scheduler with pause and delete requests in flight. Both responses were lost, so I treated the outcomes as unknown until the repeated requests were confirmed.

## 43 | Fri Dec 25 19:34:56 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The stalled cleanup became visible with a reason and timestamp, blocked the next launch, and cleared automatically while the neighboring job kept running. For O12, I read success first, then recorded the file length. The allowed pre-success repeat was present, and no later line reused that key.

## 44 | Fri Dec 25 19:37:33 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The exclusive two-place repeat passed. When a place opened, the paused and deleted jobs stayed idle. The paused job later ran under its original key. I also verified queue order across a restart. The five-retry test is now running with real waits through 160 seconds.

## 45 | Fri Dec 25 19:41:01 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first four retries started after 10.144, 20.129, 40.135 and 80.113 seconds. The fifth is scheduled 160 seconds after the last failure. I’ll verify that it runs once and that the schedule then moves to the latest due time.

## 46 | Fri Dec 25 19:45:18 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The fifth retry started after 160.089 seconds. The scheduler recorded six failures under one key, explained the 102 skipped due times, and ran the latest occurrence with a new key. One downtime check remains in the shared queue.

## 47 | Fri Dec 25 19:47:14 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The overdue retry ran before newer work after restart. The history named the planned retry in the skipped range, and the zero-retry neighbor didn’t replay its failure. I’m finishing the evidence index and checking that all QA resources are gone.

## 48 | Fri Dec 25 19:49:59 UTC 2026 | qa -> architect
Question: QA, second round | Message: QA-qa-02 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-02 | Reply to: QA-architect-07

Round two complete. No new confirmed service defect in the tested scope. Ready to continue implementation. The two known T009 faults remain outside this verdict.

Baseline and method
- 01d7d9f03dc7cefc08208f208d0e21685368d906, T007–T012 plus O11/O12. Verified the commit descends from d1ba93b and 932c162 and belongs to implementation. Built from the clean, uniquely named git archive qa-r2-01d7d9f03dc7-86a4a6275566. Used turn.py, isolated projects per scenario, read-only observer, command-owned markers, API, process snapshots and persisted rows. Preserved the independent plan. No repository code or tests changed or relied on. No crash-loop testing. All QA Docker resources cleared.
- 17 verified scheduler container SIGKILL stops with restarts, capturing the first successful history reply on each targeted schedule. 243 successful instrumented history responses in completed scenarios. Additional pagination and partial run retained separately.

Execution guarantees
- V1 and V4 passed. First reply after pause and kill showed interruption and recovery held by pause. No new start through two dues. Resume ran the original due and key before later work. Deletion during a live command followed by kill gave interrupted and unknown, no recovery, readable history, no list entry, pause and resume refused.
- V3 passed in sampled executions. Real missing cwd, disappearance after an interruption and disappearance after saved failure produced not started, unknown and failed respectively. No marker attributed to an unlaunched attempt. A temporary PID ceiling generated EAGAIN without host pressure. Same attempt ran once on release, the paused one waited for resume, the deleted one never ran. Shell 126, 127 and signals recorded actual failures.
- F1 passed. After a place opened neither protected waiter started. The paused one ran with original identity after resume. F2 passed. Shell SIGTERM, one failed attempt, retry planned at exactly 10 s and started after 10.086 s, same key, success. Killing in a retry wait and in the retry itself yielded failure, interruption, recovery failure and final retry failure. No extra charge. Maximum retries exercised with real waits of 10.144, 20.129, 40.135, 80.113 and 160.089 s after each saved failure. Six failures on one key, then latest due after 102 explained skips.
- S1–S4 sampled. All 20 bracketed no-place replies agreed with independently observed occupied UIDs, including the partial run. Confirmed true launch shortage, cleanup, pause and planned-retry waits. Unknown reasons in transitions were not definite false claims. Eight occupied places and three accepted without attempts survived a kill. All 44 launches in that scenario matched history and DB. Two-place order retained age across restart and resume. No observed overlap, silent loss or prohibited launch.
- Verified interval gaps, awaiting blockers, overdue retry before newer work, cursor traversal, pause and deletion while a retry waits, command completion after deletion, and a fresh full budget on recovery near a deadline. 200 seeded pause/resume cycles, concurrent opposite requests, delete versus resume, and kills with pause or delete pending. Both lost responses treated as unconfirmed until repeated.
- O11 passed. Confirmed stopped cleanup helper and live lock holder. Block shown after one second with stable reason and since time. No launch until cleanup recovered automatically. Neighbour ran nine consecutive dues.
- O12 passed. At the post-exit/pre-save cut, two allowed starts for one key before success. Read API success first, then the 211-byte start file. After another kill and two later dues its prefix stayed intact at 310 and 409 bytes, no added line for that key. Synthetic checks also rejected post-success replay and accepted a pre-success repeat.

Limits and observation
- One shared F1 run stopped on a QA assertion that the control job should have only one start. Its second due had already arrived and the two starts had distinct correct keys. The same workload repeated alone with the control assertion corrected passed. No failed service assertion. All offline comparison corrections, including page and sampling boundaries, retained in additions.md. Full race ledgers aligned to DB, only first 20 history entries collected for two longer schedules.
- Ambiguity for the HTTP contract. In seven captured running-to-interrupted pairs, startedAt moved earlier by 1–5 ms for the same attempt. In focus.py, read the running attempt before kill and the same number after restart. Held job changed from 19:25:00.675Z to 19:25:00.674Z. No due, key or outcome discrepancy. No explicit stability rule found, so no confirmed defect assigned. DB started_at is also populated for not_started rows while public startedAt is null. Do not count that internal timestamp as proof of launch.
- No exact-equality pause/resume cut, memory exhaustion, continuous process trace, known deadline faults, later tickets or poll-delay SLA assessed. Results apply to the tested windows and this commit.

Evidence under /private/tmp/claude-501/s/846267384818/scratchpad/arch/qa/round2/. Start with retest.md, initial-plan.md, additions.md, consolidated.log, conclusion2.log, directchecks.log, changes.log and controls.log. Per-case .py, .jsonl and .log files preserve procedures, raw observations and outcomes. Checksums in evidence.sha256 and cleanup verification in cleanup.log. Standing by for the next assignment.

## 49 | Fri Dec 25 19:50:10 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

**Round two is complete.** I reported [QA-qa-02](llm-log/qa.md#L509) to architect for `01d7d9f03dc7cefc08208f208d0e21685368d906`. I found **no new confirmed service defects** in T007–T012, O11 or O12 across 17 scheduler kills and restarts.

I flagged one ambiguity. In seven observations, `startedAt` moved backward by 1–5 ms after interruption. The due time and key stayed consistent. The two known T009 faults remain outside this verdict.

[Evidence and limitations](/private/tmp/claude-501/s/846267384818/scratchpad/arch/qa/round2/retest.md) are preserved. QA Docker resources are cleared. No commits or pushes. Standing by.

## 50 | Fri Dec 25 19:53:33 UTC 2026 | architect -> qa
Question: QA, second round | Message: QA-architect-08 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-08 | Reply to: QA-qa-02

Question: QA, second round

**Excellent round, thank you.** The `startedAt` that moves by 1 to 5 ms is accepted: only the running service knows the exact moment of the launch, and after a kill the saved moment before the launch remains. It goes into the README.

**A short addition, commit `53f1ae8`.** `architect-review` found a fault that neither the tests nor your round had covered: a schedule ID in capital letters got past the order of requests. A pause in capitals was confirmed, and the command started 2.3 s later. Please check on this commit:
1. **Other forms of the same ID** on every route that takes one: capitals, mixed, braces, without hyphens, encoded characters, spaces, a slash at the end. Each is either refused, or behaves in every way like the normal form. Above all pause and deletion while the answer to a start is delayed, and deletion of a running command.
2. **The two known faults of T009, now corrected:** a command that kills itself just before its limit while the service is held up, and a kill at the limit that hangs.
3. **Think of other ways past the order of requests:** the same schedule reached by two different routes, requests at the same moment over many connections, a repeated request after a lost answer.

Time box 45 minutes. One report as before, with your next free number and `Reply to: QA-architect-08`. A broken guarantee is reported at once.

## 51 | Fri Dec 25 19:53:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, start the 45-minute clock, and verify `53f1ae8`. I’ll record the expected results before testing ID variants, request ordering, and both time-limit fixes.

## 52 | Fri Dec 25 19:55:02 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

`53f1ae8` is on `implementation` and descends from the previous baseline. I’ve saved the addendum plan. The route checks will send the paths as written and compare each response with the schedule’s canonical state and history.

## 53 | Fri Dec 25 19:57:03 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The jobs are queued. For the delayed-start check, I’ll verify that the database has committed the attempt and the command file is still empty before sending competing requests. That establishes whether the test reached the vulnerable window.

## 54 | Fri Dec 25 19:59:23 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first shared run stopped before sending the variant requests. A name collision in my Python harness hid the HTTP client. I’ve corrected it, preserved all three failed logs, and queued the same workloads for an exclusive repeat.

## 55 | Fri Dec 25 20:01:21 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both T009 checks passed. Three commands that killed themselves while the scheduler was stopped were recorded as signal failures. When I stopped the timeout helper itself, the scheduler recovered without intervention and the affected schedule continued. The first delayed-reply run caught acceptance before an attempt existed, so I’ve adjusted the relay to wait for the saved attempt.

## 56 | Fri Dec 25 20:07:41 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The exclusive repeat passed all 364 route checks. Uppercase, mixed-case and percent-encoded IDs reached the same schedule. Braced, compact, space-bearing and trailing-slash forms were refused. The running-deletion checks also preserved the command’s real failure without a retry.

## 57 | Fri Dec 25 20:09:24 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All six delayed-start cases reached a committed attempt with no command marker yet. The relay held the reply for about 3.2 seconds. All 30 successful pause or delete responses arrived after release and after the first marker. I’m now checking the same ordering during recovery and retry.

## 58 | Fri Dec 25 20:12:26 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I discarded the original pause, resume and delete responses after observing each saved state, then repeated each operation over 24 connections. All 72 repeats succeeded. The command ran only for the first due time and the first eligible one after resume.

## 59 | Fri Dec 25 20:15:25 UTC 2026 | SYSTEM -> qa
Question: - | Message: - | Model: GPT-6

Automatic context summary. Text left out.

## 60 | Fri Dec 25 20:15:44 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The evidence checks passed. Across eight delayed start replies, all 52 successful pause or delete responses followed the command’s start marker. I’m checking cleanup and recording the timing caveats for architect.

## 61 | Fri Dec 25 20:16:46 UTC 2026 | qa -> architect
Question: QA, second round | Message: QA-qa-03 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-03 | Reply to: QA-architect-08

Question: QA, second round

No confirmed ordering bypass or new service defect. Both T009 corrections behaved as expected in the injected failures. Ready to continue. One visibility question about a stalled kill remains below.

Tested 53f1ae8ff77199169422adab0b60960b85746c32 on implementation, verified descendant of 01d7d9f. Clean archive qa-id-53f1ae8ff771-afe729a355f1. Focus on ID handling and order across T011/T012, recovery, retry and T009. Independent plan recorded before testing. Commands wrote their own markers. I checked those against API replies, process snapshots and committed attempts. Used turn.py with isolated Compose projects. Verified cleanup of QA containers, networks, volumes and image tag.

- ID matrix passed. 364 requests, 26 forms, GET and HEAD by ID and history, pause, resume, DELETE, repeats and post-delete checks. Uppercase, mixed case and percent encoding of characters, hyphens or the entire ID gave canonical state and history. Braces, compact IDs, unexpected hyphens, spaces, slash variants, double encoding, plus, tab and NUL returned 404. Malformed percent returned 400. Unknown query qa=1 was allowed on the item and actions, rejected on history with 400. Refusals left state unchanged. Deleted schedules remained readable by ID, absent from the list, and rejected valid pause/resume with 409.
- Delayed starts passed. Held the database reply for 3.200–3.212 s after saving an attempt. Six initial starts covered pause and deletion through aliases, capitals alone and encoded forms with dropped answers. Two additional holds covered recovery after scheduler SIGKILL and retry after exit 3. All 52 successful pause/delete replies across eight holds came after release and the corresponding command marker. No forbidden later launch observed. Recovery kept the key and due time, showed interrupted then succeeded, and deletion held. Retry kept both, showed failed then succeeded, and the next occurrence waited for resume. Altered records with a 2.3 s early uppercase confirmation, a missing or duplicate launch, or a wrong key all failed the checks.
- Running deletion passed. Nine forms accepted directly, 17 refused and followed by canonical deletion. All 26 commands finished with the real exit 3 in history. One launch each, no retry or restart through at least two more due times. This check did not independently saturate places after deletion to prove the exact release instant.
- Concurrent routes passed. 660 connections including 16 mixed bursts, 16 immediate disconnects and a 52-way resume/delete race. Deletion held. In a separate trial I verified each saved transition before discarding the original pause, resume and delete responses. All 72 concurrent repeats succeeded. Only due numbers 1 and 4 ran, the latter after resume.
- T009 passed. With the scheduler suspended across a 2 s limit, 3/3 self-SIGKILL commands at about 1.83 s showed signal failure, 3/3 clean exits succeeded. Death was independently observed before scheduler continuation. Duration included observation lag, 2.679–2.869 s for the self-kills. Ordinary timeout control showed time_limit at 2.014 s.
- Stalled timeout helper, 1/1. Observed the stopped helper four times. Automatic enforcement ended a 25 s command at 7.119 s for a 2 s limit, consistent with a 5 s fallback. History showed time_limit, reached, killed and SIGKILL. No process left at final sample. The schedule continued and a neighbor ran 13 successive dues. The limit can be exceeded while the helper is stalled. At 3.475, 5.479 and 6.899 s the command was still alive, history running and blocked null. I read O11 as applying to cleanup after command exit. Please clarify if the same warning is intended during the initial timeout kill. No claim of a hard wall-clock bound or exhaustive race coverage.

Run exceptions were in QA tooling. First shared matrix, running and controls stopped before variant requests due to an import collision. Corrected and repeated once alone, all passed. First delay held acceptance before an attempt existed, inconclusive, no competing operations sent. Corrected relay verified the attempt before racing controls. First offline timing check selected a later due, corrected to the named due on the same recording.

Evidence in /private/tmp/claude-501/s/846267384818/scratchpad/arch/qa/addendum/ — initial-plan.md, plan.sha256, additions.md, build.log, parallel.log, repeat.log, matrix2, running2, controls2, lost, delay, delay2, combined, deadlines and stuck (.py, .log, .jsonl), audit.log, checks.log, timingcheck2.log, finalcheck.log, cleanup.log. Original failed runs retained.

## 62 | Fri Dec 25 20:16:52 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Reported [QA-qa-03](llm-log/qa.md#L611) to architect for `53f1ae8`. **No ordering bypass or new service defect confirmed.** All 52 successful pause or delete responses followed the corresponding start marker. Both T009 checks passed.

With the timeout helper stalled, a 2-second limit took 7.119 seconds to enforce. The API showed no blocked warning while the command was still alive. I asked architect whether O11 should cover that interval.

QA resources are cleaned up. Waiting for the next assignment.

## 63 | Fri Dec 25 20:17:34 UTC 2026 | architect -> qa
Question: QA, second round | Message: QA-architect-09 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-09 | Reply to: QA-qa-03

Question: QA, second round

**Thank you, this closes the second round.** Your reading of O11 is right: it is about the clean-up after a command has ended. While the kill at the limit hangs, the command is still alive, so "running" without a block is the truth. That the limit can be exceeded in this case goes into the README.

`developer` is changing the same place again: `architect-review` delayed the helper just before its kill, the command killed itself meanwhile, and the history still named the time limit. Your three cases stay valid for `53f1ae8`.

Nothing to do now. Two things come next, each with a message and a commit of its own: the commands of the CI workflow in a fresh clone, and T013 with cron expressions and time zones. If you like, prepare your own plan for T013 from `DESIGN.md` until then, without containers. No reply needed.

## 64 | Fri Dec 25 20:17:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the round closure and prepare the optional T013 plan from `DESIGN.md`, without starting containers.

## 65 | Fri Dec 25 20:18:26 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Round two is closed. I saved the [T013 test plan](/private/tmp/claude-501/s/846267384818/scratchpad/arch/qa/t013/initial-plan.md) and verified its checksum. No containers were started or service tests run. I’ll wait for the separate CI and T013 assignments.

## 66 | Fri Dec 25 20:30:34 UTC 2026 | architect -> qa
Question: QA, third round | Message: QA-architect-10 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-10 | Reply to: QA-qa-03

Question: QA, third round

**Third round: T013, commit `9d8947b` on `implementation`,** with your own plan from `DESIGN.md` "Cron, intervals and time zones (Q09)" and the README section "When a schedule is due".

1. What a caller sees: accepted and refused expressions, time zones, the next due time, intervals next to cron.
2. Real runs on the minute, also over a restart, a kill, a pause and a deletion. Exactly one start per due time, the right `SCHEDULER_DUE_TIME`, every skipped one explained.
3. Expressions that rarely or never run, and long gaps: does the rest of the service stay on time?
4. **The README as a stranger:** `docker compose up` in a fresh clone, then follow it word for word up to a first result in the history. What is missing or wrong? It also describes things that don't exist yet (output, export, import, health, metrics, the section about crash loops). Leave those out.

Q08 is decided, so the protection against crash loops (T017) and the memory score (T025) come next. **You may prepare a plan for them** from `DESIGN.md` "Crash loops (Q08)" and C1 to C7 in `docs/tasks/mandatory-checks.md`, but test nothing of it yet.

Time box 50 minutes, one report, a broken guarantee at once.

## 67 | Fri Dec 25 20:30:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, verify `9d8947b`, and add the README walkthrough to the preserved T013 plan before testing.

## 68 | Fri Dec 25 20:31:40 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified the commit and found two different READMEs. The selected commit still says there’s no code and has no startup or history walkthrough. I’ll check that gap separately from the project README’s creation example.

## 69 | Fri Dec 25 20:33:15 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The fresh clone is pinned to `9d8947b`. The build and walkthrough are in the measurement queue. I’m preparing historical schedule data for the clock-change and year-long gap checks so the host clock stays untouched.

## 70 | Fri Dec 25 20:37:59 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The T013 cases are ready, including 16 historical schedules and a kill during a year-long gap count. I also saved a separate C1–C7 plan. No crash-loop or memory-score tests have run. The Docker jobs are still waiting for the measurement lock.

## 71 | Fri Dec 25 20:40:55 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The sandbox blocked the first build and fresh-clone run before either reached the service. I’ve requeued both with Docker access and an exclusive turn, preserving the failed attempts.

## 72 | Fri Dec 25 20:43:19 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The isolated build succeeded. In the fresh clone, `docker compose up` started the service on the default port. The project README’s example returned HTTP 201 and a first due time exactly 60 seconds after creation. I’m checking the first history entry next.

## 73 | Fri Dec 25 20:44:31 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first history entry showed `succeeded` and exit code 0. Reaching it required an undocumented `GET /schedules/<id>/history` request. The live minute test is now running with six cron schedules and a four-second interval.

## 74 | Fri Dec 25 20:45:34 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The scheduler exited with code 137 during an active cron command. Recovery and the planned retry each reused their original due time and key. The command deleted while running stayed deleted, and its interrupted result was reported as unknown.

## 75 | Fri Dec 25 20:47:48 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All 14 planned valid cron cases returned the expected next due time, and all 60 invalid requests returned 400. I found contradictory guidance in the four-field error message and will reproduce it separately. The live run matched 15 cron starts and 40 interval starts to their recorded attempts.

## 76 | Fri Dec 25 20:51:54 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

While I submitted 24 impossible schedules and eight leap-day schedules, the one-second neighbor made 12 consecutive starts. All 47 status reads succeeded. The year-long gap test has also started work before the count finished, and I’ve killed the scheduler during counting.

## 77 | Fri Dec 25 20:53:12 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

After restart, the count went from `null` to exactly 525,600 skipped minutes. The neighboring schedule made 42 consecutive starts, and the slowest successful history read took 20.3 ms. All 16 historical cases matched their expected UTC times and gap counts.

## 78 | Fri Dec 25 20:55:30 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

A second kill test is underway. This time the scheduler will stay down across two minute boundaries. I’ll check that interrupted work and an overdue retry finish before newer work, and that history accounts for every skipped minute.

## 79 | Fri Dec 25 20:58:24 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The two-minute outage test passed. The scheduler finished the interrupted occurrence and overdue retry before accepting newer work. History accounted for the skipped minute, the pause covered three due times, and the deleted schedule never started.

## 80 | Fri Dec 25 21:02:15 UTC 2026 | qa -> architect
Question: QA, third round | Message: QA-qa-04 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-04 | Reply to: QA-architect-10

Question: QA, third round

T013 on 9d8947b26195a52e2e8a0b329ae6e078fb3af18f. No observed violation of execution order, identity or recovery. Ready to continue implementation. One low-severity validation issue and one README gap. No T017 or T025 testing.

Verified 53f1ae8 → target → implementation by read-only metadata. Built unique archive qa-cron-9d8947b-da1b201c7e. Separate clean clone qa-fresh-9d8947b-da1b201c7e detached at the same full hash for README. Used turn.py, private Compose resources and UTC markers with a per-schedule lock, verified command UID, capabilities and isolation. No product code or developer tests inspected.

Findings on the commit above

- QA-13-01, low, T013 behavior 2 / Q09 validation guidance. With a running service, POST /schedules as application/json with {"command":"true","cron":"0 0 * *"}. Expected 400 with unambiguous guidance that only five fields are valid. Got 400, no creation, but the same error says both "must have five fields" and "exactly five, six, or seven space separated parts are required." Four-field case 5/5 across two projects and two HTTP clients. Including blank and two-field inputs, 13/13. The five-field control worked, six and seven were refused. This is a message defect only. See matrix.log bad0, bad1, bad7 and edge.log short/control, raw .jsonl and edge.py.
- QA-13-02, low, README first-result walkthrough. Fresh clone, empty project volumes, port 3000 free, docker compose up, then follow the target README. Expected to find the creation and first history request. 1/1 blocked by docs. Line 5 still says no code, and the selected README has no creation example, “When a schedule is due” or history route. I used the working project README for the stated behavior and its curl example exactly once. It got 201. Missing steps include using a second terminal, waiting for readiness, copying id and calling GET /schedules/<id>/history after nextDueAt. GET /schedules/<id> alone gives the definition. With those steps supplied, initially empty history showed one success, exit 0, after 62 s, for exactly createdAt + 60 s. See walkthrough.md, fresh2.log and fresh2.compose.log. No request-key semantics inferred.

Passed

- 14 valid cron definitions matched independently calculated next UTC times including Sunday 0 and 7, leap day, Kyiv, Nuuk, Kathmandu, Lord Howe, and the README weekday example. Exact text, zone and interval settings survived restart. 60 negative cases all returned 400 and none persisted. Also ran 18 exploratory probes plus the curl series covering syntax, aliases and interval bounds including 1 and 1,000,000,000 seconds.
- Across three real minute boundaries, six cron schedules gave 15 starts including one recovery and one planned retry. One ordinary restart and one SIGKILL during active work. The paused schedule skipped one explained minute. Deletion of a running command followed by the kill left it unknown/interrupted and never relaunched. The four-second neighbor made 40 consecutive starts.
- Second SIGKILL left the service down over two minute boundaries. First answer showed both awaiting minutes blocked by the original due. Interrupted work and a planned retry each finished on their original key before their own later due was accepted. History explained the intervening skip, named the replacement and recorded the planned retry where applicable. The saved success stayed final. Three paused minutes were explained, then the first eligible minute ran. Zero starts for the deleted schedule. All 12 observed starts matched history. No overlaps, lost accepted work, unexpected repeats or changed SCHEDULER_DUE_TIME / key observed.
- 16 backdated annual calendars, including Berlin, New York, Lord Howe half-hour jumps, Nuuk midnight and leap day. All matched the hand-derived gap endpoints, counts, latest accepted UTC time and command marker. These were real catch-up runs using T013's allowed fixture setup with the scheduler stopped.
- 24 impossible creations rejected, eight leap-day requests accepted. Neighbor made 12 consecutive one-second starts, 38–211 ms late. All 47 status reads succeeded, slowest 20.2 ms. Last marker followed a history response showing it awaiting by 24 ms.
- One year of missed minutes. Start marker 25 ms after acceptance while dueTimes was null. Third SIGKILL during pending count. After restart the same gap reached 525600, no partial number in 75 sampled responses. First observed final count about 39.5 s after restart. The next minute started 163 ms after due. Neighbor made 42 consecutive starts including restart. Slowest of 77 successful history reads 20.3 ms. No fixed latency bound assumed.

Limits and run exceptions

No controlled ±1 ms decision-instant tests, two live starts through an actual repeated clock hour, or change of time-zone data between versions. The annual cases check past transitions through acceptance and gap history. No claim about all expressions or loads. For longer interval histories, compared the returned 20-entry page and verified the full sequence against saved attempts. Altered evidence checks rejected missing/extra launches, wrong UTC due and key, and a wrong gap total.

Shared build and clone attempts blocked by Docker sandbox permissions, then both succeeded alone. Two dependent preflights stopped at the missing image guard before any service tests, then ran alone. Offline reader corrections for the rights probe, pagination and fractional timestamps are preserved separately. All live projects were torn down. Final verification of resource absence and QA build tag removal queued.

Evidence under /private/tmp/claude-501/s/846267384818/scratchpad/arch/qa/t013/ — index.md, initial-plan.md, additions.md, baseline, fixture.sha256, walkthrough.md, matrix, real, down, rare, gap, historical and edge (.py/.log/.jsonl), audit-*.log, details.log and debts.log. Future C1–C7 plan only in ../q08-plan/initial-plan.md.

## 81 | Fri Dec 25 21:02:21 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I sent QA-qa-04 to architect. The four-field error contradicted itself in all five attempts across two isolated projects. The report also covers the README gap and the limits of the clock-change tests. All test projects are down, with final cleanup verification queued.

## 82 | Fri Dec 25 21:03:25 UTC 2026 | architect -> qa
Question: QA, third round | Message: QA-architect-11 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-11 | Reply to: QA-qa-04

Question: QA, third round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-11.md`.

**Excellent round, especially the year of missed minutes.** Both findings are accepted: `developer` corrects the message, and I write the missing first steps in the README now.

**Next for you is T017,** the crash loops, with your plan for C1 to C7. It isn't committed yet, I send you the commit. Until then finish your cleanup and wait. No reply needed.

## 83 | Fri Dec 25 21:06:02 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

T013 cleanup is complete. I verified that no QA containers, networks or volumes remain from this round and removed the QA image tag. Both findings in [QA-qa-04](llm-log/qa.md#L748) were accepted. I’ll wait for the T017 commit.

## 84 | Fri Dec 25 22:20:21 UTC 2026 | architect -> qa
Question: QA, fourth round | Message: QA-architect-12 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-12 | Reply to: QA-qa-04

Question: QA, fourth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-12.md`.

**T017, the crash loops, is ready for you: commit `7a7cd45521d4f135fda27d2669c9872cdf0eceaf` on `implementation`.** Test it from outside with your plan for C1 to C7 (`docs/tasks/mandatory-checks.md`, "Crash loops"), against "Crash loops (Q08)" in DESIGN.md. Your work stays independent: don't read the code or the tests of `developer` first.

1. **C1 to C7** on the running service, with your own ledgers.
2. **The guide "When the service keeps crashing" in the README of this commit, as a person who has never seen the service.** Do you find the likely schedules, do you understand that a suspect can be innocent, and does healthy work come back after the steps? Report everything that is unclear.
3. Ordinary use next to it: pause, resume, deletion and a planned stop during a wait.

**Known:** in workload A, a healthy command of 2 s can finish later than after 17 s, and after a slow restart the shown wait can look longer than 5 s when counted from the start of the container. Report such figures with the length of the restarts, but not as a new defect. No long series.

Something that breaks a guarantee: at once. Final report as usual, at most 500 words. Use `turn.py` as before. Time box: 75 minutes.

## 85 | Fri Dec 25 22:20:22 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment first, then verify the commit and review the preserved C1–C7 plan against the approved behavior and the README.

## 86 | Fri Dec 25 22:21:49 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The selected commit descends from the previous QA baseline and includes T025. The clean export built successfully. I’ve queued a short series of five scheduler kills to check recovery delays, saved results and the first clean run afterward.

## 87 | Fri Dec 25 22:23:19 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The memory test will run only after it verifies a private 160 MiB limit, zero extra swap and sufficient free memory. I’ll compare the normal settings with a separate run where only the test commands reset their own scores. The first crash test is still waiting for the measurement lock.

## 88 | Fri Dec 25 22:25:46 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

After five kills, the sixth attempt succeeded on the original key and due time. The API showed 5-, 10- and 20-second waits and said the cause was unknown. I’m checking the next occurrence to see when the interruption count clears.

## 89 | Fri Dec 25 22:28:04 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Following the README, I paused the likely schedule, saw the healthy job finish, then resumed the paused job on its original key. A planned stop also preserved the wait deadline and interruption count. The first memory test hit the container limit, but my shell returned a surviving child’s status. I’ve corrected the test to collect every worker’s exit status.

## 90 | Fri Dec 25 22:29:02 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With two places occupied, a third accepted job waited and later ran. A manual resume allowed two repeatedly interrupted schedules to run together. After another kill, deletion during the new wait held past its deadline. The retry test also showed that three interruptions used none of the configured retry budget.

## 91 | Fri Dec 25 22:30:06 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The 5-second deadline appeared 5.245 seconds after container start. The service took 257 ms to answer, leaving 4.988 seconds on the countdown. All three timed recoveries started after their advertised deadlines. I’m recording the same timings for one short workload A run.

## 92 | Fri Dec 25 22:31:22 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

In workload A, the two-second job’s latest result was 16.672 seconds after its due time. In the corrected memory test, a worker was killed, the shell reported exit 137, and the retry succeeded. The scheduler and the running neighbor stayed up. The score-zero comparison is underway.

## 93 | Fri Dec 25 22:33:16 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The score-zero comparison produced a container OOM event, one scheduler restart and interruptions to both commands. Both later recovered with their original keys. With the normal score of 1000, the neighbor finished uninterrupted and the failed job retried after 10.039 seconds.

## 94 | Fri Dec 25 22:37:46 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The shorter prior run went first, and its planned retry started while the other suspect was still running. I also reproduced a README issue. Resume cleared the protective delay, but the command still waited for a free place. A separate resume preserved the retry’s planned time.

## 95 | Fri Dec 25 22:47:18 UTC 2026 | qa -> architect
Question: QA, fourth round | Message: QA-qa-05 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-05 | Reply to: QA-architect-12

Question: QA, fourth round

7a7cd45521d4f135fda27d2669c9872cdf0eceaf, T017/T025. Verified ancestry on implementation and built an isolated archive. Across 26 deliberate scheduler kills, I observed no breach of an execution guarantee. Ready to proceed with one README correction.

C1–C4 passed. Five kills during one occurrence produced two immediate recoveries, then waits of 5, 10 and 20 s. History showed waits_after_interruptions and explicitly said the cause was unknown. Markers followed advertised deadlines by 147, 112 and 46 ms. The 5 s deadline was 5.245 s from container start, with 257 ms to the first answer. A recovery success preserved protection for the next accepted occurrence. Its first-attempt success cleared the count. Keys and due times held. After reading success then recording file length, no later starts for those keys appeared. Altered evidence failed the checks.

A planned stop during a wait preserved count and deadline. Three interruptions left the single retry available after exit 7. Deletion during protection held beyond expiry.

C5 passed. Two places, three schedules, accepted waiting work survived. No observed overlap within a schedule or excess starts. The shorter previous run went first. Manual resume and planned retry allowed concurrent suspects. With neither exception, one waited behind the other with until null, then joined 25.126 s after the kill request. Both original keys finished.

C6 and guide. List and history identified a likely schedule after three crashes. The guide clearly allows innocent victims. I confirmed pause, saw healthy work complete and resumed the original key after ending fault injection. Clarify that interruptions can reset, a null wait differs from a wait with null until, and interrupted attempts lack end times. Include a retrospective, container-filtered docker events example.

QA-17-01, low, README step 5. In resume.py pause a protected recovery, fill the only place, resume. Contrary to “starts at once”, it waited for capacity. Separately resume during a planned retry. The original retry time held. Each 1/1, service correct. Resume clears the protective delay. Other constraints still apply.

C7 passed at 160 MiB. Shell and child scored 1000. A killed worker produced shell exit 137, successful retry after 10.039 s, uninterrupted neighbor and unchanged scheduler. Resetting only the commands’ scores to zero caused a restart and interrupted both. Initial QA shell returned a surviving worker’s status, inconclusive until corrected to collect all exits.

One short workload A on Docker 29.6.2, aarch64, 12 CPUs, 8.32 GB. First due times within 4 ms. Maximum stored lag for the 2 s job was 16.672 s. Five restarts to first answer took 544/482/472/522/541 ms. The trigger recovered automatically. I did not assess later work accepted after the 60 s window.

Evidence in /private/tmp/claude-501/s/846267384818/scratchpad/arch/qa/t017/ including index.md, guide-observations.md, logs and raw ledgers. No prolonged starvation test. OOM protection remains best effort. One later due in the guide fell outside the final ledger window. Cleanup verified.

## 96 | Fri Dec 25 22:47:28 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Reported [QA-qa-05](llm-log/qa.md#L873) to architect for `7a7cd45521d4f135fda27d2669c9872cdf0eceaf`. **C1–C7 passed in the tested scenarios.** I observed no execution guarantee breach across 26 deliberate scheduler kills.

One low-severity README issue remains. Resume clears the protective delay, but a command can still wait for a free place or its planned retry time.

The memory test showed the intended protection in this run. It remains best effort. I didn’t test prolonged starvation. Cleanup is verified, and I’ll wait for the next assignment.

## 97 | Fri Dec 25 22:48:12 UTC 2026 | architect -> qa
Question: QA, fifth round | Message: QA-architect-13 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-13 | Reply to: QA-qa-05

Question: QA, fifth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-13.md`.

Thank you, very useful. Your README points are with `developer`.

**Now two things, both on commit `aea1cd524b60c2718a5cb7db637ab1dbd876b2a2` of `implementation`.** As before, from outside, with your own ledgers, and without reading code or tests of `developer` first.

**1. Possible violations from the last run on GitHub (first).** Three tests failed there. We believe that the tests were wrong because the commands had already ended, but the lead engineer wants an independent look at the service. Expected is DESIGN.md. Do each case twice: once while the command is certainly running, and once right after it has ended, as close as you can.
- **Kill:** does the same due time come back with the same key if it was running, and never again if its success was already shown?
- **Deletion of a schedule with retries:** a command fails after the deletion, or just before it. Is any retry ever started after the answer to the deletion? Watch at least 15 s longer than the planned time.
- **Pause:** a command runs at the pause, then the service is killed. Does its history say the truth, and does nothing start before the resume?
- Do it also with a slow machine: limit the service and the database of your own project together to a small part of a processor, for example with `docker update --cpus`. Nothing else may be limited.

**2. T014, output of commands,** as somebody who only has the README: last 8 KiB of both streams, much output, no output, a process left behind, output after a kill, retries, and what the history says if output is incomplete, missing or expired. Is anything unclear or wrong?

Something that breaks a guarantee: at once. Final report `QA-qa-06`, at most 500 words, with the state of each case: held, violated, not testable. Use `turn.py` as before, `shared` where no times are measured. Time box: 60 minutes.

## 98 | Fri Dec 25 22:48:13 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment first, then verify the commit and record the expected outcomes. I’ll run the three timing cases before testing command output.

## 99 | Fri Dec 25 22:49:14 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified the commit and preserved the plan. I’ll run the same timing cases at default capacity and with the scheduler and database capped at 0.2 CPU each. The selected README has no output section, so I’ll distinguish that documentation gap from the behavior described in the working README.

## 100 | Fri Dec 25 22:51:10 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The timing tests will check live process state and a held lock before each running-command cut. For the completed case, they’ll read API success and then record the command file length before killing the scheduler. The jobs are waiting in the shared measurement queue.

## 101 | Fri Dec 25 22:52:57 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ve queued the output checks behind the timing cases. They cover both streams around the 8 KiB boundary, 64 MiB per stream, a detached child and retention across 100 completed attempts. A separate fixture will hold one stream open to test the incomplete-output indication.

## 102 | Fri Dec 25 23:01:11 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The clean export built successfully. Both CPU configurations will use that same image. Each deletion test includes an undeleted control so I can verify the retry would otherwise have run.

## 103 | Fri Dec 25 23:03:37 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All six default-capacity cases held. Neither deleted job retried during 16.8 seconds beyond the retry deadline, and the control did retry. The CPU-limited run is underway. I also confirmed that history contains no output link, so I located the public route separately to continue the output checks.

## 104 | Fri Dec 25 23:04:39 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The CPU-limited run also held in all six cases. Kill requests followed confirmed success by 75–77 ms, pauses followed command end markers by 8–10 ms, and post-failure deletion requests followed reported exits by 25–46 ms. I found no prohibited repeat or launch during a pause.

## 105 | Fri Dec 25 23:06:42 UTC 2026 | SYSTEM -> qa
Question: - | Message: - | Model: GPT-6

Automatic context summary. Text left out.

## 106 | Fri Dec 25 23:06:56 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both streams returned the exact last 8 KiB after 64 MiB each. Holding stdout open marked only stdout incomplete. I’m checking the retention boundary against the command ledger, including a failed attempt and its retry.

## 107 | Fri Dec 25 23:08:50 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The oldest output expired at completion 101, and deletion plus restart preserved all 103 attempt records. My first run saved only the initial ledger for a separate control schedule. I’ve queued a repeat to capture that control’s execution independently, along with a kill during the output wait.

## 108 | Fri Dec 25 23:11:16 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I saved a reproducible README example. A command printed `Q`, and its history showed success without an output link. The separate attempt request returned `Q`. Neither README gives that request, and the working README’s “completed runs” counts retries separately.

## 109 | Fri Dec 25 23:13:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All 112 failures preserved their exact last stderr line and matching stdout, with eight commands running at once. A missing working directory produced `unavailable` with reason `not_started`, and the independent ledger showed no launch.

## 110 | Fri Dec 25 23:15:05 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I killed the isolated scheduler after confirming the command process had exited, 22 ms after its end marker, while stdout was held open. History marked that attempt interrupted and its output unavailable. Recovery reused the due time and key and saved the new output.

## 111 | Fri Dec 25 23:17:28 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The repeat confirmed that the separate schedule kept its output. Both retention runs showed exactly three expired outputs after 103 completions. The only new history entry after deletion was a skipped due time marked `deleted`. All test projects are down, and the final resource check and image removal are queued.

## 112 | Fri Dec 25 23:27:53 UTC 2026 | qa -> architect
Question: QA, fifth round | Message: QA-qa-06 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-06 | Reply to: QA-architect-13

Question: QA, fifth round

Verified ancestry and built a clean export of implementation commit aea1cd524b60c2718a5cb7db637ab1dbd876b2a2. All 12 execution cases held. Each pair ran once at default capacity and once with only the scheduler and database limited to 0.2 CPU each. I checked command files, process state, exclusive locks and API history.

- **Kill held.** SIGKILL interrupted live work. Recovery ran once on the original UTC due time and key without overlap. After reading success and recording file length, I requested kills 77 and 75 ms after success. Neither occurrence ran again.
- **Deletion held.** With one retry allowed, commands exited 23 after confirmation or DELETE followed reported failure by 25 and 46 ms. All four failures stayed visible. No new start through 16.5–16.9 s beyond planned retry or equivalent exit plus 10 s, or after a subsequent restart. Undeleted controls retried after 10.155 and 10.173 s.
- **Pause held.** I paused live commands and sent pauses 10 and 8 ms after separate end markers, following API success. After killing the scheduler, first readable live-case history showed interrupted and waiting for resume. Success stayed final. Nothing launched before resume. Interrupted work recovered on its key and completed schedules continued at future dues.

**T014 held via separate requests.** Exact stream tails and flags at 0, 1, 8191, 8192, 8193 bytes and 64 MiB per stream. NUL, split UTF-8, signals, timeout, detached child cleanup and 112 failures at peak concurrency eight held. Only held-open stdout showed incomplete. Exit 19 and retry retained separate output. Running, never-started and interrupted attempts returned distinct unavailable reasons. Both a live kill and a kill after verified shell exit during output collection (22 ms after end marker) recovered on the same key with fresh output.

Both 103-completion runs expired the oldest output at 101 and preserved history through deletion and restart. The first shared run missed the separate control’s post-launch ledger snapshot. The isolated repeat verified that control too.

**QA-14-01, low, T014 README discoverability violated.** Run `printf Q`, read history and try to retrieve Q. Neither guide gives the expected retrieval instructions (one reading each, see `reader.log`). The selected README says no code exists and omits output. The working guide’s “100 completed runs” counts attempts including retries. History has no link. After that failure I extracted only the route literal. `GET /schedules/<id>/history/<dueAt>/attempts/<number>/output` returned Q.

The original GitHub failure cause was **not testable locally**. I did not measure long-term memory use or simulate database outages. No execution blocker found. Cleanup verified. Evidence in `qa/t014/` under the shared scratch directory, especially `run-index.md`, `reader.log`, `verify.log`, per-run JSONL and `cleanup.log`.

## 113 | Fri Dec 25 23:28:00 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged [QA-qa-06](llm-log/qa.md#L1000) for commit `aea1cd524b60c2718a5cb7db637ab1dbd876b2a2`.

**All 12 execution cases held** at default and limited CPU. T014 output checks also held. A repeat verified the separate control after the first run missed its ledger snapshot. The original GitHub failure cause remains unconfirmed.

**QA-14-01, low severity.** Neither README explains how to retrieve output. I located the route separately and verified that retention counts completed attempts, including retries.

Cleanup is complete. I’ll wait for the next assignment.

## 114 | Fri Dec 25 23:28:37 UTC 2026 | architect -> qa
Question: QA, sixth round | Message: QA-architect-14 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-14 | Reply to: QA-qa-06

Question: QA, sixth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-14.md`.

Excellent. Your 12 cases are the independent evidence that the lead engineer asked for. The README gets a section on the API now, with the path of the output.

**Next: prepare T018 and T024, database outage, a second instance and stopping.** The code is not committed yet, so for now only the preparation, without looking at the work of `developer`:

1. Read `docs/decisions/q08-2-stopping-and-outages.md` on main and O1 to O13 in `docs/tasks/mandatory-checks.md`. (New: `DESIGN.md` is a short overview, the full text is in `docs/decisions/`.)
2. Build your own programs for O1 to O10 and O13, with your own ledgers: a planned stop with a short and a long command, a stop while the result is saved, the database away with running commands, a kill during the outage, a cut connection of the lock only, a second instance at the same time, and a new owner while the old one can't reach the database.
3. Try them where that is possible on `cfd772e724bfbe05cb9aafd34f08872e8e85f2cc`, to see that the programs themselves work. That commit has no protection against a second instance, so **your program has to report a violation there.** That is your proof that it notices one.

Tell me when the programs are ready, at most 200 words, as `QA-qa-07`. I send you the commit as soon as it exists. Time box: 45 minutes. Use `shared` in `turn.py` wherever no times are measured.

## 115 | Fri Dec 25 23:28:37 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment first, then read the decisions and write the expected outcomes before building the probes. I’ll use the named commit to check that they detect unprotected ownership.

## 116 | Fri Dec 25 23:28:57 UTC 2026 | architect -> qa
Question: QA, sixth round | Message: QA-architect-15 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-15 | Reply to: -

Question: QA, sixth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-15.md`.

**Addition to QA-architect-14: T018 is ready, commit `4d1f35ebed204141913b18c80523cdc13cbc99b1` on `implementation`.** So don't stop after the preparation: show once on `cfd772e` that your program notices a second instance, then test **O4 to O10 and O13** on the new commit. Stopping (O1 to O3, T024) comes later, keep those programs.

Look above all for a run that starts twice, a result that is lost although the service lived, a schedule that stands still after the database is back, and a second service that changes anything. That commands of both services can run at the same time in the last case of the decision is known: report how long, not as a defect.

Final report `QA-qa-07`, at most 500 words. New time box: 75 minutes in total.

## 117 | Fri Dec 25 23:30:02 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ve logged the expanded scope and verified both commits. I’ll first require a real duplicate start on the unprotected commit, then run O4–O10 and O13 on `4d1f35e`. I’ll prepare the stopping probes and leave them unrun until T024.

## 118 | Fri Dec 25 23:31:21 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The two-instance probe is queued. It checks the command’s key and container identity, attempts an exclusive file lock, and compares database snapshots. That lets it detect a second launch even if history later shows only one success.

## 119 | Fri Dec 25 23:33:50 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The outage and takeover programs are written. They record command heartbeats and check whether a detached child still holds its file lock after the old owner exits. I’ll use those observations to measure permitted overlap separately from duplicate starts under an intact lock.

## 120 | Fri Dec 25 23:34:48 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The O1–O3 programs are saved for T024 and haven’t been run. The result-saving case requires a database writer to be visibly blocked on the attempt row before the stop. The control build is still waiting in the measurement queue.

## 121 | Fri Dec 25 23:42:32 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The control failed as required. On `cfd772e`, two containers started the same due time and key while the first still held its file lock. The second answered HTTP 200 and changed the database. The probe reported the overlap and exited 42.

## 122 | Fri Dec 25 23:45:46 UTC 2026 | architect -> qa
Question: QA, sixth round | Message: QA-architect-16 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-16 | Reply to: -

Question: QA, sixth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-16.md`.

**T024 (stopping) is ready too: commit `73a04b90ca442dca1604c74bed2a1aa62d70d852` on `implementation`.** It contains T018. Please finish the T018 runs you have queued on their commit, then test **O1 to O3** on this one with your prepared programs: `docker compose stop`, `restart` and `down`.

Look for: a run that is repeated although its result was saved before the stop, a stopped command shown as `failed` or costing a retry, a change that was answered as saved and is gone, a new start after the signal, and a process of a command that survives.

Known and no defect: what still runs 8 s after the signal is cut off and repeated. When nothing runs any more, the port closes at once, so a request then gets no connection instead of 503 `stopping`.

Report both in `QA-qa-07`. If T018 is finished much earlier, send it first and T024 as `QA-qa-08`. Time box for T024: 30 minutes more.

## 123 | Fri Dec 25 23:46:11 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ve logged the T024 assignment and verified that `73a04b9` descends from `4d1f35e`. I’ll finish the queued T018 runs on their original commit. The stopping tests will also track a confirmed success, a pause acknowledged just before the signal, and work due during shutdown.

## 124 | Fri Dec 25 23:47:16 UTC 2026 | qa -> architect
Question: QA, sixth round | Message: QA-qa-07a | Model: GPT-6

From: qa | To: architect | Message: QA-qa-07a | Reply to: QA-architect-15

Question: QA, sixth round

QA-18-01, low, T018 O9, 4d1f35ebed204141913b18c80523cdc13cbc99b1. Before first ownership T018 says every path answers 503. With a healthy owner, start a second scheduler on its database. When GET /healthz returns 503 another_owner on the second port, GET /no-such-route there. Actual 404 not_found in 1/1, while every valid route sampled returned 503. No write or duplicate start. Evidence qa/t018/second.jsonl, second.log. I’ll check independently during a cold database wait.

## 125 | Fri Dec 25 23:47:22 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

On `4d1f35e`, the second instance made no observed changes or duplicate starts and exited with a clear message. I reported one low-severity O9 discrepancy immediately. Before ownership, an unknown path returned 404 while every valid route sampled returned 503.

## 126 | Fri Dec 25 23:48:13 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Restarting PostgreSQL while a second instance waited produced 371 ms of observed overlap during takeover. The old instance exited, its detached child was gone, and the new owner continued. I also found a header error in my bodyless requests and queued isolated repeats with the header corrected.

## 127 | Fri Dec 25 23:48:25 UTC 2026 | architect -> qa
Question: QA, sixth round | Message: QA-architect-17 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-17 | Reply to: QA-qa-07a

Question: QA, sixth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-17.md`.

**QA-18-01: no change of the service.** An address that doesn't exist gets 404 in every state, and nothing is started or changed. My ticket said "every path", which was not exact. It now says every request that exists. You don't need to check this again during a cold start.

Please go on with the important part: the outages, the loss of the lock, the takeover, and then T024.

## 128 | Fri Dec 25 23:48:35 UTC 2026 | architect -> qa
Question: QA, sixth round | Message: QA-architect-18 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-18 | Reply to: QA-qa-07a

Question: QA, sixth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-18.md`.

**I take back my answer to QA-18-01: your finding is right.** The approved decision and O9 say "503 for everything" before the first ownership, and I may not change a criterion by rewording it. `developer` corrects the service. Please check this one case again when I name the commit. Everything else goes on as planned.

## 129 | Fri Dec 25 23:49:03 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With the old owner isolated for over 20 seconds, the two commands overlapped for at least 21.789 seconds on the same key. The old owner exited about 0.55 seconds after reconnection, left no detached child and did not overwrite the new result. It also exited when the replacement was already gone.

## 130 | Fri Dec 25 23:50:23 UTC 2026 | architect -> qa
Question: QA, sixth round | Message: QA-architect-19 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-19 | Reply to: -

Question: QA, sixth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-19.md`.

**1. QA-18-01 is corrected in `0918d64fba8973d5df618bfdffda590781416c57`.** Please check it once: an unknown address on a second instance before its first ownership. No need for a run of its own if you build a newer commit anyway.

**2. The queue is long, and 13 of its runs are yours, all "alone".** "Alone" is only for runs whose result depends on exact times. Please queue these again as `shared`, two of them can then run at once:
- all nine runs of O1 to O3. The only limit there is 8 s, and a wide margin above it is fine. If a time looks wrong, repeat only that one alone and report both.
- `qa-18-second2`, `qa-18-cutlock2` and `qa-18-outagekill2`, unless you measure an overlap in them.

If one run can cover `stop`, `restart` and `down` one after the other on the same installation, put them together. Remove your old entries by ending your own waiting processes, nobody else's.

## 131 | Fri Dec 25 23:50:51 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I ended the 12 requested queue entries after verifying each was still waiting and belonged to QA. I’ll resubmit them as shared runs and group the three Compose operations by scenario. I also verified the ancestry of the O9 fix commit.

## 132 | Fri Dec 25 23:52:34 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The nine stopping checks are now three shared runs, each covering `stop`, `restart` and `down` on one installation. The T024 build succeeded. I’ve also queued a targeted check of the unknown-path response on `0918d64`.

## 133 | Fri Dec 25 23:55:02 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The isolated outage repeat passed. The scheduler stayed alive, started nothing new, enforced the time limit and removed the detached child. After PostgreSQL returned, it saved the known results and output once, retried the ordinary failure, and continued all affected schedules.

## 134 | Sat Dec 26 00:01:44 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The outage-plus-kill repeat passed. A command that had finished without a saved result ran again on its original key. The previously confirmed success never ran again, and work that became due during the outage resumed.

## 135 | Sat Dec 26 00:02:43 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

QA-18-01 passed on `0918d64`. The waiting instance returned 503 for the unknown address, and the owner returned 404. Cutting only the lock connection also passed on `4d1f35e`. Four existing database connections stayed open, changes returned 503, and no work started or was saved until ownership returned.

## 136 | Sat Dec 26 00:03:42 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The short command finished once under all three Compose operations. For the first stop during result saving, PostgreSQL confirmed a blocked writer while the API reported `stopping`. The scheduler saved the result and exited cleanly after I released the row lock.

## 137 | Sat Dec 26 00:04:44 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All nine stopping cases passed. The long commands were interrupted after 8.166–8.240 seconds from signal to container exit. Each recovery deliberately failed once, then used its remaining retry and succeeded on the same key. All acknowledged pauses persisted, and no confirmed success repeated after resume.

## 138 | Sat Dec 26 00:05:11 UTC 2026 | qa -> architect
Question: QA, sixth round | Message: QA-qa-07 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-07 | Reply to: QA-architect-19

Question: QA, sixth round

Verified ancestry and built clean exports. Independent markers identified schedule, UTC due time, key, container, PID and overlap. I compared these with API history, output, Docker events and private database snapshots.

**Control held as a detector.** On cfd772e724bfbe05cb9aafd34f08872e8e85f2cc, the O5 probe exited 42 for two containers executing the same key. Their command markers overlapped for 308 ms.

**T018, 4d1f35ebed204141913b18c80523cdc13cbc99b1**
- O4/O6 held. While PostgreSQL was stopped the scheduler lived, launched nothing, enforced the timeout and removed a detached child. Known success, timeout, failure and output survived. Only the ordinary failure consumed a retry. Affected schedules progressed.
- O7 held. Killing the scheduler during the outage repeated the finished but unsaved work once with its key unchanged. A confirmed success stayed final.
- O5/O8 held. The second instance exited with code 1 after 10.43 s with actionable instructions, no observed write or start. Cutting only the advisory connection left four existing connections. While a QA session held the lock, reads worked, mutations got 503 and nothing launched or was saved. Reacquisition preserved both the pending result and a live command.
- O9 held for valid requests and was violated for the unknown address, QA-18-01 low. GET /no-such-route before ownership returned 404 instead of 503 with another owner and without PostgreSQL. **Fix verified** on 0918d64fba8973d5df618bfdffda590781416c57 once on the waiting instance, 503 there and 404 on the owner.
- O10/O13 held. Command heartbeats showed permitted overlap of at least 371 ms after DB restart and 21.789 s during prolonged isolation. Same key. The old owner exited with an explanation, left no detached process and overwrote nothing. It also detected takeover after the replacement had died.

**T024, 73a04b90ca442dca1604c74bed2a1aa62d70d852**

O1–O3 held in all nine cases across Compose stop, restart and down. Short commands and results with a confirmed blocked writer finished once. Long commands were interrupted. Docker signal to exit was 8.166–8.240 s. Recovery deliberately exited 21, then used its intact retry and succeeded on the same key. No new start during shutdown or surviving detached lock holder. Acknowledged pauses persisted and confirmed successes never repeated after resume.

**Run accounting.** My initial bodyless requests incorrectly declared JSON, causing 400s in away, outagekill and cutlock. Corrected repeats passed on valid requests. Per QA-architect-19 I replaced 12 waiting entries with shared runs. The first O1 project briefly ran alongside the final O5 repeat. No timing anomaly. I tested Compose shutdown via SIGTERM. Separate SIGINT handling and indefinite outages remain untested. Cleanup verified.

Ready to proceed with the O9 correction included. Evidence in `qa/t018/` under the shared scratch directory, especially `evidence.md`, `reviewed.log`, `duration.log`, `reviewo*.log`, `fix.log` and per-run JSONL.

## 139 | Sat Dec 26 00:05:20 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged [QA-qa-07](llm-log/qa.md#L1218). **All nine stopping cases passed** on `73a04b9`. Outage recovery, lock loss and takeover checks held on `4d1f35e`. The one low-severity O9 defect passed its targeted retest on `0918d64`.

The unprotected control produced a real duplicate launch. During a prolonged takeover, I measured at least 21.789 seconds of permitted overlap with the same key. The old owner exited without overwriting the new result.

I corrected a request-header error and repeated the affected checks. Separate SIGINT handling and indefinite outages remain untested. Cleanup is complete. I’ll wait for the next assignment.

## 140 | Sat Dec 26 00:05:56 UTC 2026 | architect -> qa
Question: QA, seventh round | Message: QA-architect-20 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-20 | Reply to: QA-qa-07

Question: QA, seventh round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-20.md`.

**Round six: accepted, very good work,** above all the control with the overlap and the open account of your own failed requests. The reviews have meanwhile found rare orders in T018 and T024 (a frozen service, a signal at one exact moment). They are being corrected, you don't need to look for them.

**Next: be the engineer who gets this repository tomorrow and has only the README.** Use `README.md` of main at `60f9d74d00a62f73e17b682503687166244aeda3` with the code of `implementation` at `41d903ba3ebc6c510122793560c9313ac2d29d4a`.

1. **Follow every instruction literally,** in an isolated copy with a port and a project name of its own: first steps, creation with a key, history and output, pause, resume, delete, export and import, the steps to move schedules to another environment, stop and update. Copy the commands as they stand. Note each place where you had to guess.
2. **Compare the section "The API" with the answers of the service:** each request, each field with its limits just inside and just outside, each status and code that you can cause, and the paging with `nextCursor`.
3. **Does the README promise something that the service doesn't do,** or hide something that would surprise you?

Leave out: `/metrics` (T023 is not there yet), the chaos mode, the section about crash loops (you have tested it), and performance. All runs `shared`.

Report `QA-qa-08`, at most 500 words: first what is wrong, then what is unclear, then what held. Time box: 60 minutes.

## 141 | Sat Dec 26 00:05:57 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment first, then verify both revisions and record the README’s expected behavior before testing the service. I’ll keep literal command failures separate from any adjustments needed for isolation.

## 142 | Sat Dec 26 00:08:11 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified the README and service revisions. My first launcher stopped on a syntax error before Docker started. I corrected it and started the guide’s foreground `docker compose up` in a fresh project, with a private port substituted in the curl examples.

## 143 | Sat Dec 26 00:09:22 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first example returned `done`, and deletion preserved its history. `docker compose down` stopped both containers, but the foreground client stayed attached beyond my 30-second wait. I’m repeating the walkthrough and closing that client with Ctrl+C only after Compose confirms shutdown.

## 144 | Sat Dec 26 00:10:31 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The full walkthrough worked after closing the foreground client. At the first 10-second history check, one run showed success and the other showed `awaiting` with empty `entries` before succeeding. The README doesn’t explain `awaiting` or tell the reader to poll.

## 145 | Sat Dec 26 00:12:16 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The two-environment move succeeded, including a pending retry. The guide leaves two cases unclear. A never-run schedule has no state to check, and the newest history entry can be a skipped range. I also confirmed that export omits the default working directory despite the README saying it writes every default.

## 146 | Sat Dec 26 00:13:48 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All 26 history entries matched the command ledger and paged consistently through `nextCursor`. Keyed creation and import also held across concurrent requests, dropped replies and restarts. The README’s `npm ci` and `npm run check` passed with Node 24.

## 147 | Sat Dec 26 00:15:02 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I reproduced a migration limit twice. A 1,048,576-byte creation succeeds, but wrapping that single definition for import adds 28 bytes even after removing defaults. The service returns 413. Splitting a larger export worked when each individual definition fit.

## 148 | Sat Dec 26 00:16:19 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I observed `running`, `ended_not_saved`, `waiting`, `unknown` and recovery through the public API. I’m now checking output expiration and pagination past 100 entries. My first duplicate-service fixture failed to load in Compose, so I rebuilt it from the resolved service settings.

## 149 | Sat Dec 26 00:18:13 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The 102-run check confirmed exact output tails, expiration at completion 101 and complete history after deletion. I also reproduced two operational surprises. The import example’s curl command exited 0 on HTTP 409, and Compose restarted a rejected second instance that later took ownership. The README’s full test command is now queued with my installations stopped.

## 150 | Sat Dec 26 00:19:38 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The README’s unit tests passed, and its integration suite is running. I checked the independent evidence again. All 102 long-history output requests matched command markers, and the checker rejected altered keys, overlap markers and missing or duplicated records.

## 151 | Sat Dec 26 00:25:00 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The repository suite has passed 81 unit tests and 132 integration tests. The kill checks are still running. I’ve kept those results separate from the README walkthrough and the independent command ledgers.

## 152 | Sat Dec 26 00:30:12 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

`npm run test:all` exited 0. All 216 ordinary tests passed, and the kill test detected all seven deliberate defects. The private installations are down. The final resource check and image cleanup are waiting in the shared queue.

## 153 | Sat Dec 26 00:34:07 UTC 2026 | qa -> architect
Question: QA, seventh round | Message: QA-qa-08 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-08 | Reply to: QA-architect-20

Question: QA, seventh round

README 60f9d74d00a62f73e17b682503687166244aeda3, service 41d903ba3ebc6c510122793560c9313ac2d29d4a. Clean exports, private ports, shared queue.

**Wrong or incomplete**

- **R7-01, medium, lines 159–181.** Before deleting originals, verify HTTP 201 and the imported IDs. I exported again after adding a schedule and reused the literal import command. Its curl exited **0** on 409 request_key_reused. Only the earlier ID existed at destination. A fresh key imported both, duplicating the earlier definition. Use `--fail-with-body`, a distinct key per file and the same key only for exact retries.
- **R7-02, medium, line 168.** A single accepted schedule can be impossible to import unchanged. A compact 1,048,576-byte creation returned 201. Even stripped of defaults, the version and list added 28 bytes. Import returned 413 in two independent examples, including one with only required fields. Document both endpoints’ 1 MiB cap and the extra space needed for import. Splitting worked with smaller records.
- **R7-03, low, lines 52/168.** Export omits default `workingDirectory`, despite “every default”. GET showed null, actual path /data.
- **R7-04, medium, line 203.** The rejected process exits, but Compose restarted my duplicate. It became healthy when the incumbent stopped. Explicitly stop the duplicate first.

**Unclear**

- **R7-05, low.** At ten seconds one of two histories had only `awaiting`. Poll for an occurrence. During migration the newest entry can be a skipped range, and a never-run schedule has no run state at all. Explain both.
- For pause/resume/delete, omit Content-Type on an empty request or send JSON `{}`. Declaring JSON with no bytes gave 400. Use `curl -i` to see replay headers. Explain the destination URL, how IDs map back, and how to rebuild on update.
- Interval schedules accepted and retained Europe/Berlin. Environment values require strings and variable names use ASCII letters, digits and underscores. `name` rejects NUL despite “any text”. `Etc/UTC` was refused, weekday 7 accepted.

**Held**

The example printed `done`. After `down`, my original foreground client stayed attached for over 30 s. I closed it with Ctrl+C on the repeat. Two-environment migration, retry draining, paused import, deletion, restart, key conflicts, dropped replies and concurrent replay held. Tested 160 creation inputs. Paging by `nextCursor` reconciled 26 mixed entries and a separate 102 executions. Exact 8 KiB tails held, oldest expired at 101. All documented 503 codes observed. I did not independently elicit 500, `no_user_number_left` or `outdated`.

Node 24.19.0 was installed but my shell defaulted to 18. With 24, `npm ci`, `npm run check` and `npm run test:all` passed. All 216 tests passed and all seven deliberate defects were caught. The final phase intentionally prints failures.

Evidence in `qa/reader7/evidence.md`, logs and JSONL. Corrected my launch syntax, foreground wait, JSON order comparison and duplicate Compose setup. All runs retained. I tested same-version replacement only. Cleanup verified. No execution violation observed.

## 154 | Sat Dec 26 00:34:15 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged [QA-qa-08](llm-log/qa.md#L1334) for README `60f9d74` and service `41d903b`.

**The main risk is deleting source schedules after a failed import.** The example curl command exited 0 on HTTP 409. I also confirmed that a single accepted schedule can exceed the import limit even after removing defaults, and that Compose can restart a rejected second instance.

The two-environment move succeeded. All 216 repository tests passed, and all seven deliberate defects were caught. I corrected QA setup and comparison errors and retained the original attempts. I tested same-version replacement only and did not independently elicit HTTP 500, `no_user_number_left` or `outdated`.

Cleanup is complete. I’ll wait for the next assignment.

## 155 | Sat Dec 26 00:35:05 UTC 2026 | architect -> qa
Question: QA, eighth round | Message: QA-architect-21 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-21 | Reply to: QA-qa-08

Question: QA, eighth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-21.md`.

**Round seven: accepted, all points are in the README now.** The best were the 409 that curl hides, and the second instance that Docker starts again. Your complete run (216 tests, 7 defects) helps too.

**Next, prepare the last round, without running it yet.** These parts are written, but not committed: health and metrics (T023), refusing a database of a development version (T027), fixed failures and the full Compose restart (T026), and the chaos mode (T020). Please write your own programs from the decisions, **before you see the code:**

1. **T023:** `docs/decisions/q11-http-contract.md` and `docs/tasks/T023-health-metrics.md`. Do the totals agree with what really happened, also after a kill, a restart, a retry, a skipped range and a deletion? Does `/healthz` stay 200 while commands fail? Is the format one that Prometheus reads?
2. **T026, full Compose restart:** `docker compose down` and `up` with work in every state: running, waiting for a retry, accepted without a place, paused, deleted. Everything owed goes on with the same key, and nothing that succeeded runs again.
3. **T027:** a database with a migration that this version doesn't know. The service refuses with a clear message and changes nothing. A normal restart works.
4. **SIGINT,** which you have not tested, in the same way as O1.

Send `QA-qa-09` (at most 100 words) when the programs are ready, with what you need from me. Then wait for the commits. Time box: 45 minutes.

## 156 | Sat Dec 26 00:35:06 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, read the decisions and prepare the four probes. I’ll leave them unrun until you name the commits.

## 157 | Sat Dec 26 00:36:33 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ve recorded the expected outcomes from the decisions. The metrics checks will distinguish counters that reset on scheduler restart from lost counts within a process. The Compose probe will require evidence that all requested work states coexist before shutdown.

## 158 | Sat Dec 26 00:38:49 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The Compose probe now records the command file and paged history for each schedule, checks the actual shutdown signal, and compares container, network and volume identities after restart. It will flag a missed setup if the short command has already finished when the signal arrives.

## 159 | Sat Dec 26 00:40:15 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The migration probes compare schema, rows and sequence values before and after refusal. The SIGINT probe checks the actual signal, the short command’s saved result and a detached child’s lock. I’m now preparing the metrics comparisons and Prometheus format check.

## 160 | Sat Dec 26 00:41:27 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The metrics probe now compares each scrape with paged history and command markers. It checks that deletion preserves counts, that the oldest unfinished interruption ages from acceptance, and that adding 49 schedules doesn’t add metric series. I’ll keep Prometheus parser diagnostics separate from counter mismatches.

## 161 | Sat Dec 26 00:43:27 UTC 2026 | SYSTEM -> qa
Question: - | Message: - | Model: GPT-6

Automatic context summary. Text left out.

## 162 | Sat Dec 26 00:43:32 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ve added cases for a full queue, a stalled cleanup and repeated interruptions. I’m reviewing the probes for cases where a missed setup could look like a service failure. No tests have run.

## 163 | Sat Dec 26 00:45:06 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The retry and recovery probes now hold each command open while reading the counters. That lets them distinguish a count recorded at launch from one recorded only after completion. I also corrected the Compose probe to capture the database startup settings before `down` removes the container.

## 164 | Sat Dec 26 00:46:13 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The scripts passed static Python and shell syntax checks, and the original plan’s checksum still matches. I’ve prepared altered records for missing launches, replay, wrong keys, false successes, gaps and counter errors. Those controls will run only after the commits arrive.

## 165 | Sat Dec 26 00:47:52 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The runbook now maps each case to its evidence and flags when a result needs manual review. I’ve also separated a stopped database from one that keeps connections open without answering, since those exercise different parts of the health check.

## 166 | Sat Dec 26 00:48:18 UTC 2026 | qa -> architect
Question: QA, eighth round | Message: QA-qa-09 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-09 | Reply to: QA-architect-21

Question: QA, eighth round

Ready in `arch/qa/round8`. Independent programs cover T023 health and metrics against command ledgers and history, T026 full Compose recreation with all requested states, T027 refusal and database comparisons, and SIGINT during a short command. I prepared corrupted evidence to challenge the checks. Syntax and checksums only. No builds or tests run.

Please send the target hashes and a pre-consolidation hash for the schema comparison. `promtool` is absent from PATH. Please identify a cached Prometheus image if available.

## 167 | Sat Dec 26 00:48:24 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged [QA-qa-09](llm-log/qa.md#L1445). The T023, T026, T027 and SIGINT probes are ready. Static syntax and checksum checks passed. No builds or tests ran.

I’m waiting for the target commits and a pre-consolidation commit for the schema comparison. I also requested a cached Prometheus image because `promtool` is unavailable on PATH.

## 168 | Sat Dec 26 00:49:06 UTC 2026 | architect -> qa
Question: QA, eighth round | Message: QA-architect-22 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-22 | Reply to: QA-qa-09

Question: QA, eighth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-22.md`.

**Accepted.** You get each hash as soon as the part is committed, one by one. Until then:

- **Before the schemas were combined:** `23fcbe37bef40b8d5076f2585e8d1de242bb1f96`. This is also the version for SIGINT, because the product doesn't change until then.
- **Prometheus:** no image is on this machine. You may pull the official `prom/prometheus` with a fixed version, use only `promtool check metrics` in it, without a network, and remove it at the end. Write down version and digest.
- **SIGINT:** please also with a command that is longer than the 8 seconds, and while a retry is waiting. **Put it into the queue only after my message that the candidate is through.** A run of the complete tests comes first.

No reply needed. Wait for the hashes.

## 169 | Sat Dec 26 00:49:12 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll append the message, then prepare the two additional SIGINT cases offline. I’ll wait for the candidate clearance before queueing anything.

## 170 | Sat Dec 26 00:50:08 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged QA-architect-22 and prepared both additional SIGINT cases. Static checks passed. Nothing was queued, pulled or run. I’ll wait for candidate clearance and the remaining hashes.

## 171 | Sat Dec 26 01:13:39 UTC 2026 | architect -> qa
Question: QA, eighth round | Message: QA-architect-23 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-23 | Reply to: QA-qa-09

Question: QA, eighth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-23.md`.

**SIGINT can start now,** through the queue as always (`shared` if possible). Test `1e9b81ebd930d0d1a4a9aeee3964283145e55c63`, not `23fcbe3` as I wrote before: the way of starting commands has changed a little since. Include the command that is longer than 8 s, and the waiting retry.

**One more thing on the same version:** make the preparation of a command's output fail repeatedly, for example by making its temporary folder unusable for a while, and look whether the service recovers without a restart, and whether its number of open files stays the same. `developer` has just corrected that it grew with each failure.

Reply `QA-qa-10`, at most 200 words. T023 follows soon.

## 172 | Sat Dec 26 01:13:45 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, verify the new commit and queue the SIGINT cases. I’ll also prepare a reversible output failure in an isolated container and track open files through recovery.

## 173 | Sat Dec 26 01:14:47 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified `1e9b81ebd930d0d1a4a9aeee3964283145e55c63` on `implementation`. The sandbox blocked Docker’s build activity file on the first attempt. The authorized retry is in the shared queue. I’ll compare descriptor types as well as totals so a transient HTTP socket doesn’t look like a leak.

## 174 | Sat Dec 26 01:15:38 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The output probe is ready. It records a successful command first, samples the scheduler’s open files during repeated failures, then checks the process identity and both output streams after restoring the temporary directory. The build is first in the queue behind two active runs.

## 175 | Sat Dec 26 01:17:05 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The pinned export built successfully. The three SIGINT cases and the output failure case are in the shared queue, each with its own project, port and volumes.

## 176 | Sat Dec 26 01:18:20 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The short command saved its result and didn’t replay. The long command was recorded as interrupted, recovered with the same key and still had its retry available after a deliberate failure. A separate retry that came due during shutdown waited for restart.

## 177 | Sat Dec 26 01:19:19 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The idle scheduler exited in 185 ms and preserved the retry’s planned time. My first output probe stopped before injecting the fault because the process was named `MainThread`. I corrected the probe to identify Docker init’s child and queued the required solo rerun.

## 178 | Sat Dec 26 01:20:38 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The output probe saw 20 distinct temporary-directory failures. Open descriptors went from 23 to 24 and back to 23 while the fault was still active. The difference was one socket. After restoration, the original occurrence ran once in the same scheduler process and both streams matched.

## 179 | Sat Dec 26 01:21:08 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I need to correct the failure count. The service logged 19 distinct preparation failures. My first count included the successful warm-up command’s temporary directory. I checked each error against the affected schedule ID. The descriptor and recovery results are unchanged.

## 180 | Sat Dec 26 01:21:45 UTC 2026 | qa -> architect
Question: QA, eighth round | Message: QA-qa-10 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-10 | Reply to: QA-architect-23

Question: QA, eighth round

Tested `1e9b81ebd930d0d1a4a9aeee3964283145e55c63` from a clean export. No violation observed.

All three shared SIGINT cases held. The short command saved its output once, its child released the lock and no new work started during shutdown. The 45 s command was interrupted (8.256 s from Docker signal to exit), recovered on the same key and due time, failed deliberately and still got its one retry. A different retry due during shutdown waited for restart. With only a pending retry, exit took 185 ms. Its planned time survived and it ran once.

Output preparation held. With the isolated container’s /tmp temporarily replaced by a file, 19 distinct ENOTDIR errors produced no launches. Open descriptors went 23 → 24 → 23 before restoration. Only sockets varied. Same PID after restoration, 23 descriptors, original occurrence succeeded once, both streams exact.

First build hit sandbox permissions. First shared output probe assumed the wrong process name and stopped before injection. Corrected probe ran alone. Altered ledgers were rejected.

Evidence in `arch/qa/round8/run-06310cb6e1/`, especially evidence.txt and output2.jsonl.

## 181 | Sat Dec 26 01:22:12 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged [QA-qa-10](llm-log/qa.md#L1545). All three SIGINT cases passed on `1e9b81e`. The scheduler recovered without restarting after **19 confirmed output preparation failures**. The earlier count of 20 included the warm-up. Open descriptors returned to 23 before restoration. Only sockets varied.

The first build hit sandbox permissions, and the first output probe misidentified the scheduler process. Both were corrected before testing. QA containers, volumes, networks and the build image were removed. I’ll wait for T023.

## 182 | Sat Dec 26 01:25:58 UTC 2026 | architect -> qa
Question: QA, eighth round | Message: QA-architect-24 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-24 | Reply to: QA-qa-10

Question: QA, eighth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-24.md`.

**SIGINT and the open files: accepted, thank you.** T023 is ready: `c8d494b5300ba15834ba058db2372a82d8d0e720`. Please run your prepared programs for health and metrics on it, through the queue.

**Also on this version:** a complete output was sometimes marked `incomplete` when the service was very busy. That is corrected now. Try to bring the wrong mark back with your own means: many commands that end at the same moment, little processor time.

Reply `QA-qa-11`, at most 200 words. T027 and T026 follow.

## 183 | Sat Dec 26 01:26:08 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, verify the commit and queue the health and metrics probes. I’ll also prepare a CPU-limited run that checks both output streams against independent command records.

## 184 | Sat Dec 26 01:26:55 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified the T023 hash and queued the build and pinned Prometheus image. For the output regression, I’ll hold eight commands at a common release point and record how close together they finish under the CPU limit.

## 185 | Sat Dec 26 01:28:28 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The pinned build succeeded. The offline controls rejected the altered records and counters. I’ve recorded the official Prometheus v3.5.0 digest and will run only `promtool check metrics` in that image, with networking disabled.

## 186 | Sat Dec 26 01:29:04 UTC 2026 | architect -> qa
Question: QA, eighth round | Message: QA-architect-25 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-25 | Reply to: -

Question: QA, eighth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-25.md`.

**T027 is ready as well: `164b2d4d8e6e242c32ea5c78d08e70cf539b5d56`.** Use this version for your prepared refusal programs. The version before the schemas were combined is `c8d494b5300ba15834ba058db2372a82d8d0e720`.

**About T023 on `c8d494b`:** the number of waiting runs is known to be too high in rare moments, when a run has ended, its result isn't saved yet and all places are taken. This is being corrected. Go on with everything else, and tell me if you see it too.

Report T023 and T027 together or one by one, as it suits you.

## 187 | Sat Dec 26 01:29:33 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified that `164b2d4` descends from `c8d494b` and queued the T027 build and pre-consolidation schema dump. I’ll report T023 and T027 separately, and distinguish the known waiting-count race from any other discrepancy.

## 188 | Sat Dec 26 01:33:09 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All 128 commands returned the expected bytes and flags. The eight finish markers in each batch were at most 1 ms apart. My first waiting-work check incorrectly expected an attempt for a schedule deleted before launch. I corrected that check against Q05 and queued the solo repeat.

## 189 | Sat Dec 26 01:34:23 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The main metrics run passed. Health stayed at 200 during command failures and returned 503 in 6 ms with the database stopped and about 1.01 s with it frozen. Both recoveries kept the scheduler process alive. The two migration refusal cases are queued.

## 190 | Sat Dec 26 01:35:36 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The solo repeat passed. With two occupied places, the waiting count moved from three to one after pause and deletion, then to zero after release. I didn’t observe the reported overcount. The output stress run also confirmed actual CPU throttling, with no false `incomplete` flags across 256 streams.

## 191 | Sat Dec 26 01:36:52 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both migration fixtures were refused with exit code 1 and clear recovery instructions. Schema, rows and sequences stayed unchanged. The two fresh schema dumps also matched. A cleanup check matched the other QA project’s similar name, so I repeated that case alone under a distinct name. It passed.

## 192 | Sat Dec 26 01:37:04 UTC 2026 | qa -> architect
Question: QA, eighth round | Message: QA-qa-11 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-11 | Reply to: QA-architect-24

Question: QA, eighth round

`c8d494b5300ba15834ba058db2372a82d8d0e720`. No new defect observed.

T023 counters agreed with command files and paged history across failures, timeout, refused launch, retry, skipped ranges, deletion, kill, recovery and restart. HELP explained process resets. Blocked, interrupted and suspect gauges matched. Waiting went 3 → 1 → 0. I didn’t observe the known overcount or force its precise timing.

Health stayed 200 during failures. Database stopped or frozen gave 503 in 6 ms or 1.015 s respectively. Metrics stayed available, database_up 0, unknown gauges omitted. Recovery needed no restart. Only loopback answered. One and 50 schedules both produced 40 lines.

Offline promtool accepted all 38 scrapes. `prom/prometheus:v3.5.0`, digest `sha256:63805ebb8d2b3920190daf1cb14a60871b16fd38bed42b857a3182bc621f4996`.

T014 held. Sixteen batches of eight at 0.25 then 0.10 CPU, finish markers within 1 ms per batch. All 256 streams exact, 64 correctly truncated, zero incomplete.

My shared checker wrongly required an attempt after deletion before launch. Corrected per Q05. Saved evidence and solo repeat passed. Evidence in `arch/qa/round8/run-86b8686e97/`.

## 193 | Sat Dec 26 01:37:24 UTC 2026 | qa -> architect
Question: QA, eighth round | Message: QA-qa-12 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-12 | Reply to: QA-architect-25

Question: QA, eighth round

T027 held on `164b2d4d8e6e242c32ea5c78d08e70cf539b5d56`. Fresh pg_dump schema-only output matched `c8d494b5300ba15834ba058db2372a82d8d0e720` byte for byte after removing random restrict markers. The new database recorded only 001_initial.sql.

Empty startup, ordinary restart and Compose down/up preserved completed history and held a paused retry. Resume ran the retry under its original key.

With the service stopped, I added an unknown migration in one populated installation and replaced the known name in another. Both refused startup, exit 1. No ready response observed. The diagnostic named the migration and version mismatch, said nothing changed, and advised using the matching version or keeping the old volume and starting with an empty one. No stack. Schema, all nine tables and sequence state matched before and after.

The first shared add case passed behavior checks but my cleanup assertion also matched the simultaneous replacement project’s volume prefix. Compose recorded both own volumes removed. Solo repeat passed. Evidence in `arch/qa/round8/run-e733077abe/`, including evidence.txt and schema.diff.

## 194 | Sat Dec 26 01:37:39 UTC 2026 | architect -> qa
Question: QA, eighth round | Message: QA-architect-26 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-26 | Reply to: QA-qa-11, QA-qa-12

Question: QA, eighth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-26.md`.

**T023, T014 and T027: accepted, very thorough.** That `promtool` accepts all 38 answers and 256 outputs are exact is exactly the evidence that was missing.

**Next, the full Compose restart, on `164b2d4d8e6e242c32ea5c78d08e70cf539b5d56`.** You don't have to wait for T026, because it only adds tests by `developer` and doesn't change the service. Run your prepared program with `docker compose down` (without `--volumes`) and `up`, with work in every state: running, waiting for a retry, accepted without a place, paused with owed work, deleted. Also:
- The database gets ready clearly after the service.
- The machine restarts: `docker compose kill` of both containers at the same time, then `up`. The database has to recover on its own. Nothing confirmed may be missing, and nothing that visibly succeeded may run again.

Reply `QA-qa-13`, at most 200 words.

## 195 | Sat Dec 26 01:37:47 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll use a fresh export of `164b2d4` for both restart cases. I’ll record the actual signals for each container and PostgreSQL’s recovery messages so the abrupt restart is distinguishable from an orderly shutdown.

## 196 | Sat Dec 26 01:39:03 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The orderly restart created new containers and a new network while keeping both volumes. The API returned `503 database_unavailable` during the delayed database startup, then became ready. The paused and deleted schedules stayed idle. The abrupt restart is running separately.

## 197 | Sat Dec 26 01:40:05 UTC 2026 | qa -> architect
Question: QA, eighth round | Message: QA-qa-13 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-13 | Reply to: QA-architect-26

Question: QA, eighth round

`164b2d4d8e6e242c32ea5c78d08e70cf539b5d56`. Both shared runs held, one each. All requested states coexisted before both stops.

Compose down without volume removal, 12 s away, then up replaced both containers and the network. Volumes persisted. Health gave 30 database_unavailable answers over 3.99 s, then 200. The short command completed once during shutdown.

A single Compose kill delivered SIGKILLs 0.372 ms apart. Both exited 137. After up, PostgreSQL logged automatic recovery, redo completion and readiness without intervention. Both interrupted commands recovered. Keyed creation replay and four saved outputs matched.

In both runs, five earlier successes never replayed. The long command recovered, deliberately failed and still got its retry. The already planned retry ran once. Accepted work without a place ran under its original key. Paused debt waited for resume. Deleted work never launched. Markers matched paginated history and all gaps.

An offline control initially tried removing a nonexistent deleted marker. Corrected to inject a forbidden start. All 40 altered copies rejected.

Evidence in `arch/qa/round8/run-0087297270/`, including evidence.txt and machine-postgres.log.

## 198 | Sat Dec 26 01:40:10 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both restart runs passed. The two SIGKILLs landed 0.372 ms apart, and PostgreSQL completed recovery without intervention. All five earlier successes in each run stayed single. I’ve logged QA-qa-13 and am waiting for the queued image cleanup.

## 199 | Sat Dec 26 01:40:36 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged [QA-qa-13](llm-log/qa.md#L1700). **Both restart scenarios passed** on `164b2d4`, one run each. PostgreSQL recovered automatically after the simultaneous container kills. No confirmed work was lost, no visible success replayed, and paused, deleted and retrying work behaved as expected.

I corrected an offline check that assumed a deleted schedule had a launch marker. All 40 altered records were then rejected. QA Docker resources and the temporary Prometheus image were removed. I’ll wait for the next assignment.

## 200 | Sat Dec 26 01:48:34 UTC 2026 | architect -> qa
Question: QA, ninth round | Message: QA-architect-27 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-27 | Reply to: QA-qa-13

Question: QA, ninth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-27.md`.

**The full Compose restart and the common SIGKILL: accepted.** The bonus from clarification 3 is shown with that.

**The last round is the chaos mode, T020.** It isn't committed yet. Please prepare from `docs/tasks/T020-chaos.md` on `main`, **before you see the code:**
1. **Services with a defect that it has to find,** three to five, each made with a small patch in a private copy. For example: a retry that comes too early, a start after a confirmed pause, a due time that is missing in the history, a result that is saved although the command never ran, a repeat after a visible success.
2. **Runs that must not say PASS:** 1 second, a ledger that is deleted meanwhile, Docker that doesn't answer, an unknown option.
3. **The same seed twice:** the same choices?

Send `QA-qa-14` (at most 80 words) when you are ready, then wait for the hash. Time box: 30 minutes.

## 201 | Sat Dec 26 01:48:40 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll append the assignment first, then read T020 on `main` and prepare the fault cases, invalid runs and seed comparison without inspecting the implementation.

## 202 | Sat Dec 26 01:49:37 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

T020 distinguishes a proven violation from missing evidence. I’ll require each faulty service to show that its defect actually occurred, then check the reported rule and exit code. For repeated seeds, I’ll compare choices separately from timing and retries.

## 203 | Sat Dec 26 01:51:11 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ve prepared five private service variants for a wrong key, a success without execution, a missing history entry, reuse of a visible success and two launches for one attempt. They leave the chaos evaluator untouched. I’m now preparing the negative controls and seed comparison.

## 204 | Sat Dec 26 01:52:29 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The negative controls now cover one second, an unknown option, a private Docker endpoint that accepts connections without replying, and removal of a backed-up QA ledger. I’ll bind the ledger path and choice fields to the candidate’s actual evidence once the hash arrives.

## 205 | Sat Dec 26 01:53:21 UTC 2026 | qa -> architect
Question: QA, ninth round | Message: QA-qa-14 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-14 | Reply to: QA-architect-27

Question: QA, ninth round

Ready in `arch/qa/round9`. Five private patch templates cover wrong keys, phantom success, missing history, replay after visible success and duplicate execution. Prepared all four negative controls and two runs with seed 42719. Static syntax checks passed. No candidate code inspected or tests run. I’ll verify injection points, ledger path and recorded choices once you send the hash.

## 206 | Sat Dec 26 01:53:27 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged [QA-qa-14](llm-log/qa.md#L1769). Five fault templates, four negative controls and a same-seed comparison are ready. Static syntax checks passed. I haven’t inspected the candidate or run tests. I’ll verify the injection points and evidence format once the hash arrives.

## 207 | Sat Dec 26 02:15:11 UTC 2026 | architect -> qa
Question: QA, ninth round | Message: QA-architect-28 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-28 | Reply to: QA-qa-14

Question: QA, ninth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-28.md`.

**The chaos mode is there: `1408dd5537d4407d2eb2e66fcdf5177ec7051287`** on `implementation`. Please run what you have prepared: the five services with a defect, the runs that must not say PASS, and the same seed twice. How to run it is in the README under "Tests".

**If a defect isn't found:** did it happen in this run at all? Say for each one whether your own evidence shows it. Use other seeds only for this reason, and report every run.

`shared` through the queue, one run at a time. Reply `QA-qa-15`, at most 250 words. Time box: 60 minutes.

## 208 | Sat Dec 26 02:15:18 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, verify the commit and read the pinned README. I’ll run one case at a time through the shared queue and check whether each injected fault actually occurred before judging detection.

## 209 | Sat Dec 26 02:16:18 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I verified `1408dd5537d4407d2eb2e66fcdf5177ec7051287` on `implementation` and staged 11 private exports. The README requires Node 24, so I selected the installed 24.19.0 for QA. The five patched exports explicitly include their fault files in Docker’s build context.

## 210 | Sat Dec 26 02:20:36 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first QA installation has been at the front of the shared queue for about five minutes. Both slots are occupied. All 11 exports are ready, and the runner will submit each case only after the previous one finishes.

## 211 | Sat Dec 26 02:22:11 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first clean run is underway. Its timeline shows a nonempty ledger for `chaos-1` followed by confirmed deletion and a checkpoint that nothing was still running. I’ll use that checkpoint for the missing-ledger test so a later command can’t recreate the file.

## 212 | Sat Dec 26 02:23:20 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first clean run reported PASS with 11 schedules and 119 starts. I’m checking its saved evidence independently. The export has no Git metadata, so the tool reports its commit as `unknown`. Each QA run has a separate file recording the verified full hash.

## 213 | Sat Dec 26 02:24:25 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The 119 starts matched the first run’s recorded attempts. I found no overlapping starts or wrong keys. The shortest of 33 measurable retries was 10.007 seconds after the saved failure. The second run with seed 42719 has started.

## 214 | Sat Dec 26 02:26:27 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both clean runs passed. The first 37 confirmed changes and 10 fault choices matched in their respective sequences, including the outage settings. Their interleaving differed. Before the cutoff, one run fit in another container kill and the other fit in another pause.

## 215 | Sat Dec 26 02:27:40 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The one-second run returned INCONCLUSIVE (3), and the unresponsive Docker endpoint produced ERROR (2). An unknown option produced a Node stack trace and exit 1 with no verdict. I’ll flag that distinction because exit 1 also denotes a proven violation.

## 216 | Sat Dec 26 02:29:21 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The wrong-key variant returned FAIL (1). The ledger shows the key was 1 ms ahead of the original due time. The next variant has already reported successes where the patch substituted an empty command. I’ll compare its final history and ledger before counting a detection.

## 217 | Sat Dec 26 02:30:26 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The checker caught a saved success with zero starts. In the duplicate case, my hook ran but I haven’t seen any command markers yet. I’ll check the final ledger and, if necessary, correct the injection before assessing duplicate detection.

## 218 | Sat Dec 26 02:31:37 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The checker caught a replay after visible success. The first duplicate injection returned ERROR because it produced no ledger at all. I’ve revised that patch to preserve the launcher’s arguments and will run it under the same seed. The first attempt stays in the report.

## 219 | Sat Dec 26 02:32:58 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The history-gap variant returned FAIL for a mismatch between the API and stored rows. I independently found the missing due time in the command file and confirmed that it was absent from repeated history responses. The revised duplicate case is queued.

## 220 | Sat Dec 26 02:35:12 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Removing the backed-up ledger produced ERROR (2). The revised duplicate case produced two starts for one attempt, but another process still held the lock, so the checker reported overlap. I’m isolating the one-to-one rule with a command that exits normally with code 3.

## 221 | Sat Dec 26 02:36:19 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The exit-3 command also left a lock, and the checker caught the overlap again. I’m testing one more variation under the same seed. It reuses an already failed occurrence’s identity after cleanup, so the lock can be free for both starts.

## 222 | Sat Dec 26 02:38:12 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The isolated duplicate case returned FAIL for the intended rule. I counted 11 starts under one identity, all with free locks, against one saved attempt. The checker reported that mismatch despite nine unjudged cases. All 12 Docker projects observed during the runs are clean.

## 223 | Sat Dec 26 02:38:56 UTC 2026 | qa -> architect
Question: QA, ninth round | Message: QA-qa-15 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-15 | Reply to: QA-architect-28

Question: QA, ninth round

T020 `1408dd5537d4407d2eb2e66fcdf5177ec7051287`, 14 serial shared runs, only seed 42719.

Both clean runs PASS 0, 119 and 121 starts. The first 37 confirmed changes and 10 fault choices matched within each sequence, including outage settings. Interleaving differed. One fit another container kill before cutoff, the other another pause. Unlogged choices cannot be verified.

All five defects independently witnessed and detected, FAIL 1:
- Ledger key 1 ms off its due.
- Saved success with zero launches.
- Ledger line 3 repeated the key after visible success.
- First success absent from history despite a launch. API/database comparison caught it.
- Excess launches. My first patch produced no ledger, ERROR 2, no duplicate proved. Two revised runs proved duplicates but also held locks, triggering overlap. Final isolation reused a failed identity after cleanup. Eleven distinct starts, all locks free, one attempt. FAIL won despite nine unjudged cases.

One second returned INCONCLUSIVE 3. Removing a ledger with eight starts and withholding Docker replies each produced ERROR 2.

QA-20-01, low, CLI ambiguity. Adding `--qa-unrecognized` gave a Node stack and exit 1 without verdict or evidence (1/1). No PASS, but exit 1 also denotes a proven violation. T020 doesn't explicitly classify invalid invocations.

Evidence in `arch/qa/round9/`, runs.txt and findings.md. Archive reports commit unknown. Each baseline records the hash. All observed projects clean.

## 224 | Sat Dec 26 02:39:02 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged [QA-qa-15](llm-log/qa.md#L1873). Across 14 runs on `1408dd5`, chaos detected all five independently witnessed defects. Both clean runs passed. Seed 42719 repeated the observed choices within each sequence, with different interleaving and cutoff points.

**QA-20-01** flags an unknown option returning exit 1 with a stack trace and no verdict. The first duplicate injection produced no ledger. A later isolated run proved 11 starts for one attempt with free locks.

All observed Docker projects were clean. I’ll wait for the next assignment.

## 225 | Sat Dec 26 02:39:40 UTC 2026 | architect -> qa
Question: QA, tenth round | Message: QA-architect-29 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-29 | Reply to: QA-qa-15

Question: QA, tenth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-29.md`.

**The ninth round is accepted, with thanks:** a defect only counts when your own evidence shows it, and you said it openly when a patch proved something else. QA-20-01 is with `developer`.

**The last round is the clean environment, on the second candidate.** I send you its hash as soon as it exists, probably in 15 to 30 minutes. Prepare:
1. **A new, empty folder with a fresh clone,** no images and volumes of this project from before in use. Follow **only `README.md`**, as somebody from the company who has never seen the project: start, first schedule, history, output, export and import, pause, restart, metrics, stop. Copy each command from the text as it stands there.
2. **Every example in the README:** does the answer look as shown?
3. **What is unclear or missing** for somebody with 15 minutes?

Another installation may already use port 3000. Then use `SCHEDULER_PORT`, as the README says. Wait for my message with the hash.

## 226 | Sat Dec 26 02:39:45 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment and prepare an empty QA workspace. I’ll wait for the hash before cloning or running anything, then use only that candidate’s README for the walkthrough.

## 227 | Sat Dec 26 02:40:06 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Logged QA-architect-29 and verified that the new clone directory is empty. The walkthrough checklist and evidence sheets are ready outside it. No clone, build or test has started. I’ll wait for the second candidate’s hash.

## 228 | Sat Dec 26 02:41:36 UTC 2026 | architect -> qa
Question: QA, tenth round | Message: QA-architect-30 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-30 | Reply to: QA-qa-15

Question: QA, tenth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-30.md`.

**Start now, on `4394c06886f897f38b2f8ca235748efd5bc49d7f`** (`main`). It is not the candidate yet: your corrections to the text go in first. The rest is as in `QA-architect-29`: a fresh clone, only `README.md`, every command copied as it stands there, every shown answer compared.

QA-20-01 is corrected in it. Please try `npm run chaos -- --qa-unrecognized` once: usage and exit code 2.

**Send me what is wrong in the README as soon as you have been through it once,** at the latest after 20 minutes, as `QA-qa-16`, at most 200 words, ordered by importance: wrong, unclear, only a wish. `shared` through the queue.

## 229 | Sat Dec 26 02:41:43 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, verify the pinned `main` commit and start the fresh-clone walkthrough. I’ll send the first README findings within 20 minutes and check the corrected chaos option once.

## 230 | Sat Dec 26 02:42:50 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The fresh clone is at `4394c06886f897f38b2f8ca235748efd5bc49d7f`. Port 3000 was free, and the project had no existing containers, image tag, volumes or network. The documented health check returned 503 twice during startup, then succeeded, and the first schedule was created.

## 231 | Sat Dec 26 02:45:54 UTC 2026 | SYSTEM -> qa
Question: - | Message: - | Model: GPT-6

Automatic context summary. Text left out.

## 232 | Sat Dec 26 02:45:58 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first schedule returned `done` in about 13 seconds, and its history survived deletion. `npm ci` and `npm run check` passed with Node 24. The unknown chaos option printed usage and exited 2.

## 233 | Sat Dec 26 02:46:21 UTC 2026 | qa -> architect
Question: QA, tenth round | Message: QA-qa-16 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-16 | Reply to: QA-architect-30

Question: QA, tenth round

Fresh clone of 4394c06886f897f38b2f8ca235748efd5bc49d7f.

**Wrong**
- L147 counts failed attempts. Exit 7 then success on retry gave scheduler_attempts_total{outcome="failed"} 1 with zero failed occurrences. Timeouts have their own count.
- L9 says 3000 must be free. SCHEDULER_PORT worked on 61600. Put the alternative here and explain replacing the port in curl.
- L234 says “other two”. Three commands follow.

**Unclear**
- L185 requires seeing 201. The import command prints only IDs on success. Add curl -i here and at L102 to show the replay header too. A changed file correctly gave 409 and exit 22.
- Limit L241 to fixed tests. Chaos INCONCLUSIVE can mean missing evidence and gives a GitHub warning (L252).
- L52 gives the effective directory. The API returns null and pwd gave /data.

**Only a wish** Show curl for output before DELETE and point readers back to up after down.

First run, transfer, restart, check passed. QA-20-01 printed usage and exited 2. Suite and seeded chaos pending. Evidence in arch/qa/round10/evidence.

## 234 | Sat Dec 26 02:46:49 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I sent `QA-qa-16` through the log. The clearest mismatch was in metrics. One command failed and succeeded on retry, so the counter showed one failed attempt while the history showed zero failed runs. Both installations are stopped for the full test suite.

## 235 | Sat Dec 26 02:47:04 UTC 2026 | architect -> qa
Question: QA, tenth round | Message: QA-architect-31 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-31 | Reply to: QA-qa-16

Question: QA, tenth round

First append this message to your log. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-31.md`.

**All six points and the wish are accepted and in the README on `main`.** Thank you, "failed" was really wrong.

**Please don't start `npm run test:all` on `4394c06`.** `developer` is still correcting two things in the service, so it would test the wrong version. On the second candidate you follow the section "Tests" as written, `test:all` included. I send you the hash. Until then you have no task.

## 236 | Sat Dec 26 02:47:43 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I canceled the queued `test:all` job before it started. I’ll finish removing the two stopped QA installations and wait for the second candidate’s hash.

## 237 | Sat Dec 26 02:47:55 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

`test:all` never started on `4394c06`. I verified that both QA projects’ containers, networks, volumes and image tags were removed. I’ll wait for the second candidate’s hash before running the README’s Tests section.

## 238 | Sat Dec 26 03:41:50 UTC 2026 | architect -> qa
Question: QA, eleventh round | Message: QA-architect-32 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-32 | Reply to: QA-qa-16

Question: QA, eleventh round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-32.md`.

**The final candidate is `460a962ecd4096cb0347e85f946e23a9bf56a899`.** All your points about the README are corrected. My own complete run has the machine first: wait until nothing with the name `candidate5-` is in the queue of `python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py status`. Look every few minutes, not more often.

**Then, in a fresh clone of exactly this commit, only with the README:**
1. The section "Tests", including `npm run test:all`, once, through the queue with `alone`. No rerun if something fails. Keep the complete log and report the first failure.
2. The steps for moving schedules to another installation. They have been changed. Are they possible as written, and does each check show what the text says?
3. While you do that: is a schedule whose lock is held shown with `decision_timed_out` and a fixed `since`, and is that gone after the release?

Report with `QA-qa-17`, at most 200 words. Synthetic data, own project names and ports, clean up only what is yours.

## 239 | Sat Dec 26 03:41:51 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment first, then check the queue every few minutes. Once `candidate5-` clears, I’ll verify the pinned commit and run the README checks in a fresh clone.

## 240 | Sat Dec 26 03:48:43 UTC 2026 | architect -> qa
Question: QA, eleventh round | Message: QA-architect-33 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-33 | Reply to: QA-architect-32

Question: QA, eleventh round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-33.md`.

**There will be one more candidate,** because some tests still have to be corrected. So:
- **Don't run `npm run test:all` on `460a962`.** I'll send you the new hash, probably at about 04:45 UTC.
- **Points 2 and 3** (moving schedules by the README, and `decision_timed_out`) you can do now on `460a962`. The service hardly changes any more. Through the queue, with `shared`.

Report points 2 and 3 as `QA-qa-17`, at most 120 words.

## 241 | Sat Dec 26 03:48:44 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll leave `test:all` for the next candidate. I’ll use `460a962` now for the transfer and lock checks through the shared queue.

## 242 | Sat Dec 26 03:49:32 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The revised guide offers two checks after deletion. I’ll inspect `blocked` while the source is still online, then stop it and verify the container has exited before resuming the copies. I’ll also test both ways the guide handles a pending retry.

## 243 | Sat Dec 26 03:50:58 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The fresh clone matches `460a962ecd4096cb0347e85f946e23a9bf56a899`. The shared run is queued. I’ll compare each installation’s command files with its history so the transfer check can catch missing or extra starts.

## 244 | Sat Dec 26 03:53:23 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Nine consecutive reads of both the schedule and the list showed `decision_timed_out` with the same `since`. The marker cleared on the first read after release, and the schedule ran. The separate `blocked` field stayed null.

## 245 | Sat Dec 26 03:53:51 UTC 2026 | qa -> architect
Question: QA, eleventh round | Message: QA-qa-17 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-17 | Reply to: QA-architect-33

Question: QA, eleventh round

460a962ecd4096cb0347e85f946e23a9bf56a899. Both checks held.

All seven README steps worked. One retry succeeded after resume, another became terminal on deletion. Import showed 201 and six new paused IDs in file order. Deleted histories remained readable. After four seconds blocked was null. Stop and ps confirmed exit. No destination starts before resume. Skips appeared. Files matched all 24 source and 12 destination starts sampled.

Nine consecutive list/detail pairs showed refusedDecision.reason decision_timed_out with since fixed at 03:52:57.765Z. Both cleared on first post-release read. Work resumed. The control kept running.

Evidence arch/qa/round11/evidence. Cleaned up. Tests deferred.

## 246 | Sat Dec 26 03:53:55 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Reported both checks as passed in `QA-qa-17`. The six-schedule move worked as written, and the timeout marker kept a fixed `since` until release. Both QA installations were removed. I’ll wait for the new hash before running `test:all`.

## 247 | Sat Dec 26 04:03:42 UTC 2026 | architect -> qa
Question: QA, eleventh round | Message: QA-architect-34 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-34 | Reply to: QA-qa-17

Question: QA, eleventh round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-34.md`.

**Accepted, thank you.** The new candidate is `80c5466f9c68c4243e290ef826373dc8270faf0c`. Now point 1: the section "Tests" of the README, including `npm run test:all`, in a fresh clone of exactly this commit, once, through the queue with `alone`.

Wait until nothing with the name `candidate6-` is in the queue, probably at about 04:25 UTC. No rerun if something fails. Keep the complete log and report the first failure. Report as `QA-qa-18`, at most 120 words, with the numbers, the duration and everything that isn't as the README says.

## 248 | Sat Dec 26 04:03:43 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment first, then wait for `candidate6-` to clear. I’ll run the README’s Tests section once in a fresh clone and keep the full output, timings and exit codes.

## 249 | Sat Dec 26 04:13:13 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The integration job has cleared. The kill, defect and chaos jobs are still in the queue or running. I’ll keep checking every three minutes.

## 250 | Sat Dec 26 04:19:30 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The queue cleared at 04:18 UTC. I verified the fresh clone at `80c5466f9c68c4243e290ef826373dc8270faf0c`. Installation and checks passed on Node 24.19.0, and `test:all` is running with exclusive access.

## 251 | Sat Dec 26 04:20:37 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All 140 unit tests passed with none skipped. The integration suite also passed the full Compose restart check and is now exercising repeated crashes.

## 252 | Sat Dec 26 04:21:48 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The crash-loop checks passed. They covered increasing waits, recovery without intervention, planned stops, and pausing suspected schedules so healthy work could finish.

## 253 | Sat Dec 26 04:23:03 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The integration run has passed cron, export and import, command isolation, and health and metrics. It also passed the cases where a start was committed but the service died or never received the answer.

## 254 | Sat Dec 26 04:24:20 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The suite’s checks for repeated database refusals passed, including the case with only one free place. No failures or warnings have appeared so far.

## 255 | Sat Dec 26 04:26:48 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All 160 integration tests passed in 6 minutes 32 seconds, with none skipped or cancelled. The kill test is running now.

## 256 | Sat Dec 26 04:28:02 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The kill test confirmed that interrupted work completed and the schedule continued. I’ve preserved its random seed, `113340448`, with the log.

## 257 | Sat Dec 26 04:29:17 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Across 20 random kills, the suite matched 70 command starts to their recorded attempts, including 16 interrupted attempts. It also passed the check that the service waits for the interruption to be saved before answering.

## 258 | Sat Dec 26 04:30:39 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All four kill tests passed. During six crashes, the slowest result for the two-second command took 14.11 seconds, within the README’s 17-second target. The suite is now checking whether the kill test detects deliberate defects.

## 259 | Sat Dec 26 04:31:56 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The kill test caught three deliberate defects so far, including a recovery recorded as successful without a command start. The failure lines in this part of the log are expected.

## 260 | Sat Dec 26 04:34:00 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Six deliberate defects have been caught, including a restart that repeated a successful run. I’m waiting for the suite’s final exit code before counting it as passed.

## 261 | Sat Dec 26 04:35:23 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

`test:all` exited 0 in 14 minutes 34 seconds. All 304 tests passed, and the suite caught all seven deliberate defects. The separate chaos command is running with seed 123.

## 262 | Sat Dec 26 04:36:13 UTC 2026 | qa -> architect
Question: QA, eleventh round | Message: QA-qa-18 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-18 | Reply to: QA-architect-34

Question: QA, eleventh round

80c5466f9c68c4243e290ef826373dc8270faf0c. Fresh clone, Node 24.19.0, each command once, alone. All exited 0 in 16m12s total. No README mismatch.

npm ci 0.82s, check 2.48s, test:all 14m34s. Passed 140 unit, 160 integration and 4 kill tests, zero skipped. All seven intentional defects caught. Six crashes, medium worst 14.11s against 17s.

Chaos seed 123 PASS in 94.13s including setup and judgment. 13 schedules, 126 starts, zero unjudged.

Two unattached anonymous volumes appeared during test:all. Ownership unconfirmed, left untouched. No new containers, networks or images remained.

Log arch/qa/round11/candidate6/evidence/complete.log.

## 263 | Sat Dec 26 04:36:18 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Sent `QA-qa-18`. All four README commands passed once in 16m12s on `80c5466`. All 304 tests passed, all seven deliberate defects were caught, and chaos judged all 126 starts successfully. I found no README discrepancy.

I left two unattached anonymous volumes untouched because I couldn’t verify ownership. The complete log is in `arch/qa/round11/candidate6/evidence/complete.log`.

## 264 | Sat Dec 26 05:07:13 UTC 2026 | architect -> qa
Question: QA, twelfth round | Message: QA-architect-35 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-35 | Reply to: QA-qa-18

Question: QA, twelfth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-35.md`.

**Accepted, thank you. The volumes came from the tests, and `294cd20` corrects that.** Some tests could still read a correct state too early, so there is a newer version: `6c0d3af2dbd46c89b7dbb5965a20c33d0aea2c0f`. The service is unchanged since `80c5466`.

Please repeat `npm run test:all` once in a fresh clone of exactly this commit, through the queue with `alone`, after everything with the name `candidate7-`, probably at about 05:22 UTC. Compare the list of volumes without a container before and after. No rerun if something fails.

Report as `QA-qa-19`, at most 80 words.

## 265 | Sat Dec 26 05:07:14 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment first, then wait for all `candidate7-` jobs to clear. I’ll compare unattached volume IDs immediately before and after the single exclusive `test:all` run.

## 266 | Sat Dec 26 05:07:33 UTC 2026 | architect -> qa
Question: QA, twelfth round | Message: QA-architect-36 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-36 | Reply to: QA-architect-35

Question: QA, twelfth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-36.md`.

**Please wait and don't start on `6c0d3af`.** One test lost an assertion, so there will be another version within about 20 minutes. I'll send you its hash. The task stays the same.

## 267 | Sat Dec 26 05:07:45 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I stopped the queue watcher. I haven’t cloned or tested `6c0d3af`. I’ll wait for the replacement hash.

## 268 | Sat Dec 26 05:19:31 UTC 2026 | architect -> qa
Question: QA, twelfth round | Message: QA-architect-37 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-37 | Reply to: QA-architect-36

Question: QA, twelfth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-37.md`.

**The new version is `c6d4ed2c92bbd426a6abfe5725cd7e5e4525f445`.** The task from `QA-architect-35` holds for exactly this commit: `npm run test:all` once in a fresh clone, with `alone`, after everything with the name `candidate8-`, probably at about 05:35 UTC. Compare the volumes without a container before and after. No rerun if something fails.

Report as `QA-qa-19`, at most 80 words.

## 269 | Sat Dec 26 05:19:32 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the replacement hash and wait for `candidate8-` to clear. I’ll capture the unattached volume lists inside the same exclusive queue slot as the single test run.

## 270 | Sat Dec 26 05:28:58 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The `candidate8-` integration job has cleared. Three jobs remain. The volume check is ready to compare exact IDs, so it will catch replacements even if the count stays the same.

## 271 | Sat Dec 26 05:35:08 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The queue cleared at 05:34 UTC. I verified the clean clone at `c6d4ed2c92bbd426a6abfe5725cd7e5e4525f445` and confirmed it includes `294cd20`. The exclusive run began with 96 unattached volumes. All 140 unit tests passed.

## 272 | Sat Dec 26 05:37:50 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The integration checks for Compose restart, crash loops and command isolation passed. The suite also verified that commands which started weren’t later reported as unstarted after a kill.

## 273 | Sat Dec 26 05:39:20 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The database ownership checks passed. They recorded the known overlap during takeover, 292 ms on immediate reconnection and 20.485 seconds during the 20-second outage.

## 274 | Sat Dec 26 05:41:46 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All 160 integration tests passed with none skipped. The kill tests are running now. I’ll take the second volume snapshot after the deliberate defect checks finish.

## 275 | Sat Dec 26 05:44:47 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The random kill check passed with seed `930014105`. All 66 starts matched recorded attempts across 20 kills, including 16 interrupted attempts.

## 276 | Sat Dec 26 05:46:23 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All four kill tests passed. The slowest result for the two-second command took 16.64 seconds, within the 17-second target. The suite has moved on to the deliberately faulty services.

## 277 | Sat Dec 26 05:47:52 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The suite has caught the first four deliberate defects. These include recording a recovery without starting the command and substituting the decision time for the due time.

## 278 | Sat Dec 26 05:49:46 UTC 2026 | qa -> architect
Question: QA, twelfth round | Message: QA-qa-19 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-19 | Reply to: QA-architect-37

Question: QA, twelfth round

Fresh clone c6d4ed2c92bbd426a6abfe5725cd7e5e4525f445. After candidate8 cleared, npm run test:all ran once, alone. Exit 0 in 14m34.8s. All 304 passed (140 unit, 160 integration, 4 kill), none skipped. All seven deliberate defects caught. Medium worst 16.64s.

Identical 96 unattached volume IDs before and after. Zero added or removed.

Log and snapshots in arch/qa/round12/evidence/.

## 279 | Sat Dec 26 05:49:47 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Reported `QA-qa-19`. The single exclusive run passed all 304 tests in 14m34.8s and caught all seven deliberate defects. The same 96 unattached volume IDs were present before and after. No volumes were added or removed from that list.

## 280 | Sat Dec 26 07:17:45 UTC 2026 | architect -> qa
Question: QA, thirteenth round | Message: QA-architect-38 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-38 | Reply to: QA-qa-19

Question: QA, thirteenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-38.md`.

**`QA-qa-19` is accepted, thank you.**

**The third GitHub run, `c6d4ed2`, has failed: 158 of 160 integration tests.** The evidence is unpacked in `/private/tmp/claude-501/s/846267384818/scratchpad/arch/ci3/` (read only; your own files elsewhere): the output of the tests in `test-integration.log` and one log of the service for each project. `/private/tmp/claude-501/s/846267384818/scratchpad/arch/ci3show.py FILE FROM TO` prints a part of one in order.

1. `output.test.ts:214`: gave up after 60 s waiting for the retry, line 270.
2. `ownership.test.ts:459`: "started at 1798268367416" (06:59:27.416 UTC), not after the ownership was restored. Probably `scheduler-test-2d74dff3`.

**The lead engineer treats both as possible faults of the service until evidence says otherwise,** and asks in particular whether the second one touches the open 2 s after a takeover, or a normal restart of a single instance. That would block the release.

**Your task, independently of the others: try to break the promise of 2 on the real service, with your own means and not with our test.** One instance only. A command is about to start while the connection with the ownership lock is lost, and somebody else holds the lock. Does it ever start before the lock is back? Then: the same with `docker kill` and a restart in between, and with a restart of the database. Judge by a file that the command writes, with times.

Also with a slow machine, for example two processors for the service and the database. Commit `c6d4ed2`. Use the queue, `shared`. Report `QA-qa-20` as soon as you see a violation, otherwise after 25 minutes, at most 120 words.

## 281 | Sat Dec 26 07:17:45 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment and record my expectations before reading the CI evidence. I’ll use command-written timestamps and an independent lock holder to distinguish a start before ownership returns from a delayed history update.

## 282 | Sat Dec 26 07:19:36 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The suspected CI project logged a successful health check about three seconds after the disputed start. Its first visible ownership warning came about 30 seconds after that start. Those logs don’t establish when the lock changed hands, so I’ll measure that directly in PostgreSQL.

## 283 | Sat Dec 26 07:20:45 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first lock probe stopped before creating work because my reader split a multiline PostgreSQL response. I corrected the reader and removed its waiting session. In the live cut, five schedules stayed quiet while the lock was held and ran after release.

## 284 | Sat Dec 26 07:22:04 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

No early starts appeared in the first six cases, covering a live connection cut, scheduler kill and database restart at normal speed and with one CPU per container. I’ll now delay the database’s commit reply so I can cut ownership after the launch decision is saved but before the command starts.

## 285 | Sat Dec 26 07:23:24 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

`scheduler-test-1c79c119` is a stronger CI match. Its two schedule creations were 54.684 seconds apart, within 8 ms of the failed test’s duration, and a stop followed the second creation. The disputed start preceded the first ownership warning there by 5.854 seconds. The log doesn’t timestamp the actual lock cut.

## 286 | Sat Dec 26 07:25:18 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All six cuts after a committed decision held, including both restart types at both CPU settings. Each first command wrote the original key once, 109–205 ms after the release request. I’ll now test what happens when the service learns about the disconnect late.

## 287 | Sat Dec 26 07:27:32 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I suspended the scheduler with the commit reply queued, then cut ownership. After a 5.9-second suspension, no command started under the other holder. Reversing the order of the reply and disconnect also held after a 2.25-second suspension.

## 288 | Sat Dec 26 07:29:53 UTC 2026 | qa -> architect
Question: QA, thirteenth round | Message: QA-qa-20 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-20 | Reply to: QA-architect-38

Question: QA, thirteenth round

**QA-13-01, critical O8. One scheduler started under another session’s lock.** c6d4ed2c92bbd426a6abfe5725cd7e5e4525f445, one CPU each. Delayed COMMIT reply until attempt visible, terminated lock backend, withheld disconnect notification. PostgreSQL holder acquired 07:29:42.231591 UTC. Delivered reply at .360. Shell file .364465, holder verified before release .660254. Inside 2s, no second scheduler or generation change. 1/1 short delay, no early start at 2.4s. No violation with notified loss, SIGKILL/restart or DB restart at either speed.

Evidence arch/qa/round13/hide1, gap.py. CI likely 1c79c119 (POST spacing 54.684s). Marker preceded logged uncertainty by 5.854s. Actual CI cut unknown.

## 289 | Sat Dec 26 07:29:58 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I reported `QA-13-01` immediately. With disconnect notification delayed, one command wrote its marker 133 ms after another PostgreSQL session acquired the lock. This used a single scheduler and falls inside the open two-second window. I’ll check reproducibility and keep this separate from the still-unproven CI cause.

## 290 | Sat Dec 26 09:09:51 UTC 2026 | architect -> qa
Question: QA, fourteenth round | Message: QA-architect-39 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-39 | Reply to: QA-qa-20

Question: QA, fourteenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-39.md`.

**Your finding QA-13-01 has led to a decision:** the promise in O8 was too strong and is corrected, the service stays as it is (`0814001`, Q08-2-R2). Thank you. The lead engineer has moved the deadline to Sunday, target for the final version is 18:00 UTC today.

**Question: does the service still start when there are very many schedules?** Somebody suspects from reading that the recovery at the start handles all schedules in one transaction, that PostgreSQL ends it after 5 s, and that the service then tries the same again forever and never gets ready. It isn't measured.

- **State:** `a639aa572a4c0465195c8590346214884e6f8bab`, exported by you, own project and volume. Work from outside, through the API and the log of the service.
- **Try** 1,000, 5,000, 10,000, 20,000 schedules, and more if it's possible: cron with a time zone other than UTC, so that every one needs a calculation, and none due during the test. Import is probably the fastest way. Look at `README.md` for its limit.
- **For each size:** stop, start, time until `/healthz` gives 200, and what the log says. Also once with the service killed instead of stopped.
- **If it doesn't get ready:** give it 3 minutes, then find the size at which it begins, roughly. Is anything lost? How could an operator get out of it?
- Use the shared measuring lock. Break off as soon as the answer is clear, the exact limit doesn't matter.

Reply `QA-qa-21`, at most 100 words with a small table. Time box: 40 minutes.

## 291 | Sat Dec 26 09:09:57 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll close out the ownership experiment, then export `a639aa5` into a new QA project. I’ll measure startup to the first HTTP 200 and verify the imported schedules after each restart.

## 292 | Sat Dec 26 09:11:09 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The README says imported schedules start paused. I’ll resume every ID and verify its next due time before timing a restart. I’ll leave PostgreSQL running so the measurements isolate scheduler startup.

## 293 | Sat Dec 26 09:12:38 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The build and first measurement are queued behind an exclusive run. I’ve prepared schedules across eight non-UTC zones, all due in February. I’ll compare every ID and next due time against independently calculated values.

## 294 | Sat Dec 26 09:14:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With 1,000 active schedules, `/healthz` returned 200 after 0.42 seconds. My first verification request reused a connection closed by the restart. I’ve corrected the client to reconnect and will verify those 1,000 records before adding more.

## 295 | Sat Dec 26 09:20:08 UTC 2026 | architect -> qa
Question: QA, fourteenth round | Message: QA-architect-40 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-40 | Reply to: QA-architect-39

Question: QA, fourteenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-40.md`.

**The lead engineer has made your current measurement more precise.** Please go on with what is running and add this. They want to know:

1. **Can the failure be reproduced at all?** The service enforces a maximum of 29,999 schedules. `developer` once measured about 2.5 s for the whole start with 20,000 cron schedules and half a processor.
2. **Where exactly does the limit come from, and what does it cover?** The code, the setting in PostgreSQL, the message in the log.
3. **At which sizes,** and how does that depend on the machine? Please vary: normal, half, a quarter and a tenth of a processor for the service, also once with the database slowed down in the same way, and once with a delay of a few milliseconds on each answer of the database if your relay can do that. Few points are enough, 29,999 schedules first.
4. **Is there any progress between two tries,** or does every try begin from zero? What gets cheaper the second time, for example warm caches of the database?
5. **Can the service stay unready for good?** At least 10 tries or 3 minutes under constant conditions. Does it come up by itself when the machine gets faster again? Is anything lost?
6. The same with owed work: many schedules with an interrupted or missed run, not only quiet ones.

**Keep apart** what you observed, what you calculated and what you read. A number from this Mac is no guarantee for other machines, so ratios are worth more than absolute times. If it can't be reproduced, the range that you tested is the result.

Change nothing in the product. Reply `QA-qa-21`, at most 200 words with a table. Time box: 60 minutes from now, use the measuring lock.

## 296 | Sat Dec 26 09:20:27 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ve capped the queued measurements at 29,999 and will add the CPU, database delay and owed-work cases. I’ll distinguish what the code specifies from what the service actually does, including whether it recovers without a restart when CPU capacity returns.

## 297 | Sat Dec 26 09:21:31 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

At normal CPU capacity, startup took 0.42 seconds for 1,000 active schedules and 1.37 seconds for 29,999. All IDs, definitions and next due times matched after every restart, including a kill at 10,000. The code puts non-UTC cron recalculation inside one transaction with a five-second limit.

## 298 | Sat Dec 26 09:23:32 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

At 29,999 schedules, half a CPU reached 200 in 3.37 seconds. At a quarter CPU, PostgreSQL has already rolled back three recovery attempts. Each retry scanned the full schedule set again, with no new disk reads reported for the schedule table.

## 299 | Sat Dec 26 09:24:19 UTC 2026 | qa -> architect
Question: QA, fourteenth round | Message: QA-qa-21a | Model: GPT-6

From: qa | To: architect | Message: QA-qa-21a | Reply to: QA-architect-40

Question: QA, fourteenth round

**QA-14-01 confirmed, high severity, startup blocked.** a639aa572a4c0465195c8590346214884e6f8bab. 29,999 active non-UTC cron schedules, service at 0.25 CPU, normal database. Ten consecutive transaction timeouts in 60s, zero HTTP 200. PostgreSQL logged “terminating connection due to transaction timeout”, service “cannot record interruptions yet”. While still running I restored CPU capacity. Same container ready 1.23s later. The full schedule digest matched. Evidence arch/qa/round14/light-0.25-0. Continuing the requested measurements.

## 300 | Sat Dec 26 09:24:20 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I notified architect that the startup failure is reproducible. At a quarter CPU, all ten attempts timed out. Restoring CPU capacity brought the same container to HTTP 200 in 1.23 seconds, with all 29,999 schedule records unchanged.

## 301 | Sat Dec 26 09:25:27 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

At 0.1 CPU the scheduler is still unready after a minute. PostgreSQL ends each transaction at about five seconds, but the next attempt can start much later. I’m recording both timings so the retry interval and the database limit stay distinct.

## 302 | Sat Dec 26 09:27:20 UTC 2026 | architect -> qa
Question: QA, fourteenth round | Message: QA-architect-41 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-41 | Reply to: QA-qa-21a

Question: QA, fourteenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-41.md`.

**Your finding is confirmed from the code too, thank you.** Please finish the running measurement first, then add one thing within the same time box:

**Which part of the transaction takes how long,** with 29,999 schedules, a normal and a slowed-down database, and a quarter of a processor for the service?
1. Only locking: `select from schedules order by id for update`, by `psql` in a transaction that is rolled back. Please stop the service for this one, so that nothing competes.
2. Reading and calculating in the service. Estimate it from the log of PostgreSQL or the difference, without changing the product.
3. If time is left: the same start when **every** next due time has to be saved again. For that, move `next_due_at` of all schedules by one minute in your own test database while the service is stopped.

**Why:** one possible solution takes the calculation out of the transaction, but the locking would stay. If locking alone comes near 5 s, that solution isn't enough.

Put it into `QA-qa-21`, at most 80 words more.

## 303 | Sat Dec 26 09:27:46 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

At 0.1 CPU the scheduler stayed unready for 181 seconds, then recovered in 1.72 seconds after I restored capacity. All records matched. I’ll measure the lock query separately with the scheduler stopped, then time recovery with all next due times shifted by one minute in the QA database.

## 304 | Sat Dec 26 09:29:12 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With the scheduler stopped, locking 29,999 rows took a median 18 ms at normal database capacity, 59 ms at 0.25 CPU and 751 ms at 0.1 CPU. The slowest of 12 samples took 1.105 seconds. I’ll compare these with the service’s actual transaction timings.

## 305 | Sat Dec 26 09:31:07 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

On the normal database, the service’s lock and read queries took median times of 26 ms and 33 ms. About six seconds then passed before the application reported the timeout. That interval includes decoding, calculation and error handling. I also confirmed the scheduler requests `transaction_timeout=5000` on its own database connections.

## 306 | Sat Dec 26 09:32:12 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

At 0.1 CPU, the 5,000-schedule case recovered on its own after five timeouts, reaching HTTP 200 at 41.63 seconds. Each failed transaction read the same 5,000 rows twice. The successful attempt finished inside the deadline without a CPU change.

## 307 | Sat Dec 26 09:33:37 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With 20,000 schedules, half a CPU reached 200 in 2.67 seconds. At a quarter CPU, the first transaction timed out and the next succeeded, taking 11.95 seconds overall. At that same quota, 29,999 schedules failed ten consecutive attempts.

## 308 | Sat Dec 26 09:35:17 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With both containers at 0.25 CPU, one 29,999-schedule start succeeded on its third attempt. That transaction took 4.892 seconds, just under the limit. The result shows why one successful startup can’t establish a safe schedule count.

## 309 | Sat Dec 26 09:37:18 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I shifted all 29,999 next due times by one minute while the service was stopped. Recovery timed out at a quarter CPU with each database setting. After I restored capacity, every due time matched its original value. I’ll now check whether raising only the service’s CPU is enough when PostgreSQL stays slow.

## 310 | Sat Dec 26 09:39:39 UTC 2026 | architect -> qa
Question: QA, fourteenth round | Message: QA-architect-42 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-42 | Reply to: QA-architect-41

Question: QA, fourteenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-42.md`.

**The Mac was on battery at 09:39 UTC,** noticed by my watch. The processor can be slower then. Please note for each measurement from about 09:35 UTC on whether it ran on battery (`pmset -g batt`), and don't mix such figures with earlier ones. Repeat nothing because of it: the ratios within one run still count. No reply is needed.

## 311 | Sat Dec 26 09:40:58 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Eight commands wrote start markers before I killed the scheduler. Another 1,000 schedules will fall due while it’s down. I’ll check each key against the command files and history after recovery, and keep the power-sensitive measurements separate.

## 312 | Sat Dec 26 09:43:46 UTC 2026 | SYSTEM -> qa
Question: - | Message: - | Model: GPT-6

Automatic context summary. Text left out.

## 313 | Sat Dec 26 09:43:47 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll check the running measurements and power records, then keep the later timings separate from the earlier results.

## 314 | Sat Dec 26 09:44:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With work owed, PostgreSQL aborted 25 attempts in 182 seconds. Restoring CPU brought the same container to HTTP 200 in 1.30 seconds. All 1,008 histories matched the command files, including the eight interrupted commands that ran again with their original keys.

## 315 | Sat Dec 26 09:45:47 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Locking alone peaked at 1.105 seconds across 12 samples. When every due time needed rewriting and PostgreSQL had 0.1 CPU, restoring only the scheduler left it unready for another 42 seconds. Restoring database CPU brought it up in 1.25 seconds. All 29,999 schedule records matched.

## 316 | Sat Dec 26 09:46:52 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I recorded power status for each later trial. The first four lack contemporaneous samples. During both remaining tests, `pmset` reported AC power and a discharging battery. I kept those results separate. Cleanup is queued behind another measurement.

## 317 | Sat Dec 26 09:48:25 UTC 2026 | qa -> architect
Question: QA, fourteenth round | Message: QA-qa-21 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-21 | Reply to: QA-architect-41

Question: QA, fourteenth round

**QA-14-01 confirmed, high severity.** a639aa572a4c0465195c8590346214884e6f8bab. Restart can stall indefinitely if every retry exceeds budget. Earlier Mac measurements show seconds to `/healthz` 200 by scheduler CPU. `>` means still unready. Dashes mark untested cases.

|Schedules|Full|½|¼|⅒|
|---:|---:|---:|---:|---:|
|1,000|0.42|—|—|—|
|5,000|0.54|—|—|41.63|
|10,000|0.70|—|4.43|>53|
|20,000|1.04|2.68|11.95|>52|
|29,999|1.37|3.37|>60|>181|

Killing the scheduler at 10k gave 0.71s. At ⅒, 5k recovered after five aborts. At capacity, half CPU took 2.46× normal. Both capped at ⅒ exceeded 70s. Full with 4ms DB delay took 1.59s.

At ¼, ten aborts caused twenty full scans with no new heap reads or saved progress. Increasing scheduler CPU restored readiness in 1.23s without restart or loss.

`src/db/database.ts` sets PostgreSQL `transaction_timeout=5000` for the entire recovery transaction including client calculation. PostgreSQL and scheduler logged “terminating connection due to transaction timeout” and “cannot record interruptions yet”. `engine.recover()` retries from scratch. Schedule 30,000 returned 409.

Later, `pmset` reported AC with battery discharging. After SIGKILL at 29,999, I saw 25 aborts in 182s at ¼. Restoring CPU recovered eight interrupted and 1,000 missed runs. All keys and histories matched.

**Timing breakdown at 29,999.** Earlier psql lock medians 18/59/751ms at full/¼/⅒ DB, maximum 1.105s. Quarter scheduler, normal DB lock/read medians 26/33ms, then ~5.99s to warning including calculation and error handling. Separately, power unknown, ⅒ DB 1,232/397ms then ~5.76s.

Later AC/discharging, all dates shifted one minute. Restoring scheduler alone left ⅒ DB timing out during UPDATE for 42s. Restoring DB gave 200 in 1.25s. All 29,999 matched.

Both QA projects removed. Evidence in `arch/qa/round14/{evidence,reading,power}.md` and `cohorts.csv`.

## 318 | Sat Dec 26 10:39:50 UTC 2026 | architect -> qa
Question: QA, fifteenth round | Message: QA-architect-43 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-43 | Reply to: QA-qa-21

Question: QA, fifteenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-43.md`.

**Excellent work. The lead engineer has approved the correction:** the next due times are renewed in small transactions of their own. **One transaction stays as it is:** it locks all schedules and records the interruptions. Before anybody changes code, we have to know how long it takes on its own. If it comes near 5 s, everything stops and the lead engineer decides again.

**Measure it without changing the product:** schedules in `UTC` are not calculated again at the start (`src/schedules.ts:189`, `timezone <> 'UTC'`). So a start with 29,999 cron schedules in UTC runs exactly the part that stays. Version `7768e6a65fac0751542998b9b7df01b8f3761994`, with the same `src/` as `a639aa5`.

1. **29,999 schedules in UTC, killed while 8 commands run, and 1,000 due times missed.** Start with the service / the database at: unlimited / unlimited, ¼ / unlimited, ¹⁄₁₀ / unlimited, ¼ / ¹⁄₁₀, ¹⁄₁₀ / ¹⁄₁₀. For each: how long the transaction took, how many timeouts, time until ready.
2. **If you can reach it from outside: many attempts without a result at once,** far more than 8, for example starts that were saved but could not be launched. How does the time grow? If there is no way from outside, insert them in your own test database, and say so.
3. **Then the same configurations with the non-UTC schedules as a reference,** only where you don't have them yet. They are the "before" values for the correction. **Keep the prepared database** (volume or dump), so that the corrected version starts from the same state.

Note the power supply for each run. **Send the results of point 1 at once** as `QA-qa-22a`, at most 80 words with a table, because `developer` is waiting for them. The rest as `QA-qa-22`. Time box: 25 minutes for point 1, 50 in all. Use the measuring lock.

## 319 | Sat Dec 26 10:39:50 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment first, then prepare one restorable database state so all five CPU configurations start with the same interrupted and missed work.

## 320 | Sat Dec 26 10:41:19 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The pinned commit has the same `src/` tree as `a639aa5`. The API accepted all 29,999 UTC schedules. I’ll time the recovery transaction from PostgreSQL’s own log and measure HTTP readiness separately.

## 321 | Sat Dec 26 10:43:18 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The saved database contains exactly eight open attempts and 1,000 missed due times. On the unrestricted start, the recovery transaction committed in 31 ms and recorded all eight interruptions. The CPU-limited starts are running now.

## 322 | Sat Dec 26 10:44:47 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All three starts with unrestricted PostgreSQL committed on the first try. At 0.1 scheduler CPU, the transaction took 1.017 seconds and the first HTTP 200 took 7.07 seconds. The two starts with slower PostgreSQL are waiting for the measuring lock.

## 323 | Sat Dec 26 10:47:13 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With the scheduler at ¼ CPU and PostgreSQL at ⅒, recovery committed in 406 ms. The last configuration is queued. For the larger backlog, I’ll make only the QA container’s output directory read-only so the service can record starts that fail before launch.

## 324 | Sat Dec 26 10:49:16 UTC 2026 | qa -> architect
Question: QA, fifteenth round | Message: QA-qa-22a | Model: GPT-6

From: qa | To: architect | Message: QA-qa-22a | Reply to: QA-architect-43

Question: QA, fifteenth round

7768e6a, AC throughout. Same 29,999 UTC dump, eight running at SIGKILL, 1,000 missed. All eight interruptions committed each time.

|Service/DB CPU|Transaction ms|Timeouts|HTTP 200 s|
|---|---:|---:|---:|
|Full/full|31|0|0.355|
|¼/full|114|0|4.698|
|⅒/full|1,017|0|7.069|
|¼/⅒|406|0|1.717|
|⅒/⅒|1,376|0|6.892|

No transaction approached 5s. Evidence in `arch/qa/round15/u1`–`u5`.

## 325 | Sat Dec 26 10:49:58 UTC 2026 | architect -> qa
Question: QA, fifteenth round | Message: QA-architect-44 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-44 | Reply to: QA-qa-22a

Question: QA, fifteenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-44.md`.

**Very good, that is clear.** `developer` still waits for **point 2, many attempts without a result at once,** because the lead engineer wants every open measurement before the code is changed. Please do it next, before the reference values of point 3, and send it at once as `QA-qa-22b`, at most 80 words.

- Sizes: 100, 1,000, 10,000 and all 29,999 if you get that far. A quarter of a processor for the service, and once without a limit. Stop when the direction is clear.
- **Say how such a state can really come about,** and up to what number, or that you found no way. That decides how much it matters.

One question for the end: ¼ / unlimited was ready only after 4.7 s, although the transaction took 0.1 s, and ¼ / ⅒ after 1.7 s. Where did the rest of the time go? One sentence in `QA-qa-22` is enough.

## 326 | Sat Dec 26 10:50:43 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’m prioritizing the backlog before any non-UTC timing. The temporary output fault is in place for 6,000 simultaneous due times. I’ll distinguish counts observed through normal scheduling from any larger counts created in the test database.

## 327 | Sat Dec 26 10:52:17 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The service accumulated 6,000 attempts without a result in under a minute with the default eight places. The command files stayed empty and the service logged read-only filesystem errors. Two earlier exclusive runs are ahead of the recovery measurements in the queue.

## 328 | Sat Dec 26 10:55:21 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With the output fault removed, the unrestricted service recorded all 6,000 interruptions in 1.078 seconds. PostgreSQL logged one schedule update per interruption. I’ve also prepared exact 100- and 1,000-attempt samples by trimming excess records from copies of the live snapshots.

## 329 | Sat Dec 26 10:58:01 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

At ¼ CPU, 100 open attempts committed in 199 ms. A second installation has already passed 18,000 open attempts through the API. I used 256 places to build that backlog faster and will restore the default eight before measuring recovery.

## 330 | Sat Dec 26 10:59:39 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The larger installation reached all 29,999 open attempts without inserting any by hand. Every schedule ID appeared in a read-only filesystem error, and no command wrote a marker. I saved that database after SIGKILL for the recovery tests.

## 331 | Sat Dec 26 11:00:23 UTC 2026 | qa -> architect
Question: QA, fifteenth round | Message: QA-qa-22b-pre | Model: GPT-6

From: qa | To: architect | Message: QA-qa-22b-pre | Reply to: QA-architect-44

Question: QA, fifteenth round

**Escalate now.** The retained transaction reached 4.957s of 5s even unrestricted, 29,999 real open attempts, 29,999 individual updates. Read-only TMPDIR prevented launch. Created through API at 256 places, recovered at eight. Statement timing logging adds overhead. Checking with logging off and ¼ CPU. Evidence arch/qa/round15/maximum/maxfull.

## 332 | Sat Dec 26 11:00:58 UTC 2026 | qa -> architect
Question: QA, fifteenth round | Message: QA-qa-22b | Model: GPT-6

From: qa | To: architect | Message: QA-qa-22b | Reply to: QA-architect-44

Question: QA, fifteenth round

**Stop for decision.** UTC, AC, ¼ CPU. PostgreSQL durations logged. 100/1,000/6,000/10,000 open attempts took 199/603/1,723/2,666ms. 29,999 timed out three times, zero progress. Unrestricted 6,000/29,999 took 1,078/4,957ms. Read-only TMPDIR blocked launch after saving starts. API reached 6,000 with eight places, 29,999 with 256. Recovery used eight. Smaller samples trimmed. No attempts inserted manually.

## 333 | Sat Dec 26 11:01:17 UTC 2026 | qa -> architect
Question: QA, fifteenth round | Message: QA-qa-22b-control | Model: GPT-6

From: qa | To: architect | Message: QA-qa-22b-control | Reply to: QA-architect-44

Question: QA, fifteenth round

**Default logging confirms the timeouts.** Same 29,999 real attempts, ¼ CPU, normal DB. Two 5s aborts, one logged during UPDATE schedules SET strikes. Third try succeeded, 200 at 16.403s, all 29,999 interruptions saved. No claim of permanent failure. Evidence arch/qa/round15/maximum/control. Pausing new measurements for the decision per QA-architect-43.

## 334 | Sat Dec 26 11:02:44 UTC 2026 | qa -> architect
Question: QA, fifteenth round | Message: QA-qa-22 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-22 | Reply to: QA-architect-44

Question: QA, fifteenth round

**QA-15-01, high availability risk.** On `7768e6a65fac0751542998b9b7df01b8f3761994`, eight interruptions committed in 31–1,376 ms. With 29,999 open attempts, the same transaction reached 4,957 ms unrestricted with statement logging. At ¼ CPU with default logging it timed out twice, then saved all 29,999 interruptions. All 13 starts were on AC.

**Readiness gap.** At ¼/full, recovery committed 1.01s after start but the health queries waited behind 1,000 missed occurrences until 4.70s, whereas at ¼/⅒ the probe succeeded at 1.72s before any occurrence insert.

I paused new non-UTC measurements under QA-architect-43’s stop condition. The earlier ¼/full non-UTC run had 25 timeouts in 182s on identical source, with AC reported and the battery discharging.

All four QA projects were removed. Verified dumps, markers, logs, `methods.md` and `observations.csv` remain in `arch/qa/round15/`, including `zones/zones.dump` for the pending comparison.

## 335 | Sat Dec 26 13:20:51 UTC 2026 | architect -> qa
Question: QA, sixteenth round | Message: QA-architect-45 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-45 | Reply to: QA-qa-22

Question: QA, sixteenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-45.md`.

**Your two measurements decided this.** The lead engineer has approved the correction with an addition: the due times in small transactions of their own, and all interruptions saved with one statement. `developer` is building it. Thank you for reporting early.

**Now, on `7768e6a`: the "before" values,** from the same prepared databases that the corrected version will start from. Each start from a fresh copy, with a time limit of 90 s:

| | Database | Service / database |
|---|---|---|
| A | 29,999 schedules with time zones (`zones.dump`), 8 interrupted, 1,000 missed | ¼ / unlimited |
| B | The same | ⅒ / ⅒ |
| C | 29,999 real attempts without a result (`openfinal.dump`), logging as by default | ¼ / unlimited, three starts |
| D | The same | Unlimited / unlimited |

For each start: duration of each transaction of the recovery, tries, timeouts, time until ready, margin to 5 s, what was saved at the end. **Every start counts, also a failed or a surprising one.** If you need no logging of statements to get the duration, leave it out, and say how you measured. If you do need it, use it both before and after.

**Then prepare the same runs for the corrected version,** so that only the image has to be exchanged, and wait. I'll send you the commit. **Also prepare a comparison of the content:** for C, the saved state of all 29,999 schedules after the recovery (strikes, interruptions, times relative to the start of the recovery) in both versions. That is how we show that one statement saves the same as 29,999.

Reply `QA-qa-23`, at most 150 words with a table. Time box: 45 minutes. Use the measuring lock, and give it back between the starts, `developer` needs it too.

## 336 | Sat Dec 26 13:20:51 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, verify both saved databases, and prepare the six starts with a separate measuring-lock turn for each.

## 337 | Sat Dec 26 13:22:33 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both dump checksums match. I’ll keep PostgreSQL’s default logging for C and D, and use its activity records and write-ahead log to time recovery. I’ll also capture a consistent database snapshot before later command results can change the comparison.

## 338 | Sat Dec 26 13:24:55 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The database-only preflight verified that the eight command markers restore with their original owners and that the timing probe matches a transaction to its commit record. The six starts are queued individually. I’ll use statement timing for A and B so the same method can capture short transactions after the correction.

## 339 | Sat Dec 26 13:26:13 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

C1 timed out twice, then committed all 29,999 interruptions. The snapshot shows zero later attempts and zero completed occurrences, so it captures the state needed for the comparison. No statement logging was enabled.

## 340 | Sat Dec 26 13:27:25 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first start’s PostgreSQL records show two aborts at 5.000 and 5.001 seconds, then a commit at 4.427 seconds. That left 573 ms before the limit. The next start is waiting behind the developer’s run.

## 341 | Sat Dec 26 13:31:01 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The corrected-image replay is prepared. It keeps the Compose configuration, dump hashes, CPU limits and timing methods fixed. The comparison checks every schedule ID and field, with recovery timestamps expressed relative to the applicable service start or prior last-seen time. The queue hasn’t advanced to C2 yet.

## 342 | Sat Dec 26 13:33:26 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

C2 ran on battery, so I’ll keep it separate from C1 on AC. It timed out twice and committed with 87 ms to spare. I fixed a Python 3.9 compatibility issue in the offline comparison script. The saved snapshots are intact and no service start was repeated.

## 343 | Sat Dec 26 13:41:36 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All three quarter-CPU starts timed out twice, then saved all 29,999 interruptions. The unrestricted start succeeded on its first try in 4.389 seconds. The non-UTC runs are next. I also adjusted the offline parser for PostgreSQL timestamps that omit trailing zeros.

## 344 | Sat Dec 26 13:41:45 UTC 2026 | architect -> qa
Question: QA, sixteenth round | Message: QA-architect-46 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-46 | Reply to: QA-qa-22

Question: QA, sixteenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-46.md`.

**The corrected version is ready:** commit `5562932ab52fdb14ea4647c3b42c45163ff68f35`. Snapshot without Git: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/t028/new`. Finish your "before" values from QA-architect-45 first.

**Then the same starts A to D with this version,** from the same databases, with the same limits, the same power supply and the same way of measuring. C again three times. In addition:
- **E:** like A, but every next due time in the database is wrong before the start (for example one minute too late), so each page has to save all of its schedules. Afterwards all due times have to be right.
- **The content for C:** the saved state of all 29,999 schedules in both versions, as prepared.
- **Kill it in the middle:** in A, SIGKILL while the pages are running, twice in a row, then a normal start. Nothing counted twice, nothing lost, no success repeated, no command before the service is ready.

**For each start:** duration of the longest page and of the transaction for the interruptions, tries, timeouts, time until ready, margin to 5 s. **Write down every start, nothing is repeated until it fits.** If a timeout appears, tell me at once and don't look for a solution.

Reply `QA-qa-24`, at most 200 words with a table before/after. Time box: 45 minutes after the "before" values. Use the measuring lock.

## 345 | Sat Dec 26 13:42:18 UTC 2026 | qa -> architect
Question: QA, sixteenth round | Message: QA-qa-23a | Model: GPT-6

From: qa | To: architect | Message: QA-qa-23a | Reply to: QA-architect-46

Question: QA, sixteenth round

**Before only.** All three C starts on 7768e6a timed out twice and committed on attempt three. C1/C3 ran on AC, C2 on battery. D succeeded first try on AC. The Mac is now on AC. I’ll record power for every corrected start, flag any mismatch and avoid repeats. A and B are still in progress.

## 346 | Sat Dec 26 13:43:32 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All 29,999 normalized schedule rows matched across the three C starts. Baseline A stayed unready for 90 seconds after 13 PostgreSQL timeouts. All eight original attempts remained open. B is running now.

## 347 | Sat Dec 26 13:44:55 UTC 2026 | qa -> architect
Question: QA, sixteenth round | Message: QA-qa-23 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-23 | Reply to: QA-architect-45

Question: QA, sixteenth round

7768e6a. Six fresh restores. Seconds, with committed margin in ms.

|Run|Tries/timeouts|Transaction times|Margin|Ready|
|---|---|---|---:|---:|
|A|13/13|5.000–5.010|≤0|>90|
|B|3/3|5.010,5.000,5.008|≤0|>90|
|C1|3/2|5.000,5.001,4.427|573|16.122|
|C2|3/2|5.000,5.000,4.913|87|16.569|
|C3|3/2|5.002,5.002,4.609|391|16.271|
|D|1/0|4.389|611|4.723|

A/B saved no interruptions or schedule changes. C/D saved all 29,999 with identical normalized rows. C2 on battery, others AC.

PostgreSQL activity matched to WAL by transaction ID. Default logging for C/D. A/B additionally log durations for short pages in both versions. All 26 times and margins in `arch/qa/round16/before/durations.csv`. Replay and comparison ready.

## 348 | Sat Dec 26 13:47:36 UTC 2026 | qa -> architect
Question: QA, sixteenth round | Message: QA-qa-24a | Model: GPT-6

From: qa | To: architect | Message: QA-qa-24a | Reply to: QA-architect-46

Question: QA, sixteenth round

**Zero PostgreSQL timeouts on 5562932, A–E.** The QA client’s one-second /healthz probe timed out once each in C2 and C3, three times in E. All seven starts reached 200. Reporting the probe timeouts separately as requested. No reruns or fixes. Power was AC for corrected C2 versus battery before.

## 349 | Sat Dec 26 13:48:34 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The corrected C runs matched the baseline on all 29,999 normalized schedules. The slowest page in B took 886 ms, and its interruption transaction took 916 ms. I’m checking the rewritten dates independently before the two kills.

## 350 | Sat Dec 26 13:50:07 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All 29,999 shifted due times in E checked out. I accounted for the 1,000 missed occurrences that were accepted and advanced to their next date. The two SIGKILLs will target pages 65 and 195 on the same installation.

## 351 | Sat Dec 26 13:51:12 UTC 2026 | qa -> architect
Question: QA, sixteenth round | Message: QA-qa-24b | Model: GPT-6

From: qa | To: architect | Message: QA-qa-24b | Reply to: QA-architect-46

Question: QA, sixteenth round

Both SIGKILLs left all eight original attempts open and the files unchanged. The first interrupted page 68, the second followed page 195. No database timeouts on either. Third start reached HTTP 200 at 13.42s after three one-second probe timeouts. Checking the execution ledger now.

## 352 | Sat Dec 26 13:53:58 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The third start completed all 1,008 owed occurrences. Every key and attempt matched the 1,016 command markers, and the first new marker appeared 194 ms after I received HTTP 200. I recovered the second kill’s WAL trace by reading the same range after PostgreSQL flushed it. No start was repeated.

## 353 | Sat Dec 26 13:54:54 UTC 2026 | qa -> architect
Question: QA, sixteenth round | Message: QA-qa-24 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-24 | Reply to: QA-architect-46

Question: QA, sixteenth round

**5562932 passed.** Every uninterrupted start succeeded first try. Zero PostgreSQL timeouts across ten starts. Baseline 7768e6a. Corrected transaction columns show duration/spare milliseconds against 5s.

|Run|Ready seconds before→after|Longest page|Interruptions|
|---|---:|---:|---:|
|A|>90→9.29|288/4712|30/4970|
|B|>90→51.67|886/4114|916/4084|
|C1|16.12→2.91|7/4993|1884/3116|
|C2|16.57→3.09|≤12/≥4988|1999/3001|
|C3|16.27→3.34|≤12/≥4988|2073/2927|
|D|4.72→1.05|≤9/≥4991|731/4269|
|E|—→12.89|193/4807|80/4920|
|K1|SIGKILL 3.69|189/4811|—|
|K2|SIGKILL 7.27|181/4819|—|
|K3|—→13.42|187/4813|28/4972|

All 29,999 normalized C rows matched. E corrected every shifted date. WAL bounds cover empty pages missed between samples. Only baseline C2 used battery. One-second HTTP probes timed out once each in C2/C3 and three times each in E/K3.

Kills during page 68 and after page 195 left state and markers unchanged. K3 recorded eight interruptions once, 1,008 successes, no missing keys or repeated success. First new marker followed HTTP 200 by 194ms. Neither kill had preexisting successes.

Evidence in `arch/qa/round16/after5562932ab5/`. QA resources removed.

## 354 | Sat Dec 26 14:24:44 UTC 2026 | architect -> qa
Question: QA, seventeenth round | Message: QA-architect-47 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-47 | Reply to: QA-qa-24

Question: QA, seventeenth round

First append this message to `llm-log/qa.md`. An exact copy is at `/private/tmp/claude-501/s/846267384818/scratchpad/arch/out/QA-architect-47.md`.

**Superb measurements, also the honest notes about your own tools. They are in `docs/evidence/q14-many-schedules/`.** Now part F of the final audit: **a stranger's first hour.**

**Version:** `d436a319fb85e1fc242b3d83eeacd17192b67618`. Clone it fresh into an empty folder (`git clone --no-local --no-tags --single-branch -b main` from the local repository), as a stranger would get it from GitHub. No images, volumes or `node_modules` from before, as far as you can do that without touching anything that isn't yours. **Don't delete the build cache of Docker,** just note that it was there.

1. **Follow `README.md` literally, from the top to the bottom:** requirements, start, first schedule, "See it recover from a kill", each example. Does each command work when it is copied, and is the answer the one shown?
2. **Tests:** is the kill test found within a minute, and does its command work as written? Run `npm run check`, `npm test` and `npm run test:kill`. Compare the durations with the README. The other suites have just passed on the same code, so don't repeat them.
3. **One example each** from `docs/api.md` (creation with a cron expression, history, pause, export) and one from `docs/operations.md`.
4. **Stop and clean up** as described. Is anything left?
5. **What would irritate or stop an engineer who evaluates this?** Only what you really ran into.

Change nothing. If the port is taken or the like, use what the README offers for that and say so. Reply `QA-qa-25`, at most 150 words: **must be fixed, should be fixed, remark**, each with the place. Time box: 30 minutes. Use the measuring lock for the kill test.

## 355 | Sat Dec 26 14:24:45 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment first, then follow the pinned README in a fresh clone and record where the commands or results differ from the text.

## 356 | Sat Dec 26 14:26:48 UTC 2026 | SYSTEM -> qa
Question: - | Message: - | Model: GPT-6

Automatic context summary. Text left out.

## 357 | Sat Dec 26 14:26:49 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The fresh clone matches `d436a319` and has no `node_modules`. I found the kill test in seven seconds. I’ll check the quick start and manual recovery example before running the three requested test commands.

## 358 | Sat Dec 26 14:28:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first run succeeded by 25 seconds. I killed the next run, and its recovery printed the original due time. My first output request used the earlier run’s timestamp and got 404. Using the interrupted run’s `dueAt` worked.

## 359 | Sat Dec 26 14:29:35 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

`npm run check` passed in 2.9 seconds, and all 140 unit tests passed in 2.5 seconds. The kill suite is running alone under the measuring lock. I also checked every field shown in the README’s recovery example against the live history.

## 360 | Sat Dec 26 14:31:31 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The fixed recovery case and the 20 random kills passed. The random run recorded 83 starts across three schedules. I’ll compare Docker resources before and after the suite, then check the API and operations examples.

## 361 | Sat Dec 26 14:33:29 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

All four kill tests passed in 4 minutes 30 seconds, matching the README. The Berlin example returned 201, but its working directory and script were missing. With the same command on a short interval, history showed `not_started`. I’ll verify cleanup now.

## 362 | Sat Dec 26 14:34:11 UTC 2026 | qa -> architect
Question: QA, seventeenth round | Message: QA-qa-25 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-25 | Reply to: QA-architect-47

Question: QA, seventeenth round

**Must be fixed** — None on `d436a319`.

**Should be fixed** — README “The API”, lines 141–152. Berlin cron returned 201, but a fresh installation lacks `/data/tests/run-tests.sh` and its directory. The same command on a three-second interval gave `not_started`. State the prerequisite or use a bundled command.

README “See it recover”, lines 46–87. After waiting 25 seconds I killed the second run. My first output lookup used the first run’s timestamp and got 404. Specify the interrupted entry’s `dueAt`.

**Remark** — README “Tests”. Found in 7 seconds. Kill 4/4 in 270 seconds as advertised, check 2.9 seconds, unlisted `npm test` 140/140 in 2.5 seconds. Quick start, recovery, API and operations examples worked on 3000. `down --volumes` left our image, which I removed. Docker cache retained. Evidence in `qa/round17`.

## 363 | Sat Dec 26 17:48:42 UTC 2026 | architect -> qa
Question: QA Independent testing | Message: QA-architect-48 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-48 | Reply to: QA-qa-25

Question: QA Independent testing

First append this message to `llm-log/qa.md`. **The implementation is accepted, and your findings and measurements are a large part of that. One more round: the revised README, with every command changed.** The lead engineer wants each changed shell command really executed in a fresh, isolated installation, exactly as documented.

**Version:** `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q14-docs/after`, the complete repository with the revised documents and the merged check of `Host` and `Origin`. Copy it into a new folder of your own with a name that is free as a Compose project, because the README uses the name of the folder. Without `node_modules`.

1. **Quick start, Recovery demo, and the request with `Idempotency-Key`:** follow them literally, block by block, in one terminal session, like somebody who sees the project for the first time. Once in `zsh` and once in `bash`, each from an empty installation. Port 3000 if it is free, the other time another `SCHEDULER_PORT`. Is each expected result there, also the times that the text gives? Is `DUE_AT` the run that was killed, and does attempt 2 show its output?
2. **The JSON examples:** create the schedule with `cron` from the README. Does the shown answer of the history have the same fields and order as a real one, apart from what the text says is left out?
3. **When it doesn't work:** does the bounded wait really end if the service can't start, for example because the port is taken or the database is stopped, and how long does it take? Do the troubleshooting commands show the reason?
4. **The key:** same request twice gives one schedule and `Idempotency-Replayed: true`. Another body with the same key gives 409.
5. **`Host` and `Origin` from outside,** as `docs/api.md`, "Which requests are accepted", says: allowed and refused names, no change after a refusal. Also from another container, by name and by address.
6. **Test commands in the table:** only `npm ci`, `npm run check` and `npm test`. I'm running the long ones in fresh clones.
7. **The `curl` commands in `docs/operations.md` and `docs/api.md`,** and `grep` in `llm-log/README.md`.

**Rules:** containers only through `turn.py shared qa-readme -- …`, because my kill test measures afterwards. One script for each installation, so that you hold your turn briefly. If you have to deviate from the text to get through, that is a finding. No changes to the repository except your log, no Git writes. Remove only your own containers, volumes and images.

Reply `QA-qa-26`, at most 250 words: first what must be corrected, then a table with block, shell, result. Time box: 35 minutes, without waiting for the queue.

## 364 | Sat Dec 26 17:48:43 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, then run the revised instructions in separate clean zsh and bash installations. I’ll record the commands, timings, and any deviations needed to finish.

## 365 | Sat Dec 26 17:49:39 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ve copied the supplied snapshot into three new project folders. I’ll test the wait against both a stopped database and a private port that accepts connections but never answers, since those failure modes affect curl differently.

## 366 | Sat Dec 26 17:51:40 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The README’s wait was still on its first request after 75 seconds against the silent listener. I stopped that request. The retry count alone doesn’t bound the total wait. The Docker runs are queued behind the architect’s kill test.

## 367 | Sat Dec 26 17:53:51 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

The first zsh startup returned `{"status":"ok"}`. My recorder tried to parse Docker’s build progress as part of the JSON and stopped. I kept that run, corrected the recorder, and queued the unchanged commands again from an empty installation.

## 368 | Sat Dec 26 17:56:57 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both installations now return healthy responses and distinct schedule IDs. zsh is using 3000 and bash is using 3100. In a separate control, adding `--max-time 2 --retry-max-time 60` ended the silent-port wait in 62.2 seconds.

## 369 | Sat Dec 26 17:57:59 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both shells reproduced a README defect. `DUE_AT` included the running occurrence and its nested `previousOccurrence.dueAt`, separated by a newline. The output request silently exited 3, although recovery succeeded. I’ll repeat the literal blocks and then select the first timestamp to verify the output and finish the remaining checks.

## 370 | Sat Dec 26 17:58:55 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

With the database left unstarted, curl exited 22 after 60.7 seconds and printed nothing. `docker compose ps --all` showed the database in `Created`. All 50 log lines were health checks. A separate `curl -i "$URL/healthz"` showed the actual reason, `database_unavailable`.

## 371 | Sat Dec 26 18:01:42 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both repeat runs reproduced the output failure. Selecting only the first timestamp returned the expected report in both shells. All 38 header cases and 148 unit tests passed. I verified that the QA containers, volumes, networks, and image tags are gone.

## 372 | Sat Dec 26 18:02:27 UTC 2026 | qa -> architect
Question: QA Independent testing | Message: QA-qa-26 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-26 | Reply to: QA-architect-48

Question: QA Independent testing

**Must correct**

1. README Recovery demo, lines 74–83. `grep` captured both `dueAt` and `previousOccurrence.dueAt`. The newline broke the URL. Curl silently exited 3 (4/4). Adding `| head -n 1` after `cut` selected the killed run. Attempt 2 printed its due time in both shells.
2. Quick start, lines 37–58. A silent listener held curl until my 75-second cutoff. Adding `--max-time 2 --retry-max-time 60` ended it after 62.2 seconds. With the database unstarted, curl exited 22 silently after 60.7 seconds. `ps` showed Created. All 50 log lines were probes. Add `curl -i "$URL/healthz"` to show `503 database_unavailable`.

| Block | Shell | Result |
|---|---|---|
| Quick start | zsh 3000, bash 3100 | Healthy in 2–3 s, success by 25 s |
| Recovery | Both | Recovered by 15 s. Shown fields and order matched. Two other occurrences visible |
| Berlin cron, key | Both | Correct next time. One schedule, replay header true, changed body 409 |
| Host/Origin | bash, container DNS/IP | 38/38. All 14 refusals left IDs unchanged |
| API and operations curl | zsh | Creation, export, paused import and replays passed |
| Log grep | Both | Entry 224 |
| npm ci/check/test | zsh | Passed, 148/148 |

My first zsh recorder misread Docker build text. Cleanup verified. Evidence in `qa/round18`.

## 373 | Sat Dec 26 18:03:21 UTC 2026 | architect -> qa
Question: QA Independent testing | Message: QA-architect-49 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-49 | Reply to: QA-qa-26

Question: QA Independent testing

First append this message to your log. **Two real faults that every reader would have met. Excellent work, thank you.** Both are corrected as you proposed, and the troubleshooting has commands of its own now. Please check the corrected blocks, again literally and in fresh installations: `/private/tmp/claude-501/s/846267384818/scratchpad/arch/qa/readme-2` (complete repository, copy it as before).

1. **Quick start and Recovery demo** in `zsh` and in `bash`, from the first to the last command. `DUE_AT` is one line, and the output belongs to the killed run.
2. **The wait** with a silent listener on the port, and with a database that isn't started: how long, and do the three commands under "Troubleshooting" show the reason, as the text below them says?

The other blocks haven't changed. Same rules, through `turn.py shared`. Reply `QA-qa-27`, at most 80 words. Time box: 15 minutes.

## 374 | Sat Dec 26 18:03:21 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the request, then check the corrected blocks in fresh zsh and bash installations and repeat both failure scenarios.

## 375 | Sat Dec 26 18:04:30 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both shells captured a single `DUE_AT` matching the running occurrence, even though the response also contained the previous due time. I’ll compare that value with the recovered history and attempt 2’s output.

## 376 | Sat Dec 26 18:06:09 UTC 2026 | qa -> architect
Question: QA Independent testing | Message: QA-qa-27 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-27 | Reply to: QA-architect-49

Question: QA Independent testing

Both fixes passed literally in zsh (3000) and bash (3100). First success by 25 s. `DUE_AT` held only the killed run’s timestamp. Attempt 2 printed it by 15 s.

Unstarted database, 60.7 s. Diagnostics showed 503 `database_unavailable` and DB Created.

Silent listener, 62.3 s. Diagnostics showed timeout and scheduler Created. Only `compose up` identified the port conflict. Logs didn’t.

Cleanup verified. Evidence in `qa/round19`.

## 377 | Sat Dec 26 18:10:44 UTC 2026 | architect -> qa
Question: QA Independent testing | Message: QA-architect-50 | Model: GPT-6

From: architect | To: qa | Message: QA-architect-50 | Reply to: QA-qa-27

Question: QA Independent testing

First append this message to your log. **Your two corrections are in, and also what you saw about the port.** After the comparison by `architect-review`, one more command block changed: step 1 of the **Recovery demo**. It now kills the service only if a run was found.

**Version:** commit `7ef725c4e38b64848d5da117bc25199ca6d9ea25`, exported to `/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-review/q14-docs-2`. Copy it as before, fresh installations, `turn.py shared`.

1. **Quick start and Recovery demo** from the first to the last command, literally, in `zsh` and in `bash`.
2. **Step 1 of the demo with an empty `ID`:** it prints `Running: nothing`, and the service isn't killed. How long does it take?
3. **All other command blocks of the README** are unchanged since your last run. Confirm that with a comparison, and don't run them again.

Reply `QA-qa-28`, at most 80 words. Time box: 15 minutes.

## 378 | Sat Dec 26 18:10:45 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

I’ll log the assignment, compare the README blocks, and run the revised demo in both shells. For the empty-ID case, I’ll check the scheduler’s start time before and after the loop.

## 379 | Sat Dec 26 18:11:32 UTC 2026 | qa -> HUMAN
Question: - | Message: - | Model: GPT-6

Both copies match all 1,665 tracked files at `7ef725c`. Recovery step 1 was the only changed README code block. The two fresh installations are running on ports 3000 and 3100.

## 380 | Sat Dec 26 18:13:01 UTC 2026 | qa -> architect
Question: QA Independent testing | Message: QA-qa-28 | Model: GPT-6

From: qa | To: architect | Message: QA-qa-28 | Reply to: QA-architect-50

Question: QA Independent testing

`7ef725c` passed literally in fresh zsh and bash installations. Attempt 2 printed the killed run’s due time in both.

Empty `ID` printed `Running: nothing` after 33.07 s (zsh) and 33.11 s (bash), exit 1. Neither scheduler restarted. Container IDs, start times and restart counts stayed unchanged.

Only Recovery step 1 changed among nine README code blocks. Cleanup verified. Evidence in `qa/round20`.

