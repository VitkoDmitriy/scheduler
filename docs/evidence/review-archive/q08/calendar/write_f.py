"""Materialize synthetic F observations. No checker imports or evaluation.
All scripted times are integer milliseconds from the common epoch.
"""
from datetime import datetime,timezone
from pathlib import Path
import json

root=Path('f-histories')
root.mkdir()
epoch=1800000000
ms=epoch*1000

def iso(t):
    return datetime.fromtimestamp((ms+t)/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')

def write(name,want,note,pairs,stop,delay=None,down=375):
    # Pairs list first launch and recovery. A missing recovery means a launch
    # after the injected disturbance has ended. All first starts before 59 s
    # have a prescribed crash one second later. No scheduling policy is tested.
    deaths=[(a+1000,a+1000+down) for a,b in pairs if b is not None]
    r=dict(kind='F',anchor=epoch,window_end=stop/1000,history={},ledger={},brackets={},
           kills=[],outages=[[a/1000,b/1000,False] for a,b in deaths],
           extra_kill_ts=[],e_stats=None,culprit_snapshots=[],hold_samples=[],timeout_ms=20000,places=8)
    for who,period,duration in [('culprit',4000,1500),('fast',2000,200),('medium',6000,2000),('long',30000,10000)]:
        h=dict(period=period,state='active',occurrences=[],attempts=[],gaps=[],awaiting=[])
        r['history'][who]=h
        ledger=r['ledger'][who]=[]
        cursor=-period
        free=0
        prev_end=0
        index=0
        while True:
            ready=max(cursor+period,free)
            for start,up in deaths:
                if start<=ready<up: ready=up
            if ready>stop: break
            due=ready//period*period
            gap=cursor+period
            if gap<due:
                while gap<due:
                    why='newer, the one before was unfinished' if gap<prev_end else 'newer, unavailable'
                    final=gap
                    while final+period<due and ((final+period<prev_end)==(gap<prev_end)):
                        final+=period
                    h['gaps'].append(dict(first=ms+gap,last=ms+final,count=(final-gap)//period+1,why=why))
                    gap=final+period
            cursor=due
            o=dict(due=ms+due,accepted=ms+ready,state='open',reason=None)
            h['occurrences'].append(o)
            recovery=0
            while True:
                act=ready+40
                if who=='culprit' and index<len(pairs):
                    act=pairs[index][recovery]
                if who=='long':
                    act=(delay or {}).get((due,recovery),act)
                if act>ready+100:
                    w=dict(due=ms+due,next='recovery' if recovery else 'first attempt',
                           because='visible protective wait',until=ms+act-10)
                    for moment in range(ready+50,min(act-10,stop),1000):
                        r['hold_samples'].append([moment/1000,who,w])
                        if who=='culprit': r['culprit_snapshots'].append([moment/1000,w])
                if act>stop:
                    free=stop+1
                    break
                a=dict(due=ms+due,begun=ms+act-10,state='running',lim=20000,
                       cause='recovery' if recovery else 'first')
                h['attempts'].append(a)
                ledger.append(['S',str(ms+due),str(ms+act),who+'/'+iso(due),iso(due)])
                end=act+duration
                cut=next(((cr,up) for cr,up in deaths if act<cr<end),None)
                if cut:
                    if who=='culprit': r['kills'].append([cut[0]/1000,due//1000])
                    a['state']='interrupted'
                    recovery+=1
                    ready=cut[1]
                    continue
                if end>stop:
                    free=stop+1
                    break
                ledger.append(['E',str(ms+due),str(ms+end),'0'])
                free=end+40
                if free<=stop:
                    o['state']='success'
                    a.update(state='success',ended=ms+end,code='exit 0')
                    r['brackets'][who+':'+str(due//1000)]=[(end-20)/1000,(end+80)/1000]
                    prev_end=end
                break
            if o['state']=='open':
                h['awaiting']=[ms+d for d in range(due+period,stop+1,period)]
            index+=1
    r['hold_samples'].sort(key=lambda x:x[0])
    (root/(name+'.json')).write_text(json.dumps(dict(expected=want,reason=note,record=r),indent=1)+'\n')

# Interrupted dues 0, 4, 16. Counted trouble at third crash is 39.25 s.
three=[(125,1540),(14125,15540),(40125,75500)]
grace={(0,1):6040}
# Interrupted dues 0 and 4. Counted trouble at second crash is exactly 27 s.
two=[(125,1540),(27500,54875),(60500,None)]
write('good-first-grace-and-cap','PASS',
      'Long 0 finishes after 25 but before 35. Third recovery waits 34 s of a 35 s cap and completes in the extension.',
      three,79500,grace)
write('good-age-crosses-occurrences','PASS',
      'Second recovery starts 26 counted seconds after the interruption. Its 27 s allowance survives due 0 succeeding on recovery.',
      two,63500)
write('bad-single-interruption','FAIL',
      'Only due 0 interrupted. A 9.375 s outage and two legal waits let the next first launch occur after the repair. F requires two distinct interrupted dues.',
      [(125,35350),(60300,None)],63500,down=9375)
write('bad-first-start','FAIL',
      'Due 4 is ready at 4 but first launched at 29.6. Its own subsequent recovery is timely.',
      [(125,1540),(29600,55975),(60500,None)],63500)
write('bad-counted-clock','FAIL',
      'A 27.2 s recovery delay exceeds 27 counted seconds although the wall-clock interval between crashes is 27.375.',
      [(125,1540),(27500,56075),(60500,None)],63500)
write('bad-recovery-cap','FAIL',
      'The recovery of due 16 launches 36 counted seconds after interruption. Trouble is 39.25 but capped at 35.',
      three[:2]+[(40125,77500)],79700,grace)
write('bad-first-after-window','FAIL',
      'Due 40 first becomes ready at 43.04 and starts at 79.5, beyond 35 s. Evaluate this pending first launch past second 60.',
      three[:2]+[(40125,41540),(79500,None)],81500,grace)
write('bad-long-first','FAIL',
      'The first long result is saved after second 35. The second remains within 55.',
      three,79500,{(0,1):6040,(0,2):25200})
write('bad-long-second','FAIL',
      'The long job due at 30 is interrupted at 41.125 and completes after 55 but before 65.',
      three,79500,{(30000,0):32200,(30000,1):45300})
