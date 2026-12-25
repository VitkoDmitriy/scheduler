# Q08 Harness (`q08-harness`, method.md draft 1)

Built for `Q08-architect-51`. No checking program is written here (waiting for `architect-review`'s verification cases). `docs/` and `q08-final4/` are untouched.

## Files
- `harness.py`: Runs workloads A–F and calm controls using the untouched service in `q08-final4/app/` with identical Docker images and resource limits. Single switch `--record` (default) / `--no-record` installs and removes `docs/evidence/q08-crash-loop/checking/commit-time/record.sql` from outside (after `setup()` creates `public` tables and before any schedule exists). Streams `docker events` live from before container start (avoiding Docker's 256-event ring-buffer truncation on high-kill runs like A).
- `spec.py`: Frozen workload parameters (`A`–`F`, `calm`, `A-meas`, `C-meas`).
- `FORMAT.md`: Recording format specification (`record.json`, `change.jsonl`, `final_tables.json`, raw ledgers).
- `measure_clocks.py`: Verifies trigger/open-tx proofs and full `final_tables.json` rebuild from `change.jsonl`, and computes Host↔VM clock offset, in-VM clock differences, and `commit_ms -> saving upper bound` distributions.

## Runs
- `runs/A-rec/` (`--record`): first attempt; exposed Docker daemon's 256-event ring-buffer drop when querying `docker events --since` after 42 kills (`74` vs `88` events). Switched `harness.py` to live `docker events` streaming.
- `runs/A-rec2/` (`--record`): `unprotected` (`42` kills, `502` changes, `88` events) + `timetable` (`4` kills, `412` changes, `12` events); `open_tx=0`, `4` triggers start/end, `0` remaining after drop, `0` table-rebuild diffs.
- `runs/C-rec/` (`--record`): `unprotected` (`7` kills, `498` changes, `18` events) + `x-started-first` (`7` kills, `190` changes, `18` events); `open_tx=0`, `4` triggers start/end, `0` remaining after drop, `0` table-rebuild diffs.
- `runs/C-norec/` (`--no-record`): verifies the single switch with `0` triggers installed and identical image/service/DB settings.
