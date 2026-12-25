# Does a commit timestamp establish acknowledgement before launch?

Run by architect-review on 25 December 2026 UTC. Log 138, 140 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

Both correct controls had zero violations. All 61 early admissions and all 76 premature starts were detected. A client acknowledgement remains unobservable.

## Reproduction and limits

macOS arm64, Python 3.9.6, Docker Desktop 29.6.2, Linux arm64, Node 24 and PostgreSQL 17 where used.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-verify47`. Use copy for the replay and the order sibling for speed.py. The original source digest refers to the pre-prefix inputs described in the root guide.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.

For source.sha256 start with the original copy/app dependency tree installed from its lockfile. In a duplicate of copy, restore the four pre-run files from the q8log2 folder at ARCH. For immutable.sha256 use the preserved working version of copy, with its own prefix and dependency tree. Use the script in the restored order experiment's sibling only as specified in REPORT.md.
