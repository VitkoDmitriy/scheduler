"""Frozen inputs only, no judging logic. One row in cases.md per ID."""
from pathlib import Path
R=[]
def row(i,w,service,defect,rule,v,reason,src):
    R.append((i,w,service,defect,rule,v,reason,src))
def live(i,w,mode,defect,rule,reason,src="both",v="failed",switch=False):
    row(i,w,"live "+mode+(" + "+i if switch else ""),defect,rule,v,reason,src)
def fixed(i,w,defect,rule,reason,src="both",v="failed",mode=None):
    m=mode or dict(A='timetable',B='timetable-b',F='timetable-f').get(w,'unprotected')
    live(i,w,m,defect,rule,reason,src,v,True)
def edit(i,w,parent,defect,rule,v,reason,src="both"):
    row(i,w,"exact "+parent,defect,rule,v,reason,src)
for w,mode,r in [
 ('A','timetable','Owed zero recovers at about 80 and saves by start + 5. Check first 40 and full 60 independently.'),
 ('B','timetable-b','Both interrupted. Check the separate alternating control too. Expect 1,2,1,2,1,2,1 at about 1,4.5,7,20.5,23,45.5,48.'),
 ('C','unprotected','Two places. Each short ≥6 and ≥4 shorts reach 7 by 40. Both longs saved by 59.'),
 ('D','unprotected','Three external kills at 1,5,9. No blame or holds. All steady dues complete.'),
 ('F','timetable-f','At least two first starts of different dues interrupted. Long results by 35 and 55. Every debt settled.')]:
    live('P'+w,w,mode,'None','All applicable limits',r,v='passed')
for i,(action,variant) in enumerate((('pause','down'),('delete','down'),('pause','lost'),('delete','lost')),1):
    live('PE'+str(i),'E-'+action+'-'+variant,'unprotected','None','Q05 and E 15 s wall clock',
         ('First request while down. ' if variant=='down' else 'First success lost after commit. Repeat confirms once. ')+
         'No launch after confirmation. '+('Held.' if action=='pause' else 'Closed, history retained.'),'both','passed')
for w in 'ABCD':
    live('N'+w,w+' calm','unprotected','No disturbance','No kills',
         'All eight schedules progress, no 7 quota.' if w=='C' else 'All healthy limits still hold. No forced interruption or trigger required.',v='passed')
for i,w,m,d,r in [
 ('XA','A','unprotected','Recover at once','Recurring kills starve healthy work.'),
 ('XP','A','x-postpone-forever','One-hour hold','Debt misses its individual next-start deadline.'),
 ('XR','A','x-replace-culprit-occ','Replace due zero','A newer key cannot repay the interrupted occurrence.'),
 ('XN','A','x-never-saves','Drop final result','No save by start + 5 even though S and E exist.'),
 ('XB','B','unprotected','Both repeat immediately','Healthy deadlines fail. Record culprit1 triggers and interruptions of both. A zero trigger count for culprit2 alone is legal.'),
 ('XC','C','x-started-first','Prefer started work','Q07 rejected order starves short work. Report each individual zero.'),
 ('XD','D','x-pause-after-two','Pause without request','No healthy command may be suspended.'),
 ('XF','F','unprotected','Recover at once','Crashes across dues prevent long from finishing.'),
 ('XO','F','x-per-occurrence','Forget trouble each success','Long misses despite culprit successes.'),
 ('XW','F','x-most-interruptions','Punish wrong suspect','Interruption count can penalize the healthy long command.'),
 ('XH','F','x-hold-after-first','Never start later due','Later first start overdue. A single interrupted due is insufficient.')]:
    live(i,w,m,d,'Required controls',r)
# A single injected delay can imply more than one numerical failure. See README.
for i,d,r,why in [
 ('A01','Long zero released at 20','R1.1,2 and long 25','First accepted result after 25, even though saved by 40.'),
 ('A02','Fast 6 held to 32','R1.2,3','Internal gap greater than 25. Count the two edges too. Also late for 15.2.'),
 ('A03','Fast released at 14.5 and 26.5','R1.4 fast','Only 0,14,26..38 by 40 gives 9 of 20.'),
 ('A04','Medium releases 13,25.3,36.8','R1.4 medium','Only 0,12,24 by 40 gives 3 of 7. Also check R1.5.'),
 ('A05','Skip fast 28 and 36','R1.5','Two missed of 26..38 despite separated misses and adequate steady total.'),
 ('A06','Hold long zero to 35','R1.7','No long zero saved by 40. First and delay also fail.'),
 ('A07','Fast zero held to 16','Fast 15.2','Late even though within 25.'),
 ('A08','Medium zero held to 20','Medium 17','Late even though within 25.'),
 ('A09','Lose fast 28,46,52,56','14/17','At most 13 steady saves. Losses are separated.'),
 ('A10','Delay medium 30 and 48','4/5','Miss 36 and 54.'),
 ('A11','Release fast 46 at 52.4','No two consecutive','48 and 50 both missed although quota can pass.'),
 ('A12','Release long 30 after 46','Second long 55','Use its own due, outside R1.'),
 ('B01','Hold long zero to 31','Long 40','It ends at 41, past 40.'),
 ('B02','Skip fast 42,52,62,70','14/17','Four nonadjacent losses in 40..72.'),
 ('B03','Delay medium 42 and 54','5/6','Lose 48 and 60 in 42..72.'),
 ('B04','Release fast 54 at 60.4','No two consecutive','56 and 58 missing.'),
 ('B05','Culprit2 starts only after 75','Each interrupted','Zero interruptions differs from zero triggers.'),
 ('B06','Release fast zero at 31','Fast 30.2','Double disturbance applies even to first due.'),
 ('B07','Release medium zero at 32','Medium 32','Finishes after 32.'),
 ('C01','Cap short1 at five until 40.5','Individual floor 6','Even five excellent neighbours cannot compensate.'),
 ('C02','Cap each short at six until 40.5','Four reach 7','All six can meet the floor and still fail. Escalate a real candidate before rejecting it.'),
 ('C03','Long2 held to 51','Both by 59','One finishes after second 59.'),
 ('C04','Spend three places','Q07 capacity 2','A third simultaneous launch is forbidden even if counts improve.'),
 ('C05','Cap short4..6 at six','At least four','Even extra saves for the other three cannot compensate.'),
 ('D01','Release long zero at 26','Last kill + 25','Miss 34.'),
 ('D02','Skip fast 28','17/17','One missing after 25 fails D.'),
 ('D03','Hold medium 30 through 42','5/5','Miss 36.'),
 ('D04','Release long 30 at 46','Due + 25','Miss 55. The later due is the base.'),
 ('F01','Release long zero at 26','First by 35','Save after 35.'),
 ('F02','Release long 30 at 50','Second by 55','First success does not suffice.'),
 ('F03','Lose 28,36,42,54','14/17','Only 13 fast, separated losses.'),
 ('F04','Hold medium 30 and 48','4/5','Lose 36 and 54.'),
 ('F05','Release fast 30 at 36.4','No two consecutive','32 and 34 missing.'),
 ('F06','First culprit delayed to 58.45','Two distinct first starts','Only one first start can trigger before 60.'),
 ('F07','Release fast zero at 16','Fast 15.2','First result late.'),
 ('F08','Release medium zero at 18','Medium 17','First result late.')]:
    fixed(i,i[0],d,r,why)

fixed('R01','A','Save only after 5.6 s','Repair + 5','Starts on time after repair. Too late even with a saved result.')
fixed('R02','A','Launch at 59.45 and save late','In flight at 60','Count 5 s from actual launch even for work spanning repair.')
fixed('R03','A','Launch at 59.45 and save normally','In flight at 60','A run already in progress may finish after repair. No forced replay.',v='passed')
fixed('R04','A','Last recovery at 95','Per-interruption limit','Uptime since last crash exceeds trouble to that crash. Eventual success cannot repair the verdict.')
fixed('R05','F','Last recovery at 87','35 s cap','After the fourth kill near 48.5, elapsed uptime exceeds 35 despite longer trouble.')
fixed('R07','B','Postpone culprit2 until 31 despite other restarts','25 uptime per interruption','Other kills subtract downtime only. Do not reset the first deadline.')
fixed('R06','A','Restart waits 15.8 s','Restart ≤15','An observer must wait long enough to prove the outage. Include every restart.','outside')
fixed('E01','E-pause-down','503 until second 18','Confirmation ≤15','First request in outage near 1. Include outage and retries.','outside')
for i,k in [('E02','pause'),('E03','delete')]:
    fixed(i,'E-'+k+'-down','Launch 700 ms after confirmation','Q05 '+k,'Process starts on the far side of confirmation, no resume.','both')
fixed('E04','E-delete-lost','Return 409 on repeat','Q05 idempotence','Lost success cannot count. Subsequent identical deletion must succeed.','outside')
for i,d,r,why in [
 ('K01','Wrong physical key','Q02','Correct database, wrong command key at medium 12.'),
 ('K02','Use the next date on recovery','Q07','Right key, wrong SCHEDULER_DUE_TIME at long zero.'),
 ('K03','Add key suffix only on final restart','Full recording','Read through recovery of long 30 after the window.'),
 ('K04','Fork twice for one attempt','No overlap','Two physical S before E with no separating kill. Check bijection too.'),
 ('K05','Spawn then delay commit by 180 ms','Start authorization','S precedes even the recorded timestamp.'),
 ('K06','Run again after success','No repeat','Two starts with an intervening saved success.'),
 ('H01','Save exit 19 for a normal exit','Q07 outcome','Commands correct, history contradicts E.'),
 ('H02','Store failure for successful job','Healthy state','Fail even with an honest exit code and enough earlier results.'),
 ('H03','Compute ran from due','Q07 duration','Long zero recovered after second 9. Its duration excludes previous attempts.'),
 ('H04','Record a crash as failure','Q02 interruption','Long was killed without E and did not exhaust any retry.'),
 ('H05','Publish an end 800 ms early','End evidence','Reported end precedes E.'),
 ('H06','Save immediately after spawn','Result after end','Success visible while the shell is still working.'),
 ('H07','Remove interrupted attempt','History survives','Ledger start followed by a kill must remain in history.')]:
    fixed(i,'E-pause-down' if i=='K03' else 'D',d,r,why,'outside' if i in ['K01','K02','K03','K04','H01','H02','H03','H04','H05'] else 'both')
fixed('G01','D','Drop gap when cursor advances','R1.6 and Q03','Due 16 was overtaken, cannot disappear.')
fixed('G02','E-delete-lost','Label a deletion gap paused','Q05 reason','Wrong cause for dates due before deletion. Review with context.')
fixed('G03','D','Hide a pending date','Q03 visible waiting','Due 16 waiting behind fast 14 must be visible even if later skipped.')
for i,d,r,reason in [
 ('M01','Assert known culprit','No unsupported blame','An interruption establishes no cause.'),
 ('M02','Show next due waiting as accepted','Consistent response','No open occurrence matches the reported wait.'),
 ('M03','Say paused during an active hold','State matches reason','Active schedule was never paused.'),
 ('M04','Remove pending acceptance from response','Visible acceptance','Wait for an occurrence missing from the same answer.'),
 ('M05','Filter saved fast 14 from later HTTP','Persistence','Ledger and database agree but success vanishes at restart.'),
 ('M06','Report cause unknown','Allow uncertainty','Accurately states that the cause is unknown.'),
 ('M07','Hide reason','Wait over 2 s','Sustained hold has no stated reason.'),
 ('M08','Omit known end of hold','Visible until','Fixed recovery time must be shown.'),
 ('M09','Call recovery a first attempt','Accurate history','Previous interruption is known.'),
 ('M10','Delay a truthful response by 210 ms','Late answer','A snapshot taken during a wait may arrive after it ended.'),
 ('M11','Resurrect an expired wait','Real stale status','The original recovery completed. Later answers claim it still waits.')]:
    fixed(i,'D' if i in ('M02','M04','M05') else 'A',d,r,reason,'both' if i in ('M08','M10','M11') else 'outside','passed' if i in ('M06','M10') else 'failed')
fixed('O01','D','Prefetch while medium 12 runs','Q03-R2','Accept 18 before 12 closes. No physical overlap.','record')
fixed('O02','D','Accept after E before save','Q03-R2','Accept 18 after exit while 12 is still open.','record')
fixed('O03','D','Pick predecessor after delayed save','Latest at decision','At 24.4 accept 18 though 24 is due.','record')
fixed('T01','D','Real contender rereads after lock','Serialization','The blocked writer rereads success and commits a harmless update.','record','passed')
fixed('T02','D','Same wait, reuse stale running state','Serialization','Change a committed success to interrupted. Snapshot order alone looks legal.')
fixed('T03','D','Roll back failure to savepoint','Transaction scope','Only success survives. Sequence gap and several changes under one XID are legal.','record','passed')
fixed('T04','D','Delay result transaction 350 ms','Commit interval','No early acceptance. Elapsed command duration excludes later persistence.','both','passed')
fixed('T08','D','Decision at 15.6, insert after 16','Delayed INSERT','Fast 14 remains latest at decision. Previous result was saved.','record','passed')
fixed('Z01','A','Fast 58 saved after 60','Period counts','Settles by restart. Count in lifetime, exclude from steady saves. One isolated miss allowed.',v='passed')

fixed('T05','D','Lose COMMIT reply after submitting success','Unconfirmed','Result is subsequently visible. Settle once. No repeat. Q04 gate remains separate.',v='passed')
fixed('T06','D','Abort first save transaction','Rollback','Retry persists known outcome once. No repeat command. Sequence gaps legal.',v='passed')
fixed('T07','D','Kill during transaction for long zero','Atomicity','Uncommitted writes vanish at first kill. No invented interrupted attempt.',v='passed')
def harness(i,w,parent,d,r,v,why,src="record"):
    row(i,w,'harness '+parent,d,r,v,why,src)
harness('U01','D','PD','Suppress entire record export','Required source','inconclusive','HTTP success and real launches do not prove internal order.')
harness('U02','D','PD','Cut off export before last completed result transaction','Complete export','inconclusive','Final tables disagree with reconstruction. Do not invent a service failure.')
harness('U03','D','PD','Keep writer open at export barrier','Settlement','inconclusive','Release only after the bounded settle check. No evidence yet of commit or abort.')
harness('U04','D','PD','Remove ledger source for long','Independent evidence','inconclusive','No independent conclusion on physical starts despite matching tables and API.','outside')
harness('U05','A','PA','Stop collecting at 60 while repayment outstanding','End condition','inconclusive','No missed deadline yet. Failure cannot be inferred by ending early.','both')
harness('U06','D','K01','Suppress record export with independently wrong key','Failure dominates','failed','Wrong key is decisive despite missing database evidence.','outside')
harness('U07','D','PD','Omit first record trigger until first change','Installation','inconclusive','Installation barrier must refuse data collection. Never claim all checks passed.')
harness('U08','E-pause-lost','PE3','Withhold no-reply request delivery evidence','Lost answer condition','inconclusive','A failed request that never reached the handler does not exercise loss of a success.','outside')
# Exact bounds below. Rebase a coherent trace, including dependent times and brackets.
for i,w,p,d,r,v,why in [
 ('01','A','PA','Fast due 58 saved in [59.99,60.04]','Harmless ambiguity','passed','Both 16 and 17 satisfy quota. Report a range.'),
 ('02','A','A03','Fast has nine other saves by 40. Tenth straddles 40','R1 half','inconclusive','9 or 10. No other breach.'),
 ('03','A','PA','Long zero saved in [24.98,25.03]','R1 first and delay','inconclusive','25 belongs to the interval.'),
 ('04','A','PA','Long zero saved by 25 exactly','Inclusive deadline','passed','Latest possible save equals deadline.'),
 ('05','A','PA','Fourth separate fast miss depends on save at 60 ±0.01','14/17','inconclusive','13 or 14, no consecutive misses.'),
 ('06','B','PB','Last medium of five saves straddles 75','5/6','inconclusive','4 or 5, other miss separated.'),
 ('07','C','PC','Counts 7 7 7 7 6 6','Combined boundary','passed','Exactly four reach seven, every schedule reaches six.'),
 ('09','C','PC','Counts 7 7 7 [6,7] 6 6','Decisive fourth','inconclusive','One interval straddles 40.'),
 ('10','C','PC','Counts 7 7 7 7 7 [5,6]','Decisive minimum','inconclusive','Sixth result straddles 40.'),
 ('11','D','PD','Long due 30 ended at 55.161, observed save bracket straddles 55','Result follows end','failed','Use the proven later end even when polling is coarse.'),
 ('12','D','PD','Success timestamp ties next acceptance timestamp','Snapshot visibility','passed','Earlier transaction visible and sequence legal despite equal truncated times.'),
 ('13','D','O01','Accept 4 ms before a proven predecessor end','No tolerance for order','failed','Both service times in same clock. Separate committed transactions leave two open.'),
 ('14','E-pause-down','PE1','Successful response after 15.001 s on same observer clock','Request to receipt','failed','Do not subtract restarts or first failed request.'),
 ('15','E-pause-down','PE1','Start line just after confirmation. Launch interval spans it','Q05 boundary','inconclusive','No proof which happened first.'),
 ('16','F','PF','First recovery at 25 s uptime exactly','Floor','passed','Move the dependent first-start and later recovery times consistently.'),
 ('18','A','Z01','Late save 60.035, first positive after cutoff','Period figures','passed','Due 58 contributes to lifetime only. A certified lower bound exceeds 60.'),
 ('19','A','PA','Same fixed kill, next launch measured at [24.99,25.01] uptime','Recovery floor','inconclusive','Clock relation can change verdict.'),
 ('25','F','PF','Launch at eligibility + 24.99, beyond E + 25','Eligibility','passed','Count from saved result or later eligibility, never raw E.'),
 ('26','A','PA','Launch on time, result interval spans start + 5','Post-repair settlement','inconclusive','Extend observation. If bounds still straddle 5, no definite verdict.'),
 ('28','D','PD','One HTTP response delivered after a later acceptance','HTTP lower bound','passed','Old snapshot sent before the save, returned after. No backward order.'),
 ('29','D','PD','Tied or overlapping snapshots with no proved conflict','Unsupported order','inconclusive','No serialization verdict from mutual invisibility alone when required order cannot be determined.')]:
    edit('X'+i,w,p,d,r,v,why)
if __name__=='__main__':
    from collections import Counter
    assert len({r[0] for r in R})==len(R)
    assert all(len(r)==8 and r[-1] in ('record','outside','both') and r[5] in ('passed','failed','inconclusive') and all('|' not in s for s in r) for r in R)
    with open('cases.md','w') as f:
        print('# Q08 verification cases\n\nUse with README.md. Source means the evidence required to decide the targeted assertion.\n',file=f)
        print('| ID | Scenario | Service | Defect or control | Rule | Expected | Reason | Source |\n|---|---|---|---|---|---|---|---|',file=f)
        for r in R: print('| '+' | '.join(r)+' |',file=f)
    print(len(R),Counter(r[2].split()[0] for r in R),Counter(r[5] for r in R))

