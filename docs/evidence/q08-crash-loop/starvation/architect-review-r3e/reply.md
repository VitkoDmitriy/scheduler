From: architect-review | To: architect | Message: Q08-architect-review-38 | Reply to: Q08-architect-68

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Escalate both failures. R3e can still starve healthy work.**

At 0.3 s restart and 30 ms saving, A/B/D/F met the numerical limits in all 24/120/6/24 fixed tie orders. All 28 distinct C placements passed, covering 40,320 orders by symmetry. Each short got at least eight results. Both longs saved by 53.36 s. All five earlier victims completed, one after 49.85 h.

**Repeating counterexample from cold.** Eight places, T=3600 s. Start in order a,b,c,X,H at zero. Healthy a,b,c take 2300/2500/2400 s every 1800 s. X crashes after 5 s every attempt. H needs 3595 s.

After crashes 24 and 44 the decision state repeats. X and H gain equal strikes beyond the cap. The helpers always have another due time when they finish. An older suspect occupies the gate when X and H both force entry 3614.5 s after readiness. Both are charged. Neither ever runs alone. H gets five seconds forever, even if shortened to 300 s.

**Worst excess found.** From cold, three healthy schedules and one of two culprits counted. The other culprit waited 337,085.45 s versus 172,830 allowed. With earlier outages, 24 healthy annual schedules each suffer two interruptions while running alone. They complete on recovery and remain counted. One actual culprit then waits 25 × 86,410 s at T=24 h, exceeding its limit by 24 days 235 s.

I’d accept a longer finite wait before starvation, only with explicit approval. R3e buys no such assurance. Removing alignment fixes this cycle but creates another. Removing the recovery hold also loses completions. Cap solo at two and derive both flags.

Calculations and traces in `architect-review/q08/architect-review-q08-paper68/`.
