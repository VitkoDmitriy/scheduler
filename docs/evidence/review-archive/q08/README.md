# Q08 · How do repeated restarts affect useful work and the tests that measure it?

Architect-review, 24–25 December 2026 UTC. Research status — preliminary, not approved.

Python 3.9.6 and Docker Desktop on arm64 for live work. The individual guides distinguish offline calculations from measurements. The chronology runs from feasibility to the first database checker and a paper proposal. Several older checks were rejected. Their failures and intervening fixes explain the changes.

Follow the [repository restoration instructions](../README.md) before using the experiment guides. Dates, conclusions and reproducibility limits apply to the versions named there.

* [Can a Q07 command still interrupt healthy work?](feasibility/README.md) Log 96, 100.
* [What do repair delays and memory events prove?](repair/README.md) Log 98.
* [Can the initial A and E tests reject a defective scheduler?](first-check/README.md) Log 102.
* [Do the separated A and E checks cover the proposed limits?](judge/README.md) Log 104.
* [Can successive first attempts prevent a longer job from completing?](recurring/README.md) Log 106.
* [Did the corrected A and E checks close the earlier gaps?](verify-v7/README.md) Log 108.
* [Does the calendar keep advancing across restarts?](calendar/README.md) Log 110.
* [Can the F checker stop early or miss work?](verify-f/README.md) Log 112.
* [Which B triggers and end-of-run cases should be recognised?](histories/README.md) Log 114.
* [Do all six scenarios follow the revised counting rules?](verify-all/README.md) Log 116.
* [Which single changes should alter a verdict?](mutations/README.md) Log 118.
* [Why can a short schedule miss its seventh result?](capacity/README.md) Log 120.
* [Does the corrected checker match physical starts and complete histories?](second/README.md) Log 122.
* [Does a fast restart guarantee six results?](limit-v2/README.md) Log 124.
* [Can acceptance precede a save in the C model?](limit-v3/README.md) Log 126.
* [Are the two simulated seed batches independent?](limit-v4/README.md) Log 128.
* [Does matching a timeline prevent false verdicts and figure errors?](third/README.md) Log 130.
* [How should the last outside-only checker judge these examples?](controls/README.md) Log 132.
* [How sensitive is the combined C threshold to timing?](counts/README.md) Log 132.
* [Is the outside-only checker ready to freeze?](fourth/README.md) Log 134.
* [Can a database record establish order, and how sensitive is C to paired delays?](order/README.md) Log 136.
* [Does a commit timestamp establish acknowledgement before launch?](commit/README.md) Log 138, 140.
* [Which rules and database assumptions require a control?](cases/README.md) Log 142.
* [What independent dispositions were expected before the first database checker?](design/README.md) Log 144.
* [Can visible transactions or transfer of ownership alone establish complete durable evidence?](clocks/README.md) Log 144.
* [Does the flush witness survive a kill and is the recording complete?](durability/README.md) Log 146.
* [Can the first database checker be frozen?](verify-first/README.md) Log 148.
* [Can prevention and scheduled recovery coexist without identifying a culprit?](paper/README.md) Log 150.
