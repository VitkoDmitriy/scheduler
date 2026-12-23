# Q02 evidence: when a command cannot be started

**Question.** How do the ways in which a command fails to start look to a Node.js service, and which of them mean that nothing was executed?

**Setup.** Docker Engine 29.6.2 on arm64, Node.js 24.24.0. Commands run through `/bin/sh -c`. The container is limited to 60 processes and 256 open files.

**Run it** (about 5 seconds): `python3 docs/evidence/q02-launch-failures/run.py "$(mktemp -d)" my-prefix`

| Situation | Observed | Executed? |
|---|---|---|
| Program not found | shell ran, exit 127 | Yes, the shell |
| File not executable | shell ran, exit 126 | Yes, the shell |
| Process limit nearly reached | shell ran, could not start a program, exit 2 | Yes, the shell |
| Working directory missing | `ENOENT`, no process | No |
| Shell missing | `ENOENT`, no process | No |
| One environment value of 200 kB | `E2BIG` | No |
| Process limit reached | `EAGAIN`, no process | No |
| Open file limit reached | `EMFILE`, no process | No |

Once the process or file limit was no longer reached, the same command ran and ended with 0.

**Conclusion.** The service can tell "no process was created" from "a process ran and failed", and the error code separates permanent causes from shortages. It cannot tell a shell that failed for lack of processes from an ordinary failure.

**Limitations.** One run per person. A missing permission on the shell or directory was not tested. Running out of memory while creating a process (`ENOMEM`) was not produced. A missing working directory can also be temporary, for example a mount that is not ready; we treat it as permanent.

**Impact.** Supports the launch failure rules in Q02.

**Ran by:** `architect`. **Reproduced by:** `architect-audit`, same results.
