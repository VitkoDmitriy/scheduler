# Rejudging the table

reproduce139.py reads the case IDs, scenario, expected verdict, rule and reason from the independent cases.md. It does not execute verify_all.py, which overwrites review_benign.json. The frozen check runs once per input using the supplied review. rejudge.tsv puts output next to those expectations and all139/ keeps every emitted reason. The 110 live recordings and 29 constructed cases produced 31 passes, 87 failures and 17 inconclusives as specified, plus M01, M03, M06 and G02 with the expected unresolved messages. The four remain with architect. I have not accepted any pending message.

I compared the INTENDED groups with the case descriptions and output. I see no inverted expectation in the mapping. The matching test only checks for at least one allowed rule name. It does not establish the exact schedule, due, reason, numbers or intended threshold. For example K06 also names the actual saved success that was repeated. R02 and X26 say save within five seconds but print the prior start wait and its limit. These are presentation notes, not a changed failure. E04 actually names the repeated 409. The assignment of labels does not overcome errors in histories, message approval or the underlying check.

Four important test notes are reproducible with boundaries.py. They concern controlled inputs, separate from live checker defects.

* X16 uses 27.164 minus 1.523037 minus 0.2513, 0.1937 and 0.1977, about 24.9983 before accounting for timestamp granularity and clock bounds. It is not exactly 25. X16 and X25 both retain triggers on due 4 at 5.2278 and due 20 at 23.7722 despite no such command starts.
* X25 uses S at 28.922 on due 28, first result commit at 3.551 and first possible subsequent due at 4. The actual check subtracts max(28, previous save), so sees only 0.922. Even taking 3.551 directly and subtracting the two reported outages gives 24.9796, not 24.99. This does not isolate eligibility.
* X19 moves the fourth death to 45.2768 but leaves the trigger at 44.3011 before S 44.477.
* X26 retains the final restart at 84.2555 and another death at 84.7312 even though the edited commit is at 85.011. This breaks the intended observation order. A connection can finish a COMMIT after client death, but then the claimed preserved read and settlement sequence needs its own proof.

Fix the controlled evidence only by agreement with both reviewers. Preserve first-pass inputs. The automatic message policy is separately rejected in findings.md. Context includes which event, state, and timing made the reason true, even if the text exactly matches a common message. Review of these cases is independent of the messages in my withheld set.
