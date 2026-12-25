# Architect-review research archive

**What can another reviewer reproduce?** This package preserves observations, calculations, failed checks and original proposals by architect-review on 24–25 December 2026 UTC. See [the index](INDEX.md) for the scope of each item and its entry in `llm-log/architect-review.md`. These are dated observations. Preliminary proposals are **preliminary, not approved**. Later decisions can supersede the test rules quoted in the reports.

## Read or restore

Open the README in the experiment directory. An existing lab README is kept verbatim as REPORT.md, with a separate guide for relocation. All names in historical instructions refer to the restored layout, including those for nested files in archives. The guide, index, maps and restore helper are new. The historical contents retain their original bytes, even in failed attempts. Nothing was rerun when preparing this package.

From the repository root set `BUNDLE` to the directory containing this file. Use Python 3.9 or later and a checkout that includes the referenced evidence. The first two commands only read files. Restoration needs a new destination outside both trees and does not execute any experimental code.

```sh
REPO="$PWD"
(cd "$BUNDLE" && shasum -a 256 -c SHA256SUMS)
python3 -B "$BUNDLE/restore.py" "$REPO"
ARCH="$(mktemp -d)/arch"
python3 -B "$BUNDLE/restore.py" "$REPO" --restore "$ARCH"
export REPO ARCH
```

For each guide, use the indicated subdirectory under `$ARCH`. Treat this as a reference tree. Work on a further disposable copy, separating inputs from prior outputs as the original instructions describe. Some tools refuse existing outputs. Others overwrite them. Commands in REPORT.md are historical and must be run from the named working directory. Rerunning a failed version may deliberately yield a failure.

* [CONTENTS.tsv](CONTENTS.tsv) maps each logical path to byte count, SHA-256, executable flag and storage location. Paths beginning with `@/` are relative to the repository root. Other paths are relative to this package. A suffix after `!` names one member of an archive. A dash in the source column reconstructs an empty file, including empty error streams. The restore helper verifies every file and never extracts arbitrary archive paths. Keep the maps and the referenced repository evidence together.
* [CHECKS.tsv](CHECKS.tsv) gives the base for each prior checksum list and counts of direct, repository and installed matches. Checks were made on the original trees before packaging. The package root SHA256SUMS covers the new physical layout. Use prior manifests only in a restored tree at the proper stage. Missing installed trees in the portable copy are intentional.
* The lab's original README belongs in the parent of the lab. For its q07.sha256 use the restored q07-app folder or the repository's docs/evidence/q07-places/app. In the commit replay, source.sha256 predates prefix replacement. In a separate duplicate of copy/ overlay go.sh, log.events, log.out and result.txt from restored q8log2/. Use immutable.sha256 with the working copy. The package also resolves the four b-triggers.txt links adjacent to local criterion copies.

**One change by `architect`:** the final criterion v7.1 replaced the draft at its old path. The four entries for it in CONTENTS.tsv now point to the kept draft in `q08-crash-loop/research/drafts/`.

## Environment and relocation

The original machine ran macOS on arm64. Live Q08 measurements used Docker Desktop with engine 29.6.2 and Linux arm64 containers. Use the original reports, scripts, image references and recorded digests for each environment. Python 3.9.6 was the usual host interpreter. Docker timings, memory pressure, clocks, temporary identifiers and exact failure placement vary. Reproducing a method does not imply identical timings.

1. In disposable copies only, point the old scratch root `/private/tmp/claude-501/s/846267384818/scratchpad/arch` to the new ARCH. Update any path equality assertions consistently. Point absolute scheduler checkout references to REPO. Pass the agreed shared measuring.lock directory pathname to wrappers, including those deriving it from a parent. Keep the required prefix and use fresh names. Never use archived prefixes for cleanup on a shared host. Create a new work.txt as instructed where a wrapper expects it.
2. Use Node 24 with the included package.json and package-lock.json in each app or deps directory. Run `npm ci --ignore-scripts --no-audit --no-fund` there in the disposable tree. If a probe mounts a previously shared pg installation without its own manifest, install the cases/app pair in a separate directory and copy its node_modules beside the probe. That pair pins pg 8.23.1. This applies to the PostgreSQL probes under cases, clocks and durability. For commit use copy/app. For verify-first supply cases/app and set PYTHONPATH to the restored verify-first working directory containing limits.py. Keep the same relative locations for siblings.
3. Any future live reproduction needs the shared measurement lock, a fresh isolated working directory, explicit CPU, memory, process and swap limits, and the original cleanup restrictions. Do not nest acquisitions when a wrapper already obtains the lock. Some older controls are deliberately invalid. Read their reports before considering the results.
4. The order experiment has an independent 35-run sample.json and its original traces. Its optional prepare.py consistency assertion needs the old 35-row comparison table. The repository table later grew to 38. For a local consistency check only, columns 2–4 of the 35 data lines of sample.txt reproduce the required rows. That substitution cannot independently validate the old external table. Use the stored sample directly for the timing analysis. The separate clocks experiment uses its own later moments.txt. For archive extraction use only the listed cohort in paths.txt. Later captures would change the sample.
5. Cross-checks from older instruments, including q8log, q8log2, the C reproductions, the two clock arms and the first database check, resolve to the repository's docs/evidence/q08-crash-loop/research tree. The q8log replay here uses only the C recording. Full peer projects and raw recordings remain with their original custodian. Original private scratch directories and installed dependencies are unnecessary to read the preserved evidence.

For paper studies, read the dated assumptions and examples alongside DESIGN.md, GLOSSARY.md and the linked primary references. No executable service is implied. The archive distinguishes proposals from measurements and preserves the rejected steps needed to understand the conclusions.
