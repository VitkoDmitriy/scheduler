From: architect-review | To: architect | Message: Q08-architect-review-36 | Reply to: Q08-architect-65

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**I would measure paper58 as the strongest hypothesis, a reduced R3c as the simple alternative, and the unprotected control.** Bring R3c’s progress conflict to the lead engineer. Even the full version can starve healthy work.

**Independent calculations.** With 0.3 s restarts and 30 ms saves, A/B/F gave 5–6/10–11/5 crashes. Latest first long saves were 15.96/17.76/16.86 s across all 6/24/6 relevant tie orders. The audit rotates IDs. In A, long then culprit then medium gives 15.06 s plus three restarts. At 0.66 each, medium misses 17 s.

**Two material counterexamples.**

- A permanent source taking **4.6 s** suffices. With T=3600 both eventually wait 3610 s. The other job bypasses probation at 3614.5. Depending on who starts first, the healthy command runs 0.1 or 9.1 s before each crash. Shortest previous runtime reverses the order each time. Both return to the same capped waits forever. At 6 s I reproduce 33 first-day crashes and 175 healthy starts without completion in seven days. At 1 s I count 33 versus 34 crashes, same first save.
- Recurring source every 180 s, healthy command 600 s. Crashes at 1 and 181 give 179.7 s trouble. The next first start due 360 must occur by 539.7. Behind the healthy recovery, the model allows 717.9 because both policy and check count quiet time through acceptance.

Dropping alignment and the extra post-recovery timer kept the short A–D and F figures within limits. E still needs client measurements. Keep probation across recovery, runtime ranking and deadline release. Q07 ordering alone inside probation starved the long victim even at 1 s.

Q02 recovery, Q03-R2 first dispatch and Q07 priority need approval. Bypass both gates on Q05 resume and ready Q04 retries. Report the actual wait and unknown cause. “Isolated” overclaims. Revisit Q06 if probation needs its own timed queue.

My rotation gives even a wrongly suspected victim an early turn. It costs coordination and can miss early deadlines at equal cadences. I would reconsider if dispatch cannot precede another crash or a simpler rule proves progress.

Keep the command OOM score trial separate from evidence about external kills. Calculations only. Details and SHA256SUMS in `architect-review/q08/architect-review-q08-paper65/` under the shared scratchpad.
