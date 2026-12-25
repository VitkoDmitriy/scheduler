# Q10 v2: history, output, how long both are kept

1. **History stays as long as the database exists,** also after a deletion: every occurrence, every attempt, every skipped range. Nothing is removed automatically.
2. **Per attempt, each as its own fact:** kind (first, retry, recovery), start, end, duration, exit code or signal, time limit and whether it was reached, outcome and reason. Unknown stays unknown: an interrupted attempt has no end, and SIGKILL alone does not prove a time limit.
3. **Per occurrence:** due time, key, acceptance, outcome, next retry with its time. **Per gap:** first, last, count or "still counting", rule and known circumstances. The service does not record when it was up.
4. **Output:** the last 8 KiB each of stdout and stderr, as raw bytes in PostgreSQL, saved in the same transaction as the result. Marked if something was cut off, or if the stream had not ended.
5. **Kept for the latest 100 ended attempts of a schedule.** All output beyond that is removed in the transaction that adds the new one, and shown as "no longer kept".
6. **An interrupted attempt has no output,** and the API says "not available", never "empty".
7. **End of output:** after `exit`, the service waits for the end of both streams, **at most 100 ms,** then closes its end of them and saves. What is saved is fixed at that moment, also if saving has to be repeated. The clean-up starts at `exit` as before and also ends the processes that keep a stream open. **This changes Q07 slightly:** it says that such processes do not delay saving at all. Reason: the last line of an error message is the most useful one, and without the wait it was missing in 0 to 83 % of the runs, depending on timing. With it, never, and the longest wait was 8 ms.

**Main weakness:** 9.3 GiB a year for one schedule that runs every second. An hourly one needs 2.8 MiB. **Simplest alternative:** keep all output too, or save at `exit` without waiting.
