# Size and scope

The 900 ceiling applies to all nonblank lines of decision and comparison logic, including instrumentation, wherever located. I counted the scripts used for a run, with comments as in the published convention. I included data reduction that decides which successes, commands, waits or times enter a rule. I excluded transport, unfiltered acquisition, storage of raw facts, retries of setup, scenario generation, general processes/containers, historical test orchestration and reporting duplicates. Reproduce with python3 recount.py. The first worksheet included three sampler lines in the historical duration-free arm after the sampler was removed. See size-count-draft.txt and the corrected size-count.txt. No frozen file changed.

## Current decision

**941 lines.** The core has 666 Python and 97 SQL. The arithmetic of the published 126 harness lines checks out. I found a further 52, hence 178 in the harness. The remaining 606 nonblank harness lines, run_batches.py 79, verify_all.py 155 and build_u_and_x.py 538 are separate. verify_all scores the regression by expected labels, not candidate runs. The app is a fixture. The evaluation bundle does not ship that fixture, cases.py or the progress.md named by the manifest. The app and cases are available separately in the agreed cases directory. No separate limits.py is needed. The E confirmation constant still appears twice (COMMON and WORKLOADS), with the former unused. Values agree.

Additional harness lines, by purpose, matching size-count.txt

- 113–115 compute the two host/VM interval parameters. E and uptime can be indeterminate because of these numbers.
- 455–463 and 467 filter HTTP success and saved attempts, decide which request first proves completion for owes(), and choose the open dues checked against waits.
- 591–594 choose the timestamp for final readiness. First 200 at the root versus receipt of history changes the test.
- 82–94 and 385–389 infer which command owes work from S/E and time since last kill and supply a missing trigger. These directly determine the condition in owes().
- 504–513 start the E clock, register down attempts and bound retries. The manifest begins one line after the timed request.
- 547 and 551–553 select the fixed observation endpoint. 653 declares the schema checked. 788 and 799 select the process and convert the deaths that define interruption and restart.

Even taking the author's narrower 113 harness lines and adding only active debt (18), final readiness (4), host offsets (3) and first_with_recv (460–463, 4), I get 905. Thus the decision does not depend on counting all 52. The literal three-line JS sampler contains multiple statements on its lines. I counted physical lines without expanding those. No endorsement of further squeezing follows.

## Historical comparison

I copied the archived variants from q8reduce and independently called check_run on the 110 first live, 29 first constructed, 3 q08-check-2 canaries and the earlier two sets of 26 plus 13. These are the 207 in the original comparison. The separate three PA/PB/PF runs in run.tar.gz are not the three canaries. The cmp variants adapt the older outage representation for this comparison. See sizecmp.py, size/compare.tsv, size-run.txt and size/*-H05.out. All comparisons below use the older accounting basis, without reclassifying harness lines.

| Nominal size | What changed relative to 976 | Agreements / 207 |
|---|---|---|
| 883 | simpler order, implied API checks removed, old format support dropped from production of the size variant, simpler observation-end test | 206 |
| 892 | pair flips for unseen transactions restored | 206 |
| 854 | duration and clock step check removed, literal ordering retained | 207 |
| 788 | waiting and message logic also removed | 191 |

For 883 and 892 only H05 differs. The medium command due at 12 ends at 14065 ms, history says 13266. The long version's duplicate API rule asserts an absolute order despite zero clock samples. Its other rule leaves the step unknown. **Inconclusive** on the old trace. Removing the duplicate avoids an unproved failure. The duration-free variant reproducing that failure does not validate it. The supplied H05 and my fresh H05 have 296 samples each, errors −799 and −800 ms, with backward allowances under 1.66 and 1.41 ms. Both rightly fail. See evidence-audit.txt.

The nine purpose-built losses in the reduced scope are G02, G03, M02, M03, M04, M07, M08, M09, M11. Other changes are T08, two E canaries, first/S23, adapted/S01 and S02 and WaitWithoutPlaces. Removing duration also loses H03 as an automatic duration check even where a stale template still returns inconclusive. Removing a duplicate deadline test does not establish that the remaining loop observes every required fact. Pairwise flips are not a general enumeration of permissible serializations. The historical versions agree on expected controls without ruling out the concrete false passes listed separately.
