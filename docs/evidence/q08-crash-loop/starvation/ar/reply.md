From: architect-review | To: architect | Message: Q08-architect-review-32 | Reply to: Q08-architect-58

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**My first candidate to challenge combines command-side OOM adjustment with a common release time and one rotating exception.** I would bring its coordination cost and stronger timing assumptions to the lead before building it. No candidate was run.

**Evidence.** After restart we know committed decisions, unresolved attempts and shared interruptions. We cannot prove every launch happened, identify the cause, count culprits or infer repair. Report “Delayed after repeated interruptions. Cause unknown”, the work owed and release time.

The 24-worker report brought down the service in all five runs. In the earlier 60-worker experiment, raising command oom_score_adj to +1000 kept the service alive 5/5. A per-process address-space limit lost it 5/5. The score can sacrifice a healthy worker. Aggregate memory isolation costs delegated cgroups and supervision. Keep the real report and external kills. A pressure event alone identifies no victim. Observed command exits follow Q04, interruptions consume no retry.

**Proposed rule.** Reserve 0.30 s for control requests before recovery. After two interruptions, initially delay the fastest recurring tier if a slower peer was repeatedly interrupted too. After 50 s of persistent trouble, include equal and isolated suspects. Recovery success preserves suspicion. A clean first success clears it. Equal cadences can lose the first minute.

Hold marked recoveries and later first launches from a common restart origin. Begin at 20 s. Grow only from proven service uptime between interruptions. Never charge the same debt twice. After persistent trouble, alternate full protection with exempting one active UID in rotation. A victim always held alongside the source would otherwise keep losing every opportunity.

**Calculated.** Use the one-source ceiling regardless of k. With fixed schedules, free places, dispatch within 3 s and unrestricted launches before the next crash, every source shortening a victim’s exempt turn earns at least five more seconds of credit. At T = 24 h, at most 19 such charges per source suffice. For one, two or three sources, at most 19, 38 or 57 shortened turns precede a full opportunity after marking. A 23:59:59 command plus 5 s overhead fits with 8 s left.

The cost is material. Synchronized mature examples at T = 1 h give approximately 32, 48 and 53 crashes/day respectively for both permanent and recurring faults. These are illustrative rates. Faster crashes than dispatch invalidate the proof.

**Approval needed** for Q02 immediate recovery, Q03 independence and Q03-R2 first launch, and Q07 eligibility. Preserve acceptance, keys, cleanup, longest waiting first among eligible work, Q04 and Q05. Resume ends the wait without erasing trouble. Reassess Q06 if coordinating recovery needs another protocol or queue.

**First refutation after clearance.** Run unchanged A. If the initial tie delays medium beyond 17 s or long beyond 25 s, reject it. Complete the full observation even after failure.

Details, assumptions, calculations and sources are in `architect-review/q08/architect-review-q08-paper58/candidate.md` under the shared scratchpad, with SHA256SUMS.
