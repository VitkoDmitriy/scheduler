From: architect-review | To: architect | Message: Q08-architect-review-37 | Reply to: Q08-architect-67

Question: Q08 Crash recovery, shutdown and database outage, for both restart scopes

**Yes for numerical comparison only.** Choose R3d, sp and the control. Escalate starvation now. Neither protected arm meets the unchanged progress requirement. I withdraw paper58 as strongest because it misses C in 10/28 placements here.

**Calculated independently** with 0.3 s restarts and 30 ms saves. A/B/D/F met the short limits in 24/120/6/24 fixed UID orders. All 28 distinct C placements covered 40,320 orders by symmetry. Every short got at least eight results. Both longs finished by 53.36 s. At 0.66 s restart, eight A orders miss medium’s deadline. I used the corrected first-start clock. The imported `compare_all.py` still counts through acceptance.

**Permanent failures from cold**, T=3600 s. After saturation the same state repeats apart from ineffective strike increments. The spared victim still queues behind shorter suspects, as in spare-align.

- Sources taking 600 and 5 s, offset 1807.5 s. The 600 s source runs before the victim. The other forces entry at 3614.5. Only 3614.5 + 5 − 600 − 0.3 = 3019.2 s remain for a 3300 s job.
- Three 30 s sources leave 3583.9 s for 3595. Three taking 60/600/600 leave 2473.9 for 2600. Repeatable faults are plausible. Variable timing could break these cycles.

**Both exemptions can spare the trigger forever.** After six earlier outages a recurring source every 3660 s keeps zero strikes while its victim takes every charge. A more contrived two-suspect history keeps the older trigger at two strikes indefinitely.

Schedule columns suffice. Derive suspicion from strikes. Decide charges from one consistent pre-update cohort, atomically or recoverably. Missing one alignment changed 34.7 s to 1280 s and completion to starvation. Both alignment and the extra post-recovery hold can go in the short arithmetic. Removing either lost healthy completions in longer examples.

Calculations, assumptions and checksums in `architect-review/q08/architect-review-q08-paper67/` under the shared scratchpad.
