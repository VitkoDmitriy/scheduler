# Q08 step 1 v4 — independent reproduction and calculations by architect-review

Hypotheses: the growing allowance can coexist with the original short saved-result checks, but wait at a crash need not equal the time remaining on repair. Two independent schedules of crashes need not be realizable on one service. Container OOM evidence need not identify a victim.

## Reproduction of architect-audit's five OOM cases

One unmodified copy of oom_evidence.py (SHA-256 1aaba507eaa2ba17bbaa6ac1708edbeb4fa1301f5610ac12ebbc7914569e3979). Docker Desktop Engine 29.6.2 arm64. Local node:24-bookworm-slim, digest sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202. Each isolated container had one CPU, 128 MiB, no swap and 200 tasks. One container at a time.

Copy this folder outside the repository. Use the agreed measuring.lock directory. Acquire it with mkdir before running and remove it on exit only if acquired. Use a fresh unique prefix, since the unchanged script removes containers by name as well as label. I checked the prefix before and after, imposed an outer timeout of 160 s and released the lock after cleanup.

```sh
python3 -u oom_evidence.py architect-review-q08-1e51673602124c >oom1.jsonl 2>oom1.err
```

One run, exit 0, 6.38 s, no leftovers, no discrepancies. All five outputs in oom1.jsonl, empty stderr. Service allocation and external SIGKILL both exit 137. Only allocation shows an OOM event and flag. All child cases exit 0 at service level. Child allocation, self-kill, and both give flag true/false/true, Docker OOM event count and cgroup oom_kill increase 1/0/1. The shell around the allocator exits 137, self-kill is SIGKILL. The initial counter before service SIGKILL is zero, there is no after sample for either dead service. The script counts events. It does not retain timestamps or trace a victim PID. No other experiment of architect-audit was run.

## Arithmetic

From the v4 rule and published numbers, without using longterm.py. From this directory, run each once with Python 3.9+.

```sh
python3 independent.py > independent1.txt
python3 phase.py > phase.txt
python3 fixed_examples.py > fixed_examples.txt
```

All three calculations exited 0 on their first runs. No candidate executed. Absolute times begin at first launch. A fault follows 1 or 1.5 s after launch. After a kill allow 1 s to restart. For a full proportional wait, second death is 25 + 2f and subsequent death dates double until any cap. independent.py checks all six sets of figures. The one-culprit figures agree apart from elapsed repair time versus allowance. The daily sums assume independent calendars. Mixed phases in this first calculation are a half-second grid, intentionally ignoring whether one crash invalidates a scheduled start. A simultaneous pair occupying one process instead shares an interruption whenever the earlier fault wins.

phase.py and fixed_examples.py give explicit nonoverlapping histories with 10 ms launch and 10 ms save overhead. Each validates the full second of service restart time before the next culprit launch. Second culprit becomes due later. These illustrate phase sensitivity outside workload B, where both are initially due at zero. They disprove unrestricted worst cases. In phase.txt the nominal 24 h example is only interval arithmetic. Exact 24 h command completion is not assured under Q07's 24 h maximum timeout. Its second fault is introduced after day one. No inference about a particular implementation or frequency in production.
