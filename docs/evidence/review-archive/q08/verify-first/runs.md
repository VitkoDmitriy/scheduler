## Run-by-run results

Every measurement batch including the clocks is listed. Each process exit status is separate from the checker outcome. Loss of a response, an HTTP failure or a failed check in an intentionally defective service is part of the recording. No runs retried.

| UTC start | Tag | Exit | Elapsed s | Outcome |
|---|---|---|---:|---|
| 11:00:11 | normal | 0 | 30.4 | duration 143 |
| 11:00:42 | loaded | 0 | 28.5 | duration 774 |
| 11:01:10 | PA-record | 0 | 95.3 | PA passed |
| 11:02:46 | PA-no-record | 0 | 94.9 | PA external only |
| 11:04:21 | PB-no-record | 0 | 90.9 | PB external only |
| 11:05:51 | PB-record | 0 | 91.2 | PB passed |
| 11:07:23 | PC-record | 0 | 72.7 | PC passed |
| 11:08:35 | PC-no-record | 0 | 72.8 | PC external only |
| 11:09:48 | PD-no-record | 0 | 71.9 | PD external only |
| 11:11:00 | PD-record | 0 | 72.2 | PD passed |
| 11:12:12 | PE1-record | 0 | 52.6 | PE1 passed |
| 11:13:05 | PE1-no-record | 0 | 53.1 | PE1 external only |
| 11:13:58 | PF-no-record | 0 | 89.3 | PF external only |
| 11:15:27 | PF-record | 0 | 89.2 | PF passed |
| 11:16:56 | R02-R07-F06 | 0 | 92.0 | F06 failed, R02 failed, R07 failed |
| 11:18:28 | T02-E04 | 0 | 71.7 | E04 failed, T02 failed |
| 11:19:40 | C05 | 0 | 73.5 | C05 failed |

## Reported reasons in the additional controls

### C05
    FAILED  | C: at least four short schedules with 7 |  | {'short1': (7, 7), 'short2': (7, 7), 'short3': (7, 7), 'short4': (6, 6), 'short5': (6, 6), 'short6': (6, 6)}
    VERDICT failed

### F06
    FAILED  | Culprit: next start in time | culprit | due 0.0, took 58.50..58.50, wait 25.00..25.00
    FAILED  | Culprit: was interrupted | culprit | 1 distinct dues, 1 kills
    VERDICT failed

### R02
    FAILED  | Culprit: saved 5 s after the start | culprit | due 0.0, took 14.97..14.98, wait 42.25..42.27
    VERDICT failed

### R07
    FAILED  | The duration is that of this attempt | long | due 30.0, commit 33.054, ran=10003
    FAILED  | Culprit: next start in time | culprit2 | due 0.0, took 28.92..28.95, wait 25.00..25.00
    VERDICT failed

### E04
    FAILED  | E: idempotent repeat | culprit | ['RemoteDisconnected:Remote end closed connection without response', 'HTTPError:HTTP Error 409: Conflict', 'HTTPError:HTTP Error 409: Conflict']
    FAILED  | E: confirmed within 15 s | culprit | None
    VERDICT failed

### T02
    FAILED  | A finished attempt does not change | medium | due 12.0, success->interrupted
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | A due time is a success exactly when an attempt was | medium | due , 
    FAILED  | Saved results are shown, and only those | medium | 14.725..14.730
    FAILED  | Saved results are shown, and only those | medium | 15.734..15.739
    FAILED  | Saved results are shown, and only those | medium | 16.732..16.736
    FAILED  | Saved results are shown, and only those | medium | 17.082..17.087
    FAILED  | Saved results are shown, and only those | medium | 17.436..17.442
    FAILED  | Saved results are shown, and only those | medium | 17.791..17.797
    FAILED  | Saved results are shown, and only those | medium | 18.142..18.146
    FAILED  | Saved results are shown, and only those | medium | 18.494..18.500
    FAILED  | Saved results are shown, and only those | medium | 18.846..18.851
    FAILED  | Saved results are shown, and only those | medium | 19.850..19.856
    FAILED  | Saved results are shown, and only those | medium | 20.856..20.862
    FAILED  | Saved results are shown, and only those | medium | 21.857..21.863
    FAILED  | Saved results are shown, and only those | medium | 22.862..22.868
    FAILED  | Saved results are shown, and only those | medium | 23.866..23.872
    FAILED  | Saved results are shown, and only those | medium | 24.865..24.870
    FAILED  | Saved results are shown, and only those | medium | 25.865..25.870
    FAILED  | Saved results are shown, and only those | medium | 26.872..26.878
    FAILED  | Saved results are shown, and only those | medium | 27.880..27.886
    FAILED  | Saved results are shown, and only those | medium | 28.879..28.885
    FAILED  | Saved results are shown, and only those | medium | 29.886..29.892
    FAILED  | Saved results are shown, and only those | medium | 30.887..30.893
    FAILED  | Saved results are shown, and only those | medium | 31.890..31.896
    FAILED  | Saved results are shown, and only those | medium | 32.893..32.900
    FAILED  | Saved results are shown, and only those | medium | 33.894..33.898
    FAILED  | Saved results are shown, and only those | medium | 34.897..34.903
    FAILED  | Saved results are shown, and only those | medium | 35.901..35.906
    FAILED  | Saved results are shown, and only those | medium | 36.904..36.909
    FAILED  | Saved results are shown, and only those | medium | 37.907..37.913
    FAILED  | Saved results are shown, and only those | medium | 38.912..38.917
    FAILED  | Saved results are shown, and only those | medium | 39.915..39.920
    FAILED  | Saved results are shown, and only those | medium | 40.918..40.924
    FAILED  | Saved results are shown, and only those | medium | 41.918..41.922
    FAILED  | Saved results are shown, and only those | medium | 42.922..42.926
    FAILED  | Saved results are shown, and only those | medium | 43.926..43.931
    FAILED  | Saved results are shown, and only those | medium | 44.928..44.933
    FAILED  | Saved results are shown, and only those | medium | 45.934..45.941
    FAILED  | Saved results are shown, and only those | medium | 46.936..46.944
    FAILED  | Saved results are shown, and only those | medium | 47.938..47.946
    FAILED  | Saved results are shown, and only those | medium | 48.939..48.946
    FAILED  | Saved results are shown, and only those | medium | 49.942..49.948
    FAILED  | Saved results are shown, and only those | medium | 50.945..50.952
    FAILED  | Saved results are shown, and only those | medium | 51.946..51.954
    FAILED  | Saved results are shown, and only those | medium | 52.951..52.957
    FAILED  | Saved results are shown, and only those | medium | 53.953..53.958
    FAILED  | Saved results are shown, and only those | medium | 54.954..54.960
    FAILED  | Saved results are shown, and only those | medium | 55.960..55.969
    FAILED  | Saved results are shown, and only those | medium | 56.964..56.971
    FAILED  | Saved results are shown, and only those | medium | 57.962..57.969
    FAILED  | Saved results are shown, and only those | medium | 58.967..58.974
    FAILED  | Saved results are shown, and only those | medium | 59.968..59.973
    FAILED  | Saved results are shown, and only those | medium | 61.476..61.482
    VERDICT failed

