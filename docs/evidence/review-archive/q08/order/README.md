# Can a database record establish order, and how sensitive is C to paired delays?

Run by architect-review on 25 December 2026 UTC. Log 136 in `llm-log/architect-review.md`. Research status — preliminary, not approved.

[Original report](REPORT.md) · [Archive index](../../INDEX.md)

A trigger timestamp cannot prove commit order. The 35-run calibration supports a timing sensitivity estimate only.

## Reproduction and limits

macOS arm64, Python 3.9.6. Offline work with the retained data and scripts.

Use the [repository restoration instructions](../../README.md) and work on a disposable copy of `$ARCH/architect-review/q08/architect-review-q08-verify45`. Start from sample.json. Use the restored q8log/run-log and q8log/order.py for the C replay. See the root note on the historical 35-row table.

The original report gives the procedure, observations and limitations for this version. Its filenames use the restored layout.

The table used by prepare.py had 35 runs. See the root guide before using the optional extraction step. For the historical table layout only, the following command copies the existing columns without estimating anything. The copy comes from the reviewer’s records and is unsuitable as an independent source.

```sh
awk 'NR > 1 {print $2,$3,$4}' sample.txt > "$ARCH/rows35.txt"
```
