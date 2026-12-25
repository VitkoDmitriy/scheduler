# Blind run, locked before inspection

I copied the design, the evaluator and recordings, verified the supplied digests, read only the data format, materialised the cases and ran the frozen CLI without any message classifications. The original design belongs to message 31. It remained read only. All original predictions, inputs and outputs remain in design.tsv, blind/ and initial/. blind.sha256 and firstpass.sha256 were made before inspecting the implementation or report. A missing fast poll near 12 s stopped the initial builder before J18. See before-build-error.py, build.err, build.txt. I kept J01–17 and resumed on a real poll at 43 s for J18, before running any verdict. No CLI case crashed. initial/run.tsv includes each launch time and the prediction, not the observed label. Use the VERDICT lines.

F = failed, P = passed, I = inconclusive, R = review open. R is never a pass. A dash means no second run. The two separate format projections update duplicated fields only. The script, changes and output are projections.py, projection-diff.txt and projection/. No verdict was overwritten. All comparisons below are mine. No change of an agreed expectation is proposed by fiat.

| ID | Sealed | First | Projected | Evidence or qualification |
|---|---|---|---|---|
| J01 | F | F | – | Post-success attempt insertion detected even without a start. |
| J02 | P | F | P | I left the old HTTP saved_attempts end in four polls of fast 56. Project the existing end from the synthetic history. |
| J03 | F | F | – | Orphan launch after verification and deletion confirmation. |
| J04 | P | R | – | No new row or start. The format cannot witness a SELECT-only repeat separately. |
| J05 | P | F | R | The synthetic command outcomes were consistent, but the HTTP awaiting lists for the two longs were still from PC. Project the pending rhythm. Seven for four, six for two, upper proof at 59. |
| J06 | F | F | – | short5 at five cannot borrow. |
| J07 | F | F | – | At most three sevens. |
| J08 | P | R | – | Observation order changed. No quota error. |
| J09 | F | F | – | Second culprit missed a recovery. I moved its poll times without aligning all held_until copies. Extra complaints about the wait do not prove a checker fault. |
| J10 | P | R | – | Concurrent late answers did not force a cross-schedule order. |
| J11 | F | F | – | Save missed five seconds. My timing also violates the cap, see below. |
| J12 | I | F | – | My construction makes the waiting limit conclusive. The save itself straddles five. |
| J13 | P | R | – | No false collision across schedules. |
| J14 | F | F | – | Earlier API end state contradicts database. |
| J15 | P | R | – | The first target is already covered at 39.9, despite a later higher target. “Not reached until 41” in my design is inconsistent if read literally. It is the original poll's apparent delay, not a second physical flush time. |
| J16 | F | F | – | Deleted accepted occurrence, multiple corroborating failures. |
| J17 | F | P | – | Only begun on an interrupted row changes. My old expectation covers the general API diff, now Q13. ID, due and retained result fields agree. |
| J18 | P | R | – | Delayed middle response compatible. |
| J19 | F | F | – | Old until contradicted current hold. |
| J20 | P | P | – | Gap in sequence with no released change. |
| J21 | I | I | – | No durable upper witness. |
| J22 | I | I | – | Confirmation inside the possible launch interval. |
| J23 | P | R | – | No additional death. A delayed request alone is not a second outage. |
| J24 | I | F | – | The measured backward VM step can invert commit vs S. Commit precedes actual S in one compatible order. The checker discards the matching attempt, then complains that the result has no end. |

Totals before projection F13 P2 I2 R7. With projection F11 P3 I2 R8. The two original errors are my stale projections. Only J02 and J05 are changed on copies. J11/J12 use run PF, T=20 s, k=1. My generator used the trouble duration without min(35, trouble). At 44.684–44.687 s eligible, both should fail overall as realised. I did not move the starts after seeing the results. The intended isolated J12 question is therefore unresolved by J12. X26 probes that save boundary separately.

J24 concerns the VM itself, unlike S24. In blind/J24, the fast commit at 12026.396 ms and medium S at 12027 can precede a −29 ms step and fast S at 11999. Independent adjacent wall−monotonic readings at 11825, 12047, 12299 and 12579 show the step down and back. There is no sample inside the critical few ms. Do not trust the extra descriptive field step_observation as evidence. The issue is supported by the recorded sample triples themselves. This is a constructed timing ambiguity, not a claim that a live control experienced that sequence.
