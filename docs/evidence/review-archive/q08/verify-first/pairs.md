# Six paired measurements

Each arm used a fresh service and database without other live measurements. on means record. Order alternates. Times in ms. Restart is the median of the lower and upper endpoints from Docker death to the first HTTP success, including measured clock uncertainty. H uses the rounded outage interval in the harness. Delay is median first physical S minus due among first launches in the stated window. Extra counts repeated S for the same schedule and due. API counts distinct matches seen by the fixed cutoff and retained after restart. For the per-schedule C 40 s rule see below. The final columns include settlement and the verification restart.

| Arm | Kills | Restart | H | Delay | Extra | Seen | Final extra | Final skips | Final saved |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| PA on | 4 | 199.3–202.6 | 196.7 | 43 | 9 | 42 | 12 | 26 | 62 |
| PA off | 4 | 203.2–206.9 | 202.5 | 45 | 9 | 42 | 12 | 26 | 62 |
| PB on | 7 | 204.4–207.1 | 200.1 | 35.5 | 13 | 54 | 15 | 50 | 62 |
| PB off | 7 | 197.9–201.6 | 193.8 | 40.5 | 13 | 54 | 15 | 50 | 62 |
| PC on | 7 | 196.5–200.3 | 194.3 | 6196.0 | 14 | 58 | 14 | 92 | 58 |
| PC off | 7 | 196.3–199.9 | 195.8 | 6215.0 | 14 | 58 | 14 | 92 | 58 |
| PD on | 3 | 208.1–211.9 | 204.7 | 43.5 | 4 | 42 | 6 | 0 | 43 |
| PD off | 3 | 191.6–195.6 | 187.1 | 39.5 | 4 | 42 | 6 | 0 | 43 |
| PE1 on | 2 | 457.7–461.1 | 454.8 | 40.0 | 5 | 28 | 6 | 0 | 30 |
| PE1 off | 2 | 442.0–445.5 | 440.2 | 46.5 | 5 | 28 | 5 | 0 | 31 |
| PF on | 4 | 194.5–199.5 | 191.1 | 48.0 | 7 | 45 | 10 | 14 | 61 |
| PF off | 4 | 193.7–197.8 | 192.3 | 50.5 | 7 | 45 | 11 | 14 | 60 |

Both C arms, short1 through short6 by second 40, had 7,7,7,7,7,7 with no further matching command exit by that cutoff. Each long had a saved result before 59. This is corroboration through public evidence, not an independent WAL measurement without the record. Every API success used has a matching E and retained key. No observed saved result disappeared. Early cutoffs use receipt plus the upper clock bound. The extra count after the verification restart in E and F is timing-dependent. One pair per workload cannot establish measurement neutrality or the probability of a change.

## Differences by schedule

Each line shows the schedule and differing field, then values only with and only without the record. List elements are due offsets in ms. Scalar fields show both counts.

- PC short1 skip_ms ([6000, 12000, 21000, 36000], [3000, 9000, 18000, 33000])
- PC short1 api_saved_ms ([3000, 9000, 18000, 33000], [6000, 12000, 21000, 36000])
- PC short1 early_observed_ms ([3000, 9000, 18000, 33000], [6000, 12000, 21000, 36000])
- PC short2 skip_ms ([9000, 18000, 24000, 33000], [12000, 21000, 27000, 36000])
- PC short2 api_saved_ms ([12000, 21000, 27000, 36000], [9000, 18000, 24000, 33000])
- PC short2 early_observed_ms ([12000, 21000, 27000, 36000], [9000, 18000, 24000, 33000])
- PC short4 skip_ms ([9000, 18000, 24000, 33000], [12000, 21000, 27000, 36000])
- PC short4 api_saved_ms ([12000, 21000, 27000, 36000], [9000, 18000, 24000, 33000])
- PC short4 early_observed_ms ([12000, 21000, 27000, 36000], [9000, 18000, 24000, 33000])
- PC short6 skip_ms ([6000, 12000, 21000, 36000], [3000, 9000, 18000, 33000])
- PC short6 api_saved_ms ([3000, 9000, 18000, 33000], [6000, 12000, 21000, 36000])
- PC short6 early_observed_ms ([3000, 9000, 18000, 33000], [6000, 12000, 21000, 36000])
- PE1 fast api_saved_ms ([], [42000])
- PE1 fast additional [1, 0]
- PF fast api_saved_ms ([78000], [])
- PF fast additional [0, 1]

## Trigger order in B

- record 1327.87 ledger [(33, 'culprit1'), (34, 'culprit2')] reported culprit1
- record 4776.17 ledger [(3025, 'culprit2')] reported culprit2
- record 7217.31 ledger [(6007, 'culprit1')] reported culprit1
- record 20847.29 ledger [(19060, 'culprit2')] reported culprit2
- record 23288.67 ledger [(22020, 'culprit1')] reported culprit1
- record 45765.02 ledger [(44028, 'culprit2')] reported culprit2
- record 48251.59 ledger [(47008, 'culprit1')] reported culprit1
- no-record 1261.09 ledger [(31, 'culprit1'), (29, 'culprit2')] reported culprit1
- no-record 4829.39 ledger [(3020, 'culprit2')] reported culprit2
- no-record 7320.53 ledger [(6048, 'culprit1')] reported culprit1
- no-record 20823.31 ledger [(19045, 'culprit2')] reported culprit2
- no-record 23325.62 ledger [(22043, 'culprit1')] reported culprit1
- no-record 45843.06 ledger [(44060, 'culprit2')] reported culprit2
- no-record 48282.75 ledger [(47040, 'culprit1')] reported culprit1
