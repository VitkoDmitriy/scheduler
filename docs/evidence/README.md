# Evidence

**You don't have to read this to understand the service.** [DESIGN.md](../../DESIGN.md) has the result, and each [decision](../decisions/) links to its own evidence. This folder is for whoever doubts a claim or wants to repeat an experiment.

| Folder | Question |
|---|---|
| [q02-crash-prevention](q02-crash-prevention/README.md) | Q02: can a command take the service down, and can that be prevented? |
| [q02-kill-moments](q02-kill-moments/README.md) | Q02: what each guarantee does when the service is killed |
| [q02-launch-failures](q02-launch-failures/README.md) | Q02: when a command cannot be started |
| [q02-overlap-boundaries](q02-overlap-boundaries/README.md) | Q02: what survives when the service is killed |
| [q02-recovery-limits](q02-recovery-limits/README.md) | Q02: what a crashing command costs everyone else |
| [q03-late-recovery](q03-late-recovery/README.md) | Q03 and Q02-R1: do healthy schedules make progress next to a crashing command? |
| [q03-missed-work](q03-missed-work/README.md) | Q03: which due times run after downtime or a long command |
| [q03-skip-records](q03-skip-records/README.md) | Q03: how to record skipped due times |
| [q04-commit-in-doubt](q04-commit-in-doubt/README.md) | Q04: a COMMIT is in doubt |
| [q04-retries](q04-retries/README.md) | Q04: retries after a failed command |
| [q05-pause-delete](q05-pause-delete/README.md) | Q05: pause, resume and delete with work in flight |
| [q06-engines](q06-engines/README.md) | Q06: existing engines and our own under the same failures |
| [q07-boundaries](q07-boundaries/README.md) | Q07 evidence, second part: boundaries, places and limits |
| [q07-commands](q07-commands/README.md) | Q07: running commands and cleaning up after them |
| [q07-places](q07-places/README.md) | Q07 evidence, third part: waiting for a place, process limit, causes, and where the evidence of the kill test lives |
| [q08-crash-loop](q08-crash-loop/README.md) | Q08: how do healthy schedules survive a crash loop? |
| [q08-shutdown](q08-shutdown/README.md) | Q08-2: what did the service do before this decision? |
| [q09-cron](q09-cron/README.md) | Q09: which cron library, and what happens when the clocks change |
| [q10-output](q10-output/README.md) | Q10: is the last line of an error message still missing when a command has ended? |
| [q11-trust-boundaries](q11-trust-boundaries/README.md) | Q11: what can reach the API and the database? |
| [q13-failure-checks](q13-failure-checks/README.md) | Q13: failure checks on paper, the runs on GitHub, and [the chaos mode with the faults found](q13-failure-checks/chaos.md) |
| [q14-many-schedules](q14-many-schedules/README.md) | Q14: can the service recover the largest possible number of schedules at its start? |
| [q15-finding-work](q15-finding-work/README.md) | Q15: what does it cost to look for due work every 200 ms? |

Most of the files belong to one question: how healthy schedules survive a crash loop (`q08-crash-loop`). All measured runs are kept there, also the failed ones.

**Work of others:** older commits contain a small compiled program with parts of the GNU C Library, in one archive. [Notice, license, and how to get its source](q08-crash-loop/measured/results/memory/glibc-notice/README.md).

**Background,** kept so that nothing is hidden. Few decisions refer to it: [preliminary research](preliminary/README.md), [raw output of the first experiments](raw-output/README.md), and [the reviewers' own programs and results](review-archive/README.md).
