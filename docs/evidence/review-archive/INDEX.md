# Architect-review evidence index

Prepared 25 December 2026 UTC. [Restoration and environment](README.md) · [File map](CONTENTS.tsv) · [Historical checksum bases](CHECKS.tsv) · [Physical checksums](SHA256SUMS)

This archive covers the independent work from the Q08 criteria through the paper proposal and preliminary Q09–Q12 studies. Numbers reference entries in `llm-log/architect-review.md`. Earlier conclusions belong to their stated versions. The paper proposal and Q09–Q12 studies are **preliminary, not approved**.

The first Q08 positions and criterion reviews are already in log entries 88, 90, 92 and 94, with the incoming proposals and questions in 87, 89, 91 and 93. They have no separate experiment to copy. For later controlling texts use the corresponding versions under `docs/evidence/q08-crash-loop/` and the dated instructions in the log. The first independent live study is entry 96.

## Experiments

Origin paths are relative to the original scratchpad's `arch/architect-review/`. The feasibility README came from q08/README.md one level up. The five question directories contain navigation guides. Sizes below are stored bytes per experiment, including its guide. Shared top-level files and question guides are counted only in package totals. In the last column **repo** means exact matches in existing repository evidence, **reuse** means a file stored once elsewhere in this package, and **empty** means the map can recreate an empty stream. All are resolved by restore.py. There are no copied installations, caches or Docker volumes.

| Directory | Origin | Bytes | Log | What the evidence supports | Left out locally and why |
|---|---|---:|---|---|---|
| [q08/feasibility](q08/feasibility/README.md) | `q08/architect-review-q08-lab` | 47,974 | 96, 100 | Three exits followed memory pressure. The reporting schedule and its neighbour recovered. The observer cannot identify a victim from a signal alone. | 1 repo, 1 empty |
| [q08/repair](q08/repair/README.md) | `q08/architect-review-q08-v4` | 15,101 | 98 | Five classification controls and a calculation distinguish a delay at interruption from the wait remaining at repair. Attribution needs more evidence. | 1 repo, 1 empty |
| [q08/first-check](q08/first-check/README.md) | `q08/architect-review-q08-v6` | 41,871 | 102 | The four suites completed, yet the checks left eight gaps. A clean process exit did not establish correctness. | 4 repo, 6 empty |
| [q08/judge](q08/judge/README.md) | `q08/architect-review-q08-judge` | 61,640 | 104 | Thirteen negative histories exposed gaps. Two lost-response controls required remeasurement. | 26 repo, 1 reuse, 8 empty |
| [q08/recurring](q08/recurring/README.md) | `q08/architect-review-q08-recurring` | 41,125 | 106 | Immediate recovery and the wrong suspect both left the long job without a result at 24 s. The fixed timetable produced two. These are controls with known roles. | 2 repo, 4 empty |
| [q08/verify-v7](q08/verify-v7/README.md) | `q08/architect-review-q08-verify7` | 38,968 | 108 | The previous histories and five new challenges exposed remaining blind spots. A ceiling on waiting alone cannot establish a quiet window. | 37 repo, 1 reuse, 10 empty |
| [q08/calendar](q08/calendar/README.md) | `q08/architect-review-q08-criterion7` | 47,407 | 110 | The uptime calculation moved wall-clock releases. Nine F histories fix expectations before verification. | No further omissions |
| [q08/verify-f](q08/verify-f/README.md) | `q08/architect-review-q08-final7` | 72,906 | 112 | Two material gaps remained despite the recorded runs. A start alone did not establish settlement. | 40 repo, 10 reuse, 11 empty |
| [q08/histories](q08/histories/README.md) | `q08/architect-review-q08-criterion71` | 299,698 | 114 | Forty histories and an independent schedule calculation distinguish the owner of a timer from work interrupted alongside it. | 1 repo, 10 reuse |
| [q08/verify-all](q08/verify-all/README.md) | `q08/architect-review-q08-final71` | 114,037 | 116 | The forty forecasts matched after format adaptation. Additional histories prevented freezing the checker. | 44 repo, 42 reuse, 13 empty |
| [q08/mutations](q08/mutations/README.md) | `q08/architect-review-q08-mutations` | 407,473 | 118 | The generator defines 1,662 changes against independent observations. Aggregate limits need additional histories. | 13 repo, 61 reuse, 11 empty |
| [q08/capacity](q08/capacity/README.md) | `q08/architect-review-q08-capacity` | 255,718 | 120 | One of twelve runs lost a turn for two schedules. Recovery ordering near a new due time matters. These observations do not establish a floor. | 11 repo, 16 reuse, 10 empty |
| [q08/second](q08/second/README.md) | `q08/architect-review-q08-final2` | 428,915 | 122 | A missing recovery start could pass. The verdict and figure discrepancies prevented freezing this version. | 53 repo, 63 reuse, 24 empty · ‘install.log’, ‘q8a14.md’, ‘work.txt’ (see exclusions) |
| [q08/limit-v2](q08/limit-v2/README.md) | `q08/architect-review-q08-floor-v2` | 9,796 | 124 | Constructed timing traces yield five even within the proposed cutoff. A sample minimum is insufficient. | 2 reuse |
| [q08/limit-v3](q08/limit-v3/README.md) | `q08/architect-review-q08-floor-v3` | 2,675 | 126 | The seed-zero trace exposes acceptance before the preceding save. It does not estimate a rejection rate. | 2 repo |
| [q08/limit-v4](q08/limit-v4/README.md) | `q08/architect-review-q08-floor-v4` | 4,652 | 128 | The smaller batch repeats a prefix. The original frequencies overcounted those seeds. | 1 repo |
| [q08/third](q08/third/README.md) | `q08/architect-review-q08-final3` | 1,467,541 | 130 | Of 254 new histories, 52 bad examples passed and nine good ones failed. Three other histories had wrong figures. | 243 repo, 92 reuse, 27 empty · ‘install.log’, ‘q8a17.md’, ‘work.txt’ (see exclusions) |
| [q08/controls](q08/controls/README.md) | `q08/architect-review-q08-final4` | 550,361 | 132 | The 76 predictions predate the evaluation. They establish the independent expectations used in entry 134. | 5 reuse |
| [q08/counts](q08/counts/README.md) | `q08/architect-review-q08-counts42` | 225,472 | 132 | Ten fresh runs and a rejected order provide a comparison. The initial uniform timing model understates paired losses. | 28 repo, 12 empty · ‘install.log’, ‘work.txt’ (see exclusions) |
| [q08/fourth](q08/fourth/README.md) | `q08/architect-review-q08-verify43` | 766,902 | 134 | Six serious errors remained even though the real runs had correct verdicts and figures. The design was retired. | 428 repo, 186 reuse, 36 empty · ‘install.log’, ‘work.txt’ (see exclusions) |
| [q08/order](q08/order/README.md) | `q08/architect-review-q08-verify45` | 229,233 | 136 | A trigger timestamp cannot prove commit order. The 35-run calibration supports a timing sensitivity estimate only. | No further omissions |
| [q08/commit](q08/commit/README.md) | `q08/architect-review-q08-verify47` | 264,551 | 138, 140 | Both correct controls had zero violations. All 61 early admissions and all 76 premature starts were detected. A client acknowledgement remains unobservable. | 13 repo, 3 reuse · ‘reply.md’ (see exclusions) |
| [q08/cases](q08/cases/README.md) | `q08/architect-review-q08-cases` | 298,659 | 142 | The 139-case specification maps past defects to expected observations. Snapshot order alone can misclassify legal writes. Fixture smoke tests do not establish full coverage. | 9 repo, 2 reuse · ‘reply.md’ (see exclusions) |
| [q08/design](q08/design/README.md) | `q08/architect-review-q08-offline53` | 7,598 | 144 | The 26 predictions in design.tsv fix the first evaluation baseline. They are inputs and contain no measured outcome. | No further omissions |
| [q08/clocks](q08/clocks/README.md) | `q08/architect-review-q08-verify53` | 160,869 | 144 | The probe separated visibility from flushing and exposed a startup rights problem. The clock and C observations are workload-specific. | 14 repo, 7 reuse · ‘reply.md’ (see exclusions) |
| [q08/durability](q08/durability/README.md) | `q08/architect-review-q08-verify55` | 22,260 | 146 | The reproduced probe lost no proven row. A pre-existing temporary relation escaped creation monitoring, requiring clean initial sessions. | 6 repo, 1 reuse · ‘reply.md’ (see exclusions) |
| [q08/verify-first](q08/verify-first/README.md) | `q08/architect-review-q08-verify57` | 3,918,829 | 148 | The independent cases, review of 139 cases and paired runs found blocking issues. The first verdicts and separate adaptations remain available. | 1410 repo, 235 reuse, 252 empty · ‘reply.md’ (see exclusions) |
| [q08/paper](q08/paper/README.md) | `q08/architect-review-q08-paper58` | 33,975 | 150 | The proposal combines command-side OOM adjustment with a common release and a rotating exception. Its timing and coordination assumptions need validation. | ‘reply.md’ (see exclusions) |
| [q09/dst](q09/dst/README.md) | `q09/architect-review-q09-pre` | 38,177 | 152 | Zone-derived expectations support a restricted Croner dialect. The match check limits what can be assumed about membership. | 1 empty · ‘reply.md’ (see exclusions) |
| [q10/output](q10/output/README.md) | `q10/architect-review-q10-pre` | 58,705 | 154 | The probes support bounded tails and starting persistence and cleanup at command exit. The final bytes may still be incomplete. | ‘reply.md’ (see exclusions) |
| [q10/growth](q10/growth/README.md) | `q10/architect-review-q10-growth` | 44,009 | 158 | The PostgreSQL measurements separate history growth from output. Limiting finished occurrences can erase evidence. Projected annual sizes depend on workload. | ‘reply.md’ (see exclusions) |
| [q11/create](q11/create/README.md) | `q11/architect-review-q11-pre` | 7,820 | 160 | The proposed operation token separates retransmission from an intentional copy. The storage and retry contract remains a design choice. | ‘reply.md’ (see exclusions) |
| [q12/import](q12/import/README.md) | `q12/architect-review-q12-pre` | 7,109 | 156 | A fresh paused schedule avoids sharing keys with the source. It cannot transfer ongoing work by itself. | ‘reply.md’ (see exclusions) |

## Exclusions and provenance

* Reply copies already appear in the review log. q8a14.md and q8a17.md were peer summaries, superseded here by independent findings and the recordings themselves. Ordinary install logs and disposable work.txt path markers carry no measured results. The few bound by checksums remain as noted below.
* The first database check uses 1,054 previously archived input files from `docs/evidence/q08-crash-loop/research/db-log-program/1-first`. The three archives are live.tar.gz, live-norec.tar.gz and ux.tar.gz. Other exact matches, including copies inside earlier verification rounds, also point to a single repository or package source. A repeated byte sequence can point to an earlier identical file under another name. The original names and checksum lists define provenance.
* The 33 experiment folders map to 6,256 original paths. Another 119 repository references supply surrounding inputs, including Q07 sources, the pre-prefix commit replay, C comparisons and the B trigger examples. The source column of CONTENTS.tsv is the authoritative list. A standalone export without the repository cannot restore all of these paths.
* All 51 original checksum lists were checked at their original bases. All 5,839 entries matched, including 834 installation entries intentionally omitted here. The other 5,005 entries resolve in the archive and repository. Reinstallation may differ in generated installation metadata. No experiment was repeated or result recomputed.
* Credential and personal-data review found only synthetic PostgreSQL passwords (`x` and a per-run disposable value), test identifiers and the permitted username in file paths. No real credentials, private keys, email addresses or additional personal data were identified.

## Files over 1,000,000 bytes

The first table counts actual files in this package. The second identifies every larger logical input before compression, including previously repeated paths. Sizes in the index use decimal bytes.

| Stored file | Bytes | Why retain it |
|---|---:|---|
| `CONTENTS.tsv` | 1,407,901 | Restores exact paths, digests and modes without storing repeated data or copying peer archives. |
| `q08/verify-first/adapted.tar.gz` | 1,117,912 | Full format adaptations and observations from the first evaluation, needed to distinguish an input translation problem from an incorrect verdict. |

| Logical file in the restored experiment | Bytes | Why retain it |
|---|---:|---|
| `q08/mutations/frozen/bases.json` | 1,193,325 | Original positive inputs for the controlled single changes. Identical at `q08/mutations/first/bases.json`, `q08/second/predictions/bases.json`, `q08/third/predictions/bases.json`. |
| `q08/second/mutations.jsonl` | 2,163,803 | First complete results for the 1,662 changes, including disagreement evidence. |
| `q08/third/mutations.jsonl` | 5,277,244 | Results with the rebuilt timeline and comparison figures, which must be distinguishable from the previous round. |
| `q08/controls/sealed.jsonl` | 3,552,740 | 76 original predictions and recordings from entry 132 for verifying entry 134, before adaptation. Identical at `q08/fourth/sealed/sealed.jsonl`. |

## Borderline inclusions

These small historical receipts and intermediate outputs may be redundant for rerunning the final calculations. Each either belongs to a verified original checksum list or distinguishes an earlier stage of a recorded investigation. They are not extra runs. Paths here use the experiment directory plus the logical filename. Failed controls and superseded models that explain a decision are retained as substantive evidence.

| File | Reason |
|---|---|
| `q08/capacity/work.txt` | Path receipt bound by the original capacity manifest. Replace the working copy when reproducing. |
| `q09/dst/install.txt` | Short install receipt bound by the Q09 checksum list. |
| `q08/capacity/bounds-interim.txt` | Initial timing calculation before the later bounds. Part of the original manifest. |
| `q08/capacity/bounds-interim2.txt` | Second intermediate bound in the same historical manifest. |
| `q08/verify-first/early.json` | Early acquisition snapshot, covered by the first verification manifest. |
| `q08/verify-first/early.tsv` | Text companion to the early snapshot in the same manifest. |
| `q08/verify-first/first3.json` | Three-pair acquisition snapshot in the first verification manifest. |
| `q08/verify-first/first3.tsv` | Text companion to the three-pair snapshot in that manifest. |
| `q08/third/interim-F.txt` | Interim F comparison before the complete live results. |
| `q08/third/intermediate.txt` | Intermediate check from the rebuilt comparison before the combined report. |
| `q08/fourth/interim.txt` | Progress record before the complete fourth comparison. |
| `q08/commit/shift.txt` | Initial calibration without the dependency envelope. The later run added the envelope. |
| `q08/clocks/original-wrapper.py` | Reproduces the import error after successful measurements. |
| `q08/clocks/partial-c-read.txt` | Documents the original sign-parsing error, superseded by c-final.txt. |
| `q08/verify-first/reframe-original.py` | Retains the first adaptation procedure before the follow-up reading. |

## Limits of reconstruction

Use the [root instructions](README.md) for fixed paths, old dependency layouts and the 35-run table. The exact independent 35-row external version is missing. Its columns and the underlying sample survive, and the current 38-row source supports the later review. The initial ephemeral machine state, exact timing, installed dependency trees and transient identifiers cannot be recreated from source alone. No claim of fresh experimental reproduction is made here.
