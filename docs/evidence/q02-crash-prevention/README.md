# Q02 evidence: can a command take the service down, and can that be prevented?

**Question.** Commands run in the same container as the service. Which commands can take it down, and can that become an ordinary command failure?

**Setup.** Docker Engine 29.6.2 on arm64, kernel 6.12.76, cgroup v2, Node.js 24.24.0. Containers limited to 200 MB without swap and 400 processes. A stand-in service runs a small healthy command and a bad one, and reports after 7 s that it is alive. Each case runs 5 times.

**Run it** (about 40 seconds, up to 10 containers at once, 2 GB in total): `python3 docs/evidence/q02-crash-prevention/run.py "$(mktemp -d)" my-prefix`

| Bad command | Measure | Service |
|---|---|---|
| One process takes 600 MB | none | survived 5/5, command ends with 137 |
| | OOM score raised | survived 5/5, command ends with 137 |
| | `ulimit -v` 150 MB | survived 5/5, command ends with 1 |
| 60 processes take 6 MB each | none | **down 5/5** |
| | OOM score raised | survived 5/5 |
| | `ulimit -v` 150 MB | **down 5/5**, the limit counts per process |
| SIGTERM to the service, which is process 1 | none | **down 5/5**, a clean stop |
| | commands run as another user | survived 5/5, signal refused |
| SIGKILL to the service, which is process 1 | none | survived 5/5, the kernel ignores it |
| SIGKILL to the service under `docker run --init` | none | **down 5/5** |
| | commands run as another user | survived 5/5, signal refused |

The OOM score is raised by the command's own shell, `echo 1000 > /proc/self/oom_score_adj`. This needs no privilege, and child processes inherit it. The healthy command succeeded in every run in which the service survived.

**Conclusion.** Both causes can be turned into command failures cheaply.

**Limitations.** A mitigation, not a guarantee. The kernel chooses a victim by size, so a large healthy command can be killed instead of a greedy small one; that did not happen here because the healthy command was tiny. In some runs with the raised score the bad command was still running when the case ended, so this shows that the service survives, not that the command always fails. In others it ended with 0 although its child processes had been killed: a script that only waits for its children can hide that. Memory used by the service itself, a full disk and faults in our own code were not tested. Running commands as another user requires the service to start as root.

**Impact.** Supports leaving the recovery queue out of the core in Q02. Input for Q07.

**Ran by:** `architect`. **Reproduced by:** `architect-audit`, all 11 cases with the same 5/5 results.
