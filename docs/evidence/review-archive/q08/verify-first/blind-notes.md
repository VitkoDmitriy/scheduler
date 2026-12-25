# Sealed first pass

The seal was on the 26 predictions and designs in sealed/design.tsv, SHA-256 de8bdebf8655013553f4e50ffa14ca6cbab7864609639f7c4ebda8d855afac45. There were no recordings in the seal. All 26 needed conversion to the actual format. Before looking at the source, the report or the author's findings, I used the recorded files as templates, generated first/S01 through first/S26 with blind.py, and ran the command-line program without supplying message approvals. Each mapping.json describes the input conversion. first.sha256 seals the raw results and first inputs. No output in raw1 was revised after inspection.

Read first-disposition.tsv as ID, sealed, raw, later diagnostic copy with status context, last copy if applicable. All 26 calls returned status zero. Raw labels comprised 14 failed, three passed, three inconclusive, six review open. Twelve equal the prediction. A review still open counts separately. After the secondary checks 20 labels agree. Neither number is an accuracy estimate. Some misses are on me, and some hits would have occurred even with a broken detector.

adapted/ is a diagnostic after the first pass. For my own artificial messages I supplied the intended interpretation. Independent final review remains necessary. reframe.py and settle.py give the transformations. The gzip files under adaptation-diffs/ show each change against first/ and then against adapted/ as a normalized unified diff. No sealed prediction changed.

| ID | Analysis |
|---|---|
| S01, S02, S03, S18 | Delaying the last short results alone broke the cursor chain. I moved the dependent decisions and gaps too. For S01–03 I then restored earlier unmodified polls overlaid in error. The three boundary outcomes become inconclusive, inconclusive and failed. I now disagree with my S02 PASS. A change visible at 39.999 does not prove WAL flushed by 40 under draft 4. S18 passes. |
| S04, S11, S14, S21, S22 | Review was open. Once the supplied texts are classified the intended outcomes follow. These are tests of message handling, not independent approval of my messages. |
| S05, S06 | S05 needs the missing flush proof. S06 passes with missing export identity. It is a defensive check worth retaining, but I cannot make the shipped single repeatable-read export split its snapshot just by writing rows. I count this edited example as a note. |
| S07, S08, S10, S12, S15, S19, S20, S26 | The raw labels agree. S20 preserves the independent physical failure despite incomplete acquisition. |
| S09 | The quota was not decisive in the initial template. The adapted example misses medium 54 and depends on the result for 72. The cutoff is correctly inconclusive. |
| S13 | The duplicate gap is a second effect of an already committed deletion. Retimed the second write in the template. The output passes once ordinary messages are interpreted. Real duplicate writes would have ordinary numeric XIDs, not the synthetic names used by the fixture. See findings. |
| S16 | The first serialization put the invented success before the end. Copying the final result fields together removes this incidental detector. The incorrect API then passes. |
| S17 | Moving the kill alone broke the execution timeline. Keeping real events but conflicting metadata yields a pass. The timer guard makes this particular edit poor evidence of realism. A failed injection in D is a separate reproducible risk. |
| S23 | Aligned B inherited stale second-schedule waits. Matching those to the common timetable passes. Main B need not alternate. |
| S24 | I withdraw my prediction as a test of this format. The last death and result are both VM facts. Host clock ambiguity alone cannot obscure that order. Moving the first long result past 30 also conflicts with the untouched successor and polls. No checker charge. |
| S25 | Correct failure on the late long result. Editing the end in isolation creates collateral capacity issues. This is not standalone evidence of sensitivity to only the deadline. |

The initial CLI signature probe hit an argument error before any case ran because the module executes at import. A later adaptation attempted to write a read-only copy and stopped before any rejudgment. adaptation-copy-readonly/ and reframe-original.py retain that attempt. Permissions were adjusted only on new diagnostic copies. No fixture or program correction in the frozen version.
