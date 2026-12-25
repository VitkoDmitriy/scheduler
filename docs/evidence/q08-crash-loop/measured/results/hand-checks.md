# Every automatic "failed", examined by hand

- **B.r3d.4, "Message contradicts observed state":** the wait of culprit1 ended at 103.238 s. The answer was formed between 103.233 and 103.244 s, and the command started at 103.28 s. In this gap of about 40 ms the test service said "no place", its reason for everything it can't explain (`service.mjs:237`), with at most 1 of 8 places taken. A false status for a moment, not a problem of the protection. Both candidates share this code. The real service must not have such a fallback (S2, S3).
- **A.sp.4, the same message:** the same cause. Wait ended at 48.013 s, started at 48.05 s.
- **A.sp.4, "Saved in time":** real. `medium`, due at 0, saved 18.496 to 18.522 s later, the limit is 17.0.
- **F.r3d.3 and E-pause-lost.r3d.3, no recording:** inconclusive. A deadlock in PostgreSQL between the preparation of the measurement (changing the owner of the tables) and the service, before the first command. Repeated in `live-repeat/` together with the other two cases of the batch.
- **E-pause-lost.r3d.1 and .2, "A known end of the wait is shown":** false alarm. A paused schedule has no end of its wait.
- **E-pause-lost.r3d.4 and .sp.3, "A known end of the wait is shown":** the same false alarm. Every violation is about `culprit`, and it was paused.
- **C.sp.1 (`long2`), C.sp.3 (`long2`), C.sp.4 (`long1`), "everyone gets a result":** real. The command file has starts without a single end, and the database has five interrupted attempts and no success. With `r3d` in the same rounds, both long schedules have a success.
- **B.sp.4, the two limits for the culprit:** real. `culprit2` started again 70.9 s after the crash instead of 40.2 s and saved its result only after 117.3 s, both beyond the limits.
- **`unprotected`, all failures in A, B and F:** as expected from the control. Healthy schedules save too late or too rarely.
