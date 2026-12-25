# Independent verification of checker-first

Q08-architect-57, first pass, 25 December 2026. The result is **do not freeze**. A single consolidated correction is worth attempting after a complexity review. This is an experimental comparison, not approval of a new guarantee. There was no candidate run. Copies are preserved. This directory is outside the repository.

## Evidence index

* PLAN.md records the intended order and questions. The ten input files use the checksum list with SHA-256 9db8718e51f3a74ac4fd4f1b8de87118e97bf0e884f24f667b5257bc4eef6adc. The 1054 recorded inputs were verified against copies/checker-first-runs.sha256. checked.txt and post-checked.txt are the receipts. No files in the originals were changed.
* blind-notes.md, first.sha256, first-disposition.tsv and adaptation-diffs/ preserve first-pass and diagnostic outcomes separately. Intentions stayed sealed until the initial results were saved. The pre-existing sealed designs themselves were needed to prepare these inputs.
* intended.md, cases.md, rejudge.tsv and all139/ give the case-by-case evidence and reasons. boundaries.txt documents four controlled history limitations. The four open manual reviews belong to architect. No approval was substituted for those.
* findings.md gives severity, paths to real failures and inspection-only risks. targeted.tsv records every unsealed follow-up. The premature-interruption example has its own cause.txt. inventory.txt and message-context.txt cover setup and text review. No probe modifies the program.
* sizes.txt gives the audited nonblank ranges. Even if all comparison code and auto-review are classified as reporting, the attributed 720 lines exceed 650. With 28 comparison lines this is 748. Counting the 18 additional policy lines in verify_all.py (18–24, 159–168, 224) when using its automatic message approvals yields 766 and leaves 246 in that test/verifier file. Other sizes are in findings.md. Several of these ranges collect and select the decisive evidence rather than printing a decision. This is a functional count with a visible boundary, not the only conceivable partition.
* tolerances.md lists constants and assumptions. duration.md, dur.txt, enclosing.txt, duration/ and measured/ contain the new clock experiment, prior sample comparison and limitations. No clocks or host settings were changed.
* log.txt is the sequential measurement journal in UTC. Each measured/ directory contains the exact command, output, status and original evidence. run.py holds the shared lock per batch with cleanup in finally. Separate service/database per paired arm, no concurrent measurements. The additional controls use two shared batches and one isolated C run. No retry of any live run.
* pairs.md and completepairs.tsv compare arms. completepairs.json retains the actual due sets, per-schedule delay distributions, actual restart bounds and unmatched ends. early and first3 are partial rollups during acquisition. finalpairs.* and summary.txt also include the additional cases. Calls to checklive.py skipped previously judged cases and arms without a record.
* manifest.sha256 covers the evidence except itself and reply.md, which refers back to it. The independent additional sealed set is outside this evidence tree.

## Reproduction

Use Python 3, Node 24 and the PostgreSQL/Docker setup from the frozen harness. In a new scratch copy verify the checksums before any work. The harness imports limits.py absent from its original checksum list. My copy uses the unchanged limits.py from the audited source through PYTHONPATH. The absolute CASES_DIR compiled into the frozen harness expects cases.py and app/ at the independent fixtures path. The inputs here are cases.py and fixture-app/ including the exact dependencies. Restore those mappings in a disposable workspace if relocating, without changing the checked version.

To replay offline, run python3 -B frozen/check.py first/S01 and similarly for all 26 without a message file. For the table use python3 -B frozen/check.py copies/live/PA frozen/review_benign.json or the corresponding copies/ux directory. The other scripts use unique destination names and assume a clean copy. blind.py, blindrun.sh, reproduce139.py, reframe.py, settle.py and diffs.py preserve the stages. A fresh isolated live reproduction would run python3 -B -u run.py duration pairs extra with an empty measured directory, then checklive.py and metrics.py with a new output stem. Do not run those instructions over the original evidence.

## Review boundary

The draft still quotes 400 in §8. The later conditions-q08-6 replace this by 650, a review point. This discrepancy is a documentation note. The harness actually uses host times for outage starts as well as answers. Draft §5 says host times are used only for HTTP answers. The measured VM death should anchor the restart. No expected verdict was changed, no further program changes were made, and no automatic message classification here settles an outstanding independent review.

## Final live disposition

See runs.md for all process exits, no replacements, and every reason reported by the targeted controls. Every paired arm with instrumentation returned passed under the supplied auto-review. Every external comparison matched its own raw ledger on the checked keys, ends and identities. This does not clear the review and method defects above. The six targeted runs failed on the intended rules. C05 gave 7,7,7,6,6,6. F06 also violated the initial wait, T02 also exposed inconsistency, E04 also missed confirmation, and the R07 extra duration reason is analyzed separately. The new timing evidence applies before either duration bound is made stricter.
