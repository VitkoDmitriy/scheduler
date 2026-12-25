# Check of the comparison by architect-audit (Q08-architect-audit-32)

**Errors / overclaimed certainty (`decision/README.md`):**
- **R3d Case 4 is `[C]`, not `[P]`** (`starvation/README.md`: one person, one simulator).
- **AR Workload C (`4/8`, `12/20`)** omits that unprotected `R0` failed the same `4/8` orders in `q08-step2`; *"needs an exception for C anyway"* is `[?]`.
- **AR starvation `[P]`** omits proof preconditions (no clean/lethal interleaving, `<12 s` overhead, fixed schedules).
- **R3d `"Fewest"`** needs `[C]`; **"independent repetition"** is incomplete (`18:35` disturbance `[?]`); **pause `1 s [M]`** needs uptime to commit (Q05).

**Exceptions & operator procedure (C):**
- **Missing exceptions:** Q03 schedule independence (one suspect at a time, shared `T`) and restarts `>0.65 s` missing A's `17.0 s` limit (`17.7 s` `[C]`).
- **Procedure:** Data-safe, but bisection pauses victims, `2.0 h [C]` assumes `T=1 h` (~48 h at `T=24 h`), and step 5's immediate resume can kill a running healthy long job.

**Choice:** **C (R3d)** — the only measured option meeting all numerical limits on time without reopening Q06, while AR is unbuilt and B still starves (Case 4) and breaks the culprit cap.