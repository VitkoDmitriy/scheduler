# Preserved research for Q08, step 1

Work behind the acceptance criteria and the ways of checking them: replaced programs, failed verification rounds and raw recordings. It was copied from temporary directories on 2026-12-25, unchanged. Nothing was run again for this. The conclusions are in [the evidence for Q08](../README.md) and [the checking method](../checking/README.md).

| Directory | What it is | Built and run by |
|---|---|---|
| `old-program/1-first` to `4-last` | The first way of checking, from outside only, in four versions. It failed independent verification repeatedly and was given up (`llm-log/architect.md`, entry 394) | `architect-audit` |
| `c-limit-repro` | Reproduction of the scenario C experiments that led to the combined rule | `architect-audit` |
| `log-approach-first`, `log-approach` | First experiment with the database log. The first run used a harness that was corrected afterwards | `architect` |
| `log-approach-repro` | Reproduction of it, with an additional run | `architect-audit` |
| `harness-draft1` | Harness for the first draft of the new method | `architect-audit` |
| `db-log-program/1-first` | First program based on the database log, with 110 live and 29 built cases. Failed verification in `Q08-architect-review-31` | `architect-audit` |
| `db-log-program/2-976-lines` | The corrected version that did not fit the limit of 850 lines | `architect-audit` |
| `db-log-program/3-shortened` | The starting point for the final version, shortened by `architect` ([how](../checking/size/correction/README.md)) | `architect`, `architect-audit` |
| `db-log-program/4-final` | The final version with 941 lines and its 116 live runs. **Used for figures only** (entry 488) | `architect-audit` |
| `final-evaluation` | The evaluation that decided this, with the 24 sealed cases in `sealed-cases` and the first results before anyone read the program | `architect-review` |
| [`mechanism`](mechanism/README.md) | Step 2: calculations of all three agents about protecting healthy schedules. Nothing measured | All three |

## Using it

- Recordings are packed as `NAME.tar.gz`. Unpack them next to the program: `tar -xzf live.tar.gz`. Checksum lists that name files inside need this first. Every packed file was compared with its original.
- Judging a recording needs only Python 3, for example `python3 -B check.py live/PA`. No Docker, no network.
- New recordings need Docker, the images `node:24-bookworm-slim` and `postgres:17-alpine`, and `npm ci` in the `app` directory.
- Scripts and recordings contain absolute paths of the original temporary directory. They were left as they are, because checksums depend on them. For new recordings, set `CASES_DIR` in `harness.py` to the directory with the test service. Scripts that use `measuring.lock` need any existing parent directory for it.
- The database password in the scripts is `x`. It belongs to throwaway containers.

## Files over 1 MB

| File | Size | Why it is kept |
|---|---:|---|
| `db-log-program/1-first/live.tar.gz` | 4.8 MB | Recordings of 110 live runs. Every statement about the first version and the size comparison depends on them |
| `db-log-program/1-first/ux.tar.gz` | 1.1 MB | The 29 built cases, among them the four damaged ones that were rebuilt later |
| `db-log-program/4-final/live.tar.gz` | 5.3 MB | The 110 recordings of the final version. The figures of the unprotected control come from here |
| `db-log-program/4-final/ux.tar.gz` | 1.2 MB | The built cases of the final version |
| `final-evaluation/runs.tar.gz` | 2.4 MB | Fresh runs, sealed cases and counterexamples. 3,132 files that are the same elsewhere are left out and listed with their checksum and place in `omitted.tsv` |
