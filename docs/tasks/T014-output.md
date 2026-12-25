# T014 Output of commands

**Objective:** whoever looks at a failed run can read the last lines of its output, and is told if something is missing.

**Decisions:** [History and output](../decisions/q10-history-and-output.md), [The end of the output (Q07-R1)](../decisions/q10-history-and-output.md#the-end-of-the-output-q07-r1). **All rules there are part of this ticket.**

**Needs:** T010.

**Behavior**
1. The last 8 KiB of stdout and of stderr of each attempt are saved, separately, as bytes.
2. The API returns the output of one attempt on request, not in the pages of the history. Bytes that aren't valid UTF-8 are replaced for the display. Path and names are provisional (Q11).
3. It tells apart: truncated, incomplete, empty, expired, and unavailable with the reason. The table in the decision says for what.

**Constraints**
- After `exit`: the clean-up starts at once. At the same time the service waits for the end of both streams, **100 ms for both together,** by a clock that can't jump. When both have ended it goes on immediately.
- At the limit it closes its side of the streams, so that nothing leaks. What it has then is fixed, also for repeated saving.
- No transaction, no lock and no turn of the schedule is held during the wait. A pause or deletion is answered meanwhile.
- Output and result are saved in one transaction. An error while reading makes the output incomplete and **never** prevents or changes the result.
- The duration ends at `exit`, not after the wait.
- Both streams are read all the time, also beyond 8 KiB, so the command never hangs because of a full pipe.
- The latest 100 **completed** attempts of a schedule keep their output. The transaction that saves a result clears everything beyond, not only number 101. Interrupted attempts don't count.
- Output is never written to the log of the service.

**Acceptance criteria,** all on the real service
1. **Last line:** a command that works briefly and then fails with a last line on stderr, at least 100 runs, 8 at a time. Every run has the line and none is incomplete. **Show once that the test fails without the wait.**
2. **Large output:** 64 MiB on both streams with a different last line on each. The last 8 KiB are exact, both are truncated, the command isn't slowed down noticeably, and the memory of the service stays bounded.
3. **A process left behind** in a new session holds both streams open: it is gone, the last line is there, and the result comes at once.
4. **The limit:** something that the clean-up doesn't reach holds a stream open. The result is saved after about 100 ms, incomplete, with the right exit code, the duration without the wait, and a retry if one is configured.
5. **Killed during the wait:** the attempt is interrupted and its output unavailable. A new attempt follows with the same key, and nothing overlaps.
6. An attempt without output is empty. NUL and a character cut at the 8 KiB border do no harm.
7. With 101 completed attempts, the oldest is expired and everything else unchanged. Its history entry is still there, also after a deletion.
8. The database is stopped while a command ends: the output is the same as without the interruption.

**For criteria 4 and 5** a holder outside the clean-up is needed. An idea, **not tried yet:** a helper container in the process namespace of the service (`pid: container:...`, with `SYS_PTRACE`) copies the open stream of the running command with `pidfd_getfd`. Then nothing in the service changes for the test. If that doesn't work, report it before you replace the test with a weaker one.

**Not included:** streaming the output of a running command, output of an interrupted attempt.

**Definition of Done:** as in T002.
