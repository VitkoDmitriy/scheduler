# Independent comparison with criterion-v7.1.md

All times below are in seconds. This is a static comparison against the supplied version hashed in final.sha256. The fixtures are controls. No candidate was measured.

## Definitions and thresholds

| v7.1 or Q02-R1 requirement | spec.py and actual use |
|---|---|
| Due 0, 0.2 every 2, 2 every 6, 10 every 30 | HEALTHY_DEFAULT matches. All tests use a common anchor, computed at run time. |
| Time to restart at most 15, save by launch + 5, floor 25, allowance 15, 0.1 polling, 1 margin for eligible results | COMMON matches. See the separate qualifications below about the launch instant and what counts as owed. |
| Schedule trouble from first to last interruption excluding restarts. End after T + 15 quiet with first-attempt success. Ceiling max(25,k × (T+15)) | judge.py 526–527 and 585–597 use those values. With T=3600 the ceilings are 3615 in A, 7230 in B. With T=20 in F the ceiling is 35. The 1 s to 24 h configuration and k through 3 in v7.1 are analytical scope, not additional test settings. |
| A | 8 places, 60 window, k=1, T=3600, culprit 2 every 3, fault after 1 every start, at least 1 interrupted due. Deadline allowance 15 plus duration gives 15.2, 17, 25. All match. |
| Q02-R1 in A only | First 40. First result, accepted delay and longest recurring gap 25 each. At least 10/20 fast, 4/7 medium. From 25 at most one missed per schedule capable of finishing by 39. Coverage, long due 0 saved, no suspension or abandonment checked separately. Matching intended numbers in Q02_R1 and judge.py 418–466. |
| A and F steady | From 25, due times 26–58 step 2 and 30–54 step 6. At least 14/17 fast and 4/5 medium by 60, at most 1 consecutive miss. Matches. |
| B | 8 places, 75 window, k=2, T=3600. Each 2 every 3. Faults 1 and 1.5, at least 1 interrupted due each. Allowance 30 gives 30.2, 32, 40. Steady from 40, fast 40–72 step 2, medium 42–72 step 6. At least 14/17 and 5/6, at most 1 consecutive miss. Matches. |
| B alternating control | 0/6/22/47/76 and 0/3/19/44/76. Same numbers declared in spec.py and app/service.mjs:24. The app uses its own copy. The judge requires alternation and at least one solo trigger per culprit for the extra control only. Independent event comparison covers every timer. |
| C | 2 places for 2 × 9 and 6 × 0.5, periods 3, window 62. External kills 5,10,15,20,25,30,35. Seven saves per short by 40. Long by 59. Values match. Judge lines 471–473 only demand 61 seconds of observation. On this grid 60 is the last due before 62. The live runner uses 62. |
| D | 8 places, 60, external kills 1/5/9. Allowance 15 from later of due and observed final kill. Nominal first deadlines 24.2/26/34. All 17 fast and 5 medium from 25, 0 misses. Matches. |
| E | 8 places, 40, 1 culprit as A. COMMON has 15 for confirmation and 40 for the observation. The runner hardcodes starting at 5 or at observed outage, retry 0.1 and timeout 2 separately. A separate 38 cutoff, 15 wait and 0.05 delay are in lines 286–316. |
| F | 8 places, 60, T=20, k=1. 1.5 every 4, crash after 1 on first start only, at least 2 distinct interrupted dates. Fast and medium as A. Long due 0 and 30 by 35 and 55. Matches. |
| End of observation | Original counts have fixed windows. Collector uses a separate +8 / +10 / 1.2 rule at lines 347–378. This can expire before the applicable launch and save deadlines. The 5 s test for visibility of a wait at judge.py:620 has no corresponding exemption in v7.1. |
| Controls and repetitions | Five fresh candidate runs, five by a reviewer for the selected candidate, a Docker-policy information run and 24 h calculations lie outside spec.py. No-disturbance A–D branches exist in judge.py but no no-kill flag in the live runner. The request here was one live suite each. B's extra timetable exists. A and F witness times are set in the app. |
| Reporting | The runner exports per-run verdicts, partial timings, polling figures and the full trigger list for B. It does not export all raw observations or per-schedule saved counts, extra attempts, delays and skipped dues for ranking. Retain those separately before comparison. |

No numeric threshold change is needed. The declarations agree where present. The executable checking rules are split among the specification, the judge, the runner and the app.
