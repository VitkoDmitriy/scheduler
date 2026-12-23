# Q02 evidence: what survives when the service is killed

**Question.** After the service is killed, can we be certain that everything an attempt started is gone before a new attempt starts?

**Hypothesis.** Yes, if the service's death ends its container. Linux kills every process in a PID namespace when the namespace's process 1 ends ([pid_namespaces(7)](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html)), and a restarted container gets a new namespace.

**Setup.** Docker Engine 29.6.2 on arm64, Compose v5.3.1, Node.js 24.24.0. A stand-in service starts one command. The command starts a helper in its own session, detached from the command and the service, that writes a line every 0.1 s.

**Run it** (about 15 seconds): `python3 docs/evidence/q02-overlap-boundaries/run.py "$(mktemp -d)" my-prefix`

| Case | Observed |
|---|---|
| Service is process 1, killed from outside | Container stops, helper gone |
| Service is process 1, `kill -9 1` from inside | Ignored; the service keeps running |
| `docker run --init`, only the service is killed | Container stops, helper gone |
| A shell loop is process 1 and restarts the service | **Helper keeps running next to the new command** |
| `docker compose up --force-recreate` during a run | Old helper gone before the new command starts |
| Five commands that each leave a background process | Without `--init` 5 unreaped processes stay, with `--init` none |

The service can check its own position at startup: it is process 1, or its parent is process 1 and named `docker-init` or `tini`. A stricter version also requires that no other process exists.

| Setup | Position only | Stricter |
|---|---|---|
| Service is process 1; `--init` | runs | runs |
| Shell loop; `--init` with a shell loop; `--pid host` | refuses | refuses |
| `--init` with a shell loop that launches the service through a short-lived process | **runs** | refuses |

A file lock held in one container is visible in a second one if it is on a Docker volume. **On a folder shared from macOS it is not, and nothing reports an error.**

While the service is alive, a helper left by an ended command does not disappear by itself. Killing every process that carries the attempt's marker in its environment removed a plain helper. **A helper that had cleared its environment survived**, but the service still saw one process it could not account for.

**Conclusion.** The hypothesis holds. After a crash, no code has to track or hunt processes as long as nothing inside the container can restart the service on its own. The unreaped processes matter for Q07: Node.js as process 1 does not clean up after such commands.

**Limitations.** Not covered: work a command starts outside the container (another container, a remote job, a query already sent to a database), and a second service container on the same database. The brief excludes several instances. One run per case.

**Impact.** Supports promise 5 in Q02 and its boundaries. Cleaning up while the service is alive is input for Q07.

**Ran by:** `architect`. **Reproduced by:** `architect-audit` all cases with the same results. Afterwards only the naming of a temporary volume changed.
