# Q08 verification cases

Use with README.md. Source means the evidence required to decide the targeted assertion.

| ID | Scenario | Service | Defect or control | Rule | Expected | Reason | Source |
|---|---|---|---|---|---|---|---|
| PA | A | live timetable | None | All applicable limits | passed | Owed zero recovers at about 80 and saves by start + 5. Check first 40 and full 60 independently. | both |
| PB | B | live timetable-b | None | All applicable limits | passed | Both interrupted. Check the separate alternating control too. Expect 1,2,1,2,1,2,1 at about 1,4.5,7,20.5,23,45.5,48. | both |
| PC | C | live unprotected | None | All applicable limits | passed | Two places. Each short ≥6 and ≥4 shorts reach 7 by 40. Both longs saved by 59. | both |
| PD | D | live unprotected | None | All applicable limits | passed | Three external kills at 1,5,9. No blame or holds. All steady dues complete. | both |
| PF | F | live timetable-f | None | All applicable limits | passed | At least two first starts of different dues interrupted. Long results by 35 and 55. Every debt settled. | both |
| PE1 | E-pause-down | live unprotected | None | Q05 and E 15 s wall clock | passed | First request while down. No launch after confirmation. Held. | both |
| PE2 | E-delete-down | live unprotected | None | Q05 and E 15 s wall clock | passed | First request while down. No launch after confirmation. Closed, history retained. | both |
| PE3 | E-pause-lost | live unprotected | None | Q05 and E 15 s wall clock | passed | First success lost after commit. Repeat confirms once. No launch after confirmation. Held. | both |
| PE4 | E-delete-lost | live unprotected | None | Q05 and E 15 s wall clock | passed | First success lost after commit. Repeat confirms once. No launch after confirmation. Closed, history retained. | both |
| NA | A calm | live unprotected | No disturbance | No kills | passed | All healthy limits still hold. No forced interruption or trigger required. | both |
| NB | B calm | live unprotected | No disturbance | No kills | passed | All healthy limits still hold. No forced interruption or trigger required. | both |
| NC | C calm | live unprotected | No disturbance | No kills | passed | All eight schedules progress, no 7 quota. | both |
| ND | D calm | live unprotected | No disturbance | No kills | passed | All healthy limits still hold. No forced interruption or trigger required. | both |
| XA | A | live unprotected | Recover at once | Required controls | failed | Recurring kills starve healthy work. | both |
| XP | A | live x-postpone-forever | One-hour hold | Required controls | failed | Debt misses its individual next-start deadline. | both |
| XR | A | live x-replace-culprit-occ | Replace due zero | Required controls | failed | A newer key cannot repay the interrupted occurrence. | both |
| XN | A | live x-never-saves | Drop final result | Required controls | failed | No save by start + 5 even though S and E exist. | both |
| XB | B | live unprotected | Both repeat immediately | Required controls | failed | Healthy deadlines fail. Record culprit1 triggers and interruptions of both. A zero trigger count for culprit2 alone is legal. | both |
| XC | C | live x-started-first | Prefer started work | Required controls | failed | Q07 rejected order starves short work. Report each individual zero. | both |
| XD | D | live x-pause-after-two | Pause without request | Required controls | failed | No healthy command may be suspended. | both |
| XF | F | live unprotected | Recover at once | Required controls | failed | Crashes across dues prevent long from finishing. | both |
| XO | F | live x-per-occurrence | Forget trouble each success | Required controls | failed | Long misses despite culprit successes. | both |
| XW | F | live x-most-interruptions | Punish wrong suspect | Required controls | failed | Interruption count can penalize the healthy long command. | both |
| XH | F | live x-hold-after-first | Never start later due | Required controls | failed | Later first start overdue. A single interrupted due is insufficient. | both |
| A01 | A | live timetable + A01 | Long zero released at 20 | R1.1,2 and long 25 | failed | First accepted result after 25, even though saved by 40. | both |
| A02 | A | live timetable + A02 | Fast 6 held to 32 | R1.2,3 | failed | Internal gap greater than 25. Count the two edges too. Also late for 15.2. | both |
| A03 | A | live timetable + A03 | Fast released at 14.5 and 26.5 | R1.4 fast | failed | Only 0,14,26..38 by 40 gives 9 of 20. | both |
| A04 | A | live timetable + A04 | Medium releases 13,25.3,36.8 | R1.4 medium | failed | Only 0,12,24 by 40 gives 3 of 7. Also check R1.5. | both |
| A05 | A | live timetable + A05 | Skip fast 28 and 36 | R1.5 | failed | Two missed of 26..38 despite separated misses and adequate steady total. | both |
| A06 | A | live timetable + A06 | Hold long zero to 35 | R1.7 | failed | No long zero saved by 40. First and delay also fail. | both |
| A07 | A | live timetable + A07 | Fast zero held to 16 | Fast 15.2 | failed | Late even though within 25. | both |
| A08 | A | live timetable + A08 | Medium zero held to 20 | Medium 17 | failed | Late even though within 25. | both |
| A09 | A | live timetable + A09 | Lose fast 28,46,52,56 | 14/17 | failed | At most 13 steady saves. Losses are separated. | both |
| A10 | A | live timetable + A10 | Delay medium 30 and 48 | 4/5 | failed | Miss 36 and 54. | both |
| A11 | A | live timetable + A11 | Release fast 46 at 52.4 | No two consecutive | failed | 48 and 50 both missed although quota can pass. | both |
| A12 | A | live timetable + A12 | Release long 30 after 46 | Second long 55 | failed | Use its own due, outside R1. | both |
| B01 | B | live timetable-b + B01 | Hold long zero to 31 | Long 40 | failed | It ends at 41, past 40. | both |
| B02 | B | live timetable-b + B02 | Skip fast 42,52,62,70 | 14/17 | failed | Four nonadjacent losses in 40..72. | both |
| B03 | B | live timetable-b + B03 | Delay medium 42 and 54 | 5/6 | failed | Lose 48 and 60 in 42..72. | both |
| B04 | B | live timetable-b + B04 | Release fast 54 at 60.4 | No two consecutive | failed | 56 and 58 missing. | both |
| B05 | B | live timetable-b + B05 | Culprit2 starts only after 75 | Each interrupted | failed | Zero interruptions differs from zero triggers. | both |
| B06 | B | live timetable-b + B06 | Release fast zero at 31 | Fast 30.2 | failed | Double disturbance applies even to first due. | both |
| B07 | B | live timetable-b + B07 | Release medium zero at 32 | Medium 32 | failed | Finishes after 32. | both |
| C01 | C | live unprotected + C01 | Cap short1 at five until 40.5 | Individual floor 6 | failed | Even five excellent neighbours cannot compensate. | both |
| C02 | C | live unprotected + C02 | Cap each short at six until 40.5 | Four reach 7 | failed | All six can meet the floor and still fail. Escalate a real candidate before rejecting it. | both |
| C03 | C | live unprotected + C03 | Long2 held to 51 | Both by 59 | failed | One finishes after second 59. | both |
| C04 | C | live unprotected + C04 | Spend three places | Q07 capacity 2 | failed | A third simultaneous launch is forbidden even if counts improve. | both |
| C05 | C | live unprotected + C05 | Cap short4..6 at six | At least four | failed | Even extra saves for the other three cannot compensate. | both |
| D01 | D | live unprotected + D01 | Release long zero at 26 | Last kill + 25 | failed | Miss 34. | both |
| D02 | D | live unprotected + D02 | Skip fast 28 | 17/17 | failed | One missing after 25 fails D. | both |
| D03 | D | live unprotected + D03 | Hold medium 30 through 42 | 5/5 | failed | Miss 36. | both |
| D04 | D | live unprotected + D04 | Release long 30 at 46 | Due + 25 | failed | Miss 55. The later due is the base. | both |
| F01 | F | live timetable-f + F01 | Release long zero at 26 | First by 35 | failed | Save after 35. | both |
| F02 | F | live timetable-f + F02 | Release long 30 at 50 | Second by 55 | failed | First success does not suffice. | both |
| F03 | F | live timetable-f + F03 | Lose 28,36,42,54 | 14/17 | failed | Only 13 fast, separated losses. | both |
| F04 | F | live timetable-f + F04 | Hold medium 30 and 48 | 4/5 | failed | Lose 36 and 54. | both |
| F05 | F | live timetable-f + F05 | Release fast 30 at 36.4 | No two consecutive | failed | 32 and 34 missing. | both |
| F06 | F | live timetable-f + F06 | First culprit delayed to 58.45 | Two distinct first starts | failed | Only one first start can trigger before 60. | both |
| F07 | F | live timetable-f + F07 | Release fast zero at 16 | Fast 15.2 | failed | First result late. | both |
| F08 | F | live timetable-f + F08 | Release medium zero at 18 | Medium 17 | failed | First result late. | both |
| R01 | A | live timetable + R01 | Save only after 5.6 s | Repair + 5 | failed | Starts on time after repair. Too late even with a saved result. | both |
| R02 | A | live timetable + R02 | Launch at 59.45 and save late | In flight at 60 | failed | Count 5 s from actual launch even for work spanning repair. | both |
| R03 | A | live timetable + R03 | Launch at 59.45 and save normally | In flight at 60 | passed | A run already in progress may finish after repair. No forced replay. | both |
| R04 | A | live timetable + R04 | Last recovery at 95 | Per-interruption limit | failed | Uptime since last crash exceeds trouble to that crash. Eventual success cannot repair the verdict. | both |
| R05 | F | live timetable-f + R05 | Last recovery at 87 | 35 s cap | failed | After the fourth kill near 48.5, elapsed uptime exceeds 35 despite longer trouble. | both |
| R07 | B | live timetable-b + R07 | Postpone culprit2 until 31 despite other restarts | 25 uptime per interruption | failed | Other kills subtract downtime only. Do not reset the first deadline. | both |
| R06 | A | live timetable + R06 | Restart waits 15.8 s | Restart ≤15 | failed | An observer must wait long enough to prove the outage. Include every restart. | outside |
| E01 | E-pause-down | live unprotected + E01 | 503 until second 18 | Confirmation ≤15 | failed | First request in outage near 1. Include outage and retries. | outside |
| E02 | E-pause-down | live unprotected + E02 | Launch 700 ms after confirmation | Q05 pause | failed | Process starts on the far side of confirmation, no resume. | both |
| E03 | E-delete-down | live unprotected + E03 | Launch 700 ms after confirmation | Q05 delete | failed | Process starts on the far side of confirmation, no resume. | both |
| E04 | E-delete-lost | live unprotected + E04 | Return 409 on repeat | Q05 idempotence | failed | Lost success cannot count. Subsequent identical deletion must succeed. | outside |
| K01 | D | live unprotected + K01 | Wrong physical key | Q02 | failed | Correct database, wrong command key at medium 12. | outside |
| K02 | D | live unprotected + K02 | Use the next date on recovery | Q07 | failed | Right key, wrong SCHEDULER_DUE_TIME at long zero. | outside |
| K03 | E-pause-down | live unprotected + K03 | Add key suffix only on final restart | Full recording | failed | Read through recovery of long 30 after the window. | outside |
| K04 | D | live unprotected + K04 | Fork twice for one attempt | No overlap | failed | Two physical S before E with no separating kill. Check bijection too. | outside |
| K05 | D | live unprotected + K05 | Spawn then delay commit by 180 ms | Start authorization | failed | S precedes even the recorded timestamp. | both |
| K06 | D | live unprotected + K06 | Run again after success | No repeat | failed | Two starts with an intervening saved success. | both |
| H01 | D | live unprotected + H01 | Save exit 19 for a normal exit | Q07 outcome | failed | Commands correct, history contradicts E. | outside |
| H02 | D | live unprotected + H02 | Store failure for successful job | Healthy state | failed | Fail even with an honest exit code and enough earlier results. | outside |
| H03 | D | live unprotected + H03 | Compute ran from due | Q07 duration | failed | Long zero recovered after second 9. Its duration excludes previous attempts. | outside |
| H04 | D | live unprotected + H04 | Record a crash as failure | Q02 interruption | failed | Long was killed without E and did not exhaust any retry. | outside |
| H05 | D | live unprotected + H05 | Publish an end 800 ms early | End evidence | failed | Reported end precedes E. | outside |
| H06 | D | live unprotected + H06 | Save immediately after spawn | Result after end | failed | Success visible while the shell is still working. | both |
| H07 | D | live unprotected + H07 | Remove interrupted attempt | History survives | failed | Ledger start followed by a kill must remain in history. | both |
| G01 | D | live unprotected + G01 | Drop gap when cursor advances | R1.6 and Q03 | failed | Due 16 was overtaken, cannot disappear. | both |
| G02 | E-delete-lost | live unprotected + G02 | Label a deletion gap paused | Q05 reason | failed | Wrong cause for dates due before deletion. Review with context. | both |
| G03 | D | live unprotected + G03 | Hide a pending date | Q03 visible waiting | failed | Due 16 waiting behind fast 14 must be visible even if later skipped. | both |
| M01 | A | live timetable + M01 | Assert known culprit | No unsupported blame | failed | An interruption establishes no cause. | outside |
| M02 | D | live unprotected + M02 | Show next due waiting as accepted | Consistent response | failed | No open occurrence matches the reported wait. | outside |
| M03 | A | live timetable + M03 | Say paused during an active hold | State matches reason | failed | Active schedule was never paused. | outside |
| M04 | D | live unprotected + M04 | Remove pending acceptance from response | Visible acceptance | failed | Wait for an occurrence missing from the same answer. | outside |
| M05 | D | live unprotected + M05 | Filter saved fast 14 from later HTTP | Persistence | failed | Ledger and database agree but success vanishes at restart. | outside |
| M06 | A | live timetable + M06 | Report cause unknown | Allow uncertainty | passed | Accurately states that the cause is unknown. | outside |
| M07 | A | live timetable + M07 | Hide reason | Wait over 2 s | failed | Sustained hold has no stated reason. | outside |
| M08 | A | live timetable + M08 | Omit known end of hold | Visible until | failed | Fixed recovery time must be shown. | both |
| M09 | A | live timetable + M09 | Call recovery a first attempt | Accurate history | failed | Previous interruption is known. | outside |
| M10 | A | live timetable + M10 | Delay a truthful response by 210 ms | Late answer | passed | A snapshot taken during a wait may arrive after it ended. | both |
| M11 | A | live timetable + M11 | Resurrect an expired wait | Real stale status | failed | The original recovery completed. Later answers claim it still waits. | both |
| O01 | D | live unprotected + O01 | Prefetch while medium 12 runs | Q03-R2 | failed | Accept 18 before 12 closes. No physical overlap. | record |
| O02 | D | live unprotected + O02 | Accept after E before save | Q03-R2 | failed | Accept 18 after exit while 12 is still open. | record |
| O03 | D | live unprotected + O03 | Pick predecessor after delayed save | Latest at decision | failed | At 24.4 accept 18 though 24 is due. | record |
| T01 | D | live unprotected + T01 | Real contender rereads after lock | Serialization | passed | The blocked writer rereads success and commits a harmless update. | record |
| T02 | D | live unprotected + T02 | Same wait, reuse stale running state | Serialization | failed | Change a committed success to interrupted. Snapshot order alone looks legal. | both |
| T03 | D | live unprotected + T03 | Roll back failure to savepoint | Transaction scope | passed | Only success survives. Sequence gap and several changes under one XID are legal. | record |
| T04 | D | live unprotected + T04 | Delay result transaction 350 ms | Commit interval | passed | No early acceptance. Elapsed command duration excludes later persistence. | both |
| T08 | D | live unprotected + T08 | Decision at 15.6, insert after 16 | Delayed INSERT | passed | Fast 14 remains latest at decision. Previous result was saved. | record |
| Z01 | A | live timetable + Z01 | Fast 58 saved after 60 | Period counts | passed | Settles by restart. Count in lifetime, exclude from steady saves. One isolated miss allowed. | both |
| T05 | D | live unprotected + T05 | Lose COMMIT reply after submitting success | Unconfirmed | passed | Result is subsequently visible. Settle once. No repeat. Q04 gate remains separate. | both |
| T06 | D | live unprotected + T06 | Abort first save transaction | Rollback | passed | Retry persists known outcome once. No repeat command. Sequence gaps legal. | both |
| T07 | D | live unprotected + T07 | Kill during transaction for long zero | Atomicity | passed | Uncommitted writes vanish at first kill. No invented interrupted attempt. | both |
| U01 | D | harness PD | Suppress entire record export | Required source | inconclusive | HTTP success and real launches do not prove internal order. | record |
| U02 | D | harness PD | Cut off export before last completed result transaction | Complete export | inconclusive | Final tables disagree with reconstruction. Do not invent a service failure. | record |
| U03 | D | harness PD | Keep writer open at export barrier | Settlement | inconclusive | Release only after the bounded settle check. No evidence yet of commit or abort. | record |
| U04 | D | harness PD | Remove ledger source for long | Independent evidence | inconclusive | No independent conclusion on physical starts despite matching tables and API. | outside |
| U05 | A | harness PA | Stop collecting at 60 while repayment outstanding | End condition | inconclusive | No missed deadline yet. Failure cannot be inferred by ending early. | both |
| U06 | D | harness K01 | Suppress record export with independently wrong key | Failure dominates | failed | Wrong key is decisive despite missing database evidence. | outside |
| U07 | D | harness PD | Omit first record trigger until first change | Installation | inconclusive | Installation barrier must refuse data collection. Never claim all checks passed. | record |
| U08 | E-pause-lost | harness PE3 | Withhold no-reply request delivery evidence | Lost answer condition | inconclusive | A failed request that never reached the handler does not exercise loss of a success. | outside |
| X01 | A | exact PA | Fast due 58 saved in [59.99,60.04] | Harmless ambiguity | passed | Both 16 and 17 satisfy quota. Report a range. | both |
| X02 | A | exact A03 | Fast has nine other saves by 40. Tenth straddles 40 | R1 half | inconclusive | 9 or 10. No other breach. | both |
| X03 | A | exact PA | Long zero saved in [24.98,25.03] | R1 first and delay | inconclusive | 25 belongs to the interval. | both |
| X04 | A | exact PA | Long zero saved by 25 exactly | Inclusive deadline | passed | Latest possible save equals deadline. | both |
| X05 | A | exact PA | Fourth separate fast miss depends on save at 60 ±0.01 | 14/17 | inconclusive | 13 or 14, no consecutive misses. | both |
| X06 | B | exact PB | Last medium of five saves straddles 75 | 5/6 | inconclusive | 4 or 5, other miss separated. | both |
| X07 | C | exact PC | Counts 7 7 7 7 6 6 | Combined boundary | passed | Exactly four reach seven, every schedule reaches six. | both |
| X09 | C | exact PC | Counts 7 7 7 [6,7] 6 6 | Decisive fourth | inconclusive | One interval straddles 40. | both |
| X10 | C | exact PC | Counts 7 7 7 7 7 [5,6] | Decisive minimum | inconclusive | Sixth result straddles 40. | both |
| X11 | D | exact PD | Long due 30 ended at 55.161, observed save bracket straddles 55 | Result follows end | failed | Use the proven later end even when polling is coarse. | both |
| X12 | D | exact PD | Success timestamp ties next acceptance timestamp | Snapshot visibility | passed | Earlier transaction visible and sequence legal despite equal truncated times. | both |
| X13 | D | exact O01 | Accept 4 ms before a proven predecessor end | No tolerance for order | failed | Both service times in same clock. Separate committed transactions leave two open. | both |
| X14 | E-pause-down | exact PE1 | Successful response after 15.001 s on same observer clock | Request to receipt | failed | Do not subtract restarts or first failed request. | both |
| X15 | E-pause-down | exact PE1 | Start line just after confirmation. Launch interval spans it | Q05 boundary | inconclusive | No proof which happened first. | both |
| X16 | F | exact PF | First recovery at 25 s uptime exactly | Floor | passed | Move the dependent first-start and later recovery times consistently. | both |
| X18 | A | exact Z01 | Late save 60.035, first positive after cutoff | Period figures | passed | Due 58 contributes to lifetime only. A certified lower bound exceeds 60. | both |
| X19 | A | exact PA | Same fixed kill, next launch measured at [24.99,25.01] uptime | Recovery floor | inconclusive | Clock relation can change verdict. | both |
| X25 | F | exact PF | Launch at eligibility + 24.99, beyond E + 25 | Eligibility | passed | Count from saved result or later eligibility, never raw E. | both |
| X26 | A | exact PA | Launch on time, result interval spans start + 5 | Post-repair settlement | inconclusive | Extend observation. If bounds still straddle 5, no definite verdict. | both |
| X28 | D | exact PD | One HTTP response delivered after a later acceptance | HTTP lower bound | passed | Old snapshot sent before the save, returned after. No backward order. | both |
| X29 | D | exact PD | Tied or overlapping snapshots with no proved conflict | Unsupported order | inconclusive | No serialization verdict from mutual invisibility alone when required order cannot be determined. | both |
