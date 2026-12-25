"""Q08-30. Independent single-fact test cases for criterion v7.1. No checker dependency."""
from pathlib import Path
from extra import extra,extra_bases
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
import argparse,hashlib,json,random,sys,time

HERE=Path(__file__).resolve().parent
SEED=8030
P,F,I='PASS','FAIL','INCONCLUSIVE'
ID='Healthy limits / identity, overlap and continuity'
SAVE='Measuring / ledger, HTTP and durability'
COVER='Healthy limits / every due time explained'
HOLD='Who caused the crash? / visible protective wait'
CLOCK='Limit for the culprit / each interruption and restart'
KILL='Workloads / disturbances and triggers'
END='When a run ends / settlement'
OP='Pause and deletion in E'
H='history'
L='ledger'
def iso(ms):
    return datetime.fromtimestamp(ms/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
def encoded(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def adapt(x):
    if isinstance(x,str) and (x=='culprit' or x.startswith(('culprit/', 'culprit:'))): return 'culprit1'+x[7:]
    if isinstance(x,dict): return {adapt(k):adapt(v) for k,v in x.items()}
    if isinstance(x,list): return [adapt(v) for v in x]
    return x
def normalize(r,alternate=False):
    if r['kind']=='B': r=adapt(r)
    r['require_b_alternating']=alternate
    r['kills']=[dict(t=e['at'],trigger=e['trigger'],running=e['running']) for e in r.pop('kill_events')]
    r['hold_samples']=sorted([[t,n,w] for n,rows in r.pop('snapshots_by_schedule').items() for t,w in rows],key=lambda x:x[0])
    return r

# Compound fields below are views of one fact. Do not leave a cached value stale.
def views(r):
    if r.get('culprit_snapshots') is not None:
        r['culprit_snapshots']=[[t,w] for t,n,w in r['hold_samples'] if n==('culprit1' if r['kind']=='B' else 'culprit')]
    e=r.get('e_stats')
    if e:
        e['confirm_latency_s']=None if e['confirmed_at_s'] is None else round(e['confirmed_at_s']-e['req_start_s'],3)
    return r
# One observation supplies two bounds. Upper endpoint is varied alone when possible.
EDGES={'A':('culprit:0',85),'B':('culprit2:0',81),'F':('culprit:44',79),
       'C':('short6:30',40),'D':('long:0',34)}
def inputs():
    bases={}
    for p in sorted((HERE/'seeds').glob('*.json')):
        doc=json.loads(p.read_text())
        assert doc['expected']==P
        bases[p.stem]=views(normalize(doc['record'],p.stem=='B-settled'))
    assert len(bases)==12
    for k in 'ABCDEF':
        d=HERE/'observations'/('C-repeat1' if k=='C' else k)
        assert json.loads((d/'metadata.json').read_text())['exit_code']==0
        for line in (d/'out.jsonl').read_text().splitlines():
            r=json.loads(line)
            assert not r.get('error'),r
            bases['live-'+r['kind']]=views(r)
    assert len(bases)==21
    # Fresh positives from my earlier deliberately uncertain fixtures. Narrow the observation
    # before defining any damage. The later acceptance still permits a save on either side.
    for p in sorted((HERE/'edges').glob('*.json')):
        r=normalize(json.loads(p.read_text())['record'])
        name,limit=EDGES[r['kind']]
        assert r['brackets'][name]==[limit-.03,limit+.07]
        r['brackets'][name][1]=limit-.015
        bases['edge-'+r['kind']]=views(r)
    # Spare capacity in B. A single accepted fast occurrence has no launch until after
    # the 20.5 kill, still saved at 21.76 before the next due. Leave optional cause out.
    r=deepcopy(bases['B-settled'])
    t=r['anchor']*1000
    a=r[H]['fast']['attempts'][10]
    assert a['due']==t+20000 and r['kills'][3]['t']==20.5
    a.update(begun=t+21510,ended=t+21720)
    a.pop('cause')
    r[L]['fast'][20][2]=str(t+21520)
    r[L]['fast'][21][2]=str(t+21720)
    r['brackets']['fast:20']=[21.71,21.81]
    bases['B-prelaunch']=r
    # A second positive with a committed start cut short before the first line.
    r=deepcopy(r)
    r[H]['fast']['attempts'].insert(10,dict(begun=t+20498,due=t+20000,lim=3600000,state='interrupted'))
    bases['B-committed']=r
    for p in sorted((HERE/'priorF').glob('*.json')):
        doc=json.loads(p.read_text())
        assert doc['expected']==P
        r=doc['record']
        if 'kill_events' in r: r=normalize(r)
        else:
            deaths=[]
            for x,due in r['kills']:
                running={}
                last=max([u for d,u,_ in r['outages'] if u<x]+[0])
                for n,lines in r[L].items():
                    seen=[e for e in lines if last<=int(e[2])/1000-r['anchor']<x]
                    if seen and seen[-1][0]=='S': running[n]=int(seen[-1][1])//1000-r['anchor']
                assert running['culprit']==due
                deaths.append(dict(t=x,trigger='culprit',running=running))
            r.update(kills=deaths,k_culprits=1,time_limit_s=20,require_b_alternating=False)
            # This earlier fixture stopped before a durability probe. Script its terminal
            # restart explicitly and close only the attempt still running at that point.
            r['extra_kill_ts']=[round(r['window_end']+.001,3)]
            assert r[H]['culprit']['attempts'][-1]['state']=='running'
            r[H]['culprit']['attempts'][-1]['state']='interrupted'
        bases['F-'+p.stem]=views(r)
    extra_bases(bases,deepcopy)
    return {k:views(r) for k,r in bases.items()}

def fetch(r,p):
    for k in p: r=r[k]
    return r
def apply(r,c):
    z=deepcopy(r)
    path=c['path']
    parent,key=fetch(z,path[:-1]),path[-1]
    assert parent[key]==c['before']
    action=c['op']
    if action=='drop': del parent[key]
    elif action=='double': parent.insert(key,deepcopy(parent[key]))
    elif action=='set': parent[key]=deepcopy(c['value'])
    elif action=='swap':
        q=c['other']
        b,j=fetch(z,q[:-1]),q[-1]
        assert b[j]==c['other_before']
        b[j],parent[key]=parent[key],b[j]
    elif action=='move': fetch(z,c['other']).append(parent.pop(key))
    elif action=='insert':
        parent.insert(key,deepcopy(c['value']))
        # Only one new physical launch, reflected in the observer's derived roster.
        if c.get('roster') is not None: z['kills'][c['roster']]['running']['fast']=20
    else: raise ValueError(action)
    return views(z)
def cases(bases):
    rng=random.Random(SEED)
    rows=[]
    def emit(label,verdict,rule,reason,path,op='set',value=None,other=None,roster=None):
        c=dict(base=b,id=b+'/'+label,op=op,path=path,before=fetch(r,path),expected=verdict,rule=rule,reason=reason)
        if op in ('insert','set'): c.update(value=value)
        if op=='set': assert value!=c['before'],c
        if other is not None: c.update(other=other)
        if op=='swap':
            c.update(other_before=fetch(r,other))
            assert c['before']!=c['other_before']
        if roster is not None: c.update(roster=roster)
        rows.append(c)
    def change(label,path,val,why,rule=ID,expected=F):
        emit(label,expected,rule,why,path,value=val)
    def missing(label,path,why,rule=SAVE,status=F):
        emit(label,status,rule,why,path,op='drop')
    def doubled(label,path,why,rule=ID,expected=F):
        emit(label,expected,rule,why,path,op='double')
    def swap(label,p,q,why,rule=ID):
        emit(label,F,rule,why,p,op='swap',other=q)
    for b,r in sorted(bases.items()):
        k=r['kind'][0]
        t=r['anchor']*1000
        live=b.startswith('live-')
        cut=dict(A=60,B=75,C=62,D=60,E=40,F=60)[k]
        if extra(b,r,change,missing): continue
        if b.startswith('edge-'):
            ident,limit=EDGES[k]
            section={'C':'Healthy limits / seven saves by 40 per short schedule',
                     'D':'Healthy limits / first long by 34 from last kill'}.get(k,END)
            p=['brackets',ident]
            change('clear-early',p+[1],limit-.012,'Both extremes still save on time.',section,P)
            change('uncertain',p+[1],limit+.07,'Save may fall on either side of the decisive boundary.',section,I)
            change('clear-late',p,[limit+.002,limit+.07],'Last successful absence is already beyond the limit.',section)
            if k in 'ABF':
                change('launch-range',p+[1],limit-.002,'Commit precedes the command line by 10 ms. Five seconds can expire between those bounds.',END,I)
            continue
        if b=='B-prelaunch':
            emit('unlaunched',P,ID,'Kill at 20.5 explains a committed attempt that never reached the command.',
                 [H,'fast','attempts',10],op='insert',value=bases['B-committed'][H]['fast']['attempts'][10])
            continue
        if b=='B-committed':
            s=deepcopy(r[L]['fast'][20])
            s[2]=str(t+20499)
            emit('extra-physical',P,ID,'A line before the 20.5 kill documents an extra physical attempt. The recovery keeps the same key.',
                 [L,'fast',20],op='insert',value=s,roster=3)
            continue
        # Stratify by healthy and each suspect. First, middle and last probes vary by seed.
        healthy=[n for n in sorted(r[H]) if not n.startswith('culprit')]
        targets=[rng.choice(healthy)]+[n for n in sorted(r[H]) if n.startswith('culprit')]
        if k=='C': targets=['short6','long2']
        for n in targets:
            h=r[H][n]
            led=r[L][n]
            tag=n+'-'
            root=[H,n]
            alt=next(x for x in sorted(r[H]) if x!=n)
            if h['state']=='active':
                change(tag+'suspended',root+['state'],'paused','Operator did not suspend this schedule.')
            change(tag+'rhythm',root+['period'],h['period']+1000,'Returned rhythm conflicts with registered and observed due times.',COVER)
            eligible=[i for i,a in enumerate(h['attempts']) if a['state']=='interrupted' and a['begun']<t+(cut-1)*1000]
            if eligible:
                i=rng.choice(eligible)
                p=root+['attempts',i]
                change(tag+'still-running',p+['state'],'running','Killed attempt never closed even after restart.')
                change(tag+'false-failure',p+['state'],'failed','Crash charged as command failure.')
                missing(tag+'missing-interruption',p,'Physical killed run erased from history.')
                if 'cause' in h['attempts'][i]:
                    change(tag+'consumed-retry',p+['cause'],'retry','No retry was configured or earned.')
                if n.startswith('culprit'):
                    a=h['attempts'][i]
                    si=next((j for j,e in enumerate(led) if e[0]=='S' and int(e[1])==a['due'] and int(e[2])>=a['begun']),None)
                    if si is not None:
                        change(tag+'killed-key',[L,n,si,3],led[si][3]+'-stale','Killed run alone received the wrong key.')
                        change(tag+'killed-iso',[L,n,si,4],iso(a['due']+h['period']),'Killed run received next due time.')
            ok=[i for i,a in enumerate(h['attempts']) if a['state']=='success' and
                a['ended']<t+1000*r['window_end'] and n+':'+str((a['due']-t)//1000) in r['brackets']]
            if not ok: continue
            i=rng.choice(ok)
            a=h['attempts'][i]
            due=a['due']
            j=next(j for j,o in enumerate(h['occurrences']) if o['due']==due)
            o=h['occurrences'][j]
            ident=n+':'+str((due-t)//1000)
            lo,hi=r['brackets'][ident]
            ei=max(j for j,e in enumerate(led) if e[0]=='E' and int(e[1])==due)
            si=max(j for j,e in enumerate(led[:ei]) if e[0]=='S' and int(e[1])==due)
            start,end=led[si],led[ei]
            s,e=[L,n,si],[L,n,ei]
            u,v=root+['occurrences',j],root+['attempts',i]
            missing(tag+'end-without-start',s,'Completed command has no matching launch in a complete ledger.')
            missing(tag+'result-without-end',e,'Durable success has no matching end in a complete ledger.')
            doubled(tag+'two-starts',s,'Concurrent repeated physical launch.')
            doubled(tag+'two-ends',e,'Two distinct command ends for one uninterrupted launch.',SAVE)
            emit(tag+'wrong-owner',F,SAVE,'End written to another schedule.',e,op='move',other=[L,alt])
            change(tag+'key',s+[3],alt+'/'+start[4],'Same time, another schedule’s key.')
            change(tag+'iso',s+[4],iso(due+h['period']),'Wrong SCHEDULER_DUE_TIME despite correct key.')
            change(tag+'start-due',s+[1],str(due+h['period']),'Physical start attributed to another due time.')
            change(tag+'end-due',e+[1],str(due+h['period']),'Wrong occurrence credited with the end.',SAVE)
            change(tag+'early-start',s+[2],str(due-500),'Physical start before due time.')
            change(tag+'late-start',s+[2],str(int(end[2])+100),'Launch after its end.')
            change(tag+'early-end',e+[2],str(int(start[2])-100),'End before launch.',SAVE)
            change(tag+'late-end',e+[2],str(t+round(hi*1000)+500),'Command still running after its success was read.',SAVE)
            change(tag+'exit',e+[3],'1','Failed command reported successful.',SAVE)
            change(tag+'row-type',e+[0],'S','A second start in place of an end.',SAVE)
            if live:
                change(tag+'no-key',s+[3],'','Missing external occurrence identity.',ID)
                change(tag+'no-iso',s+[4],'','Command received no due time.',ID)
                # Actual prior ledger, same workload and schedule. Keep its absolute identity.
                prev=(HERE/'previous'/r['kind']/n).read_text().splitlines()
                donor=rng.choice([x.split() for x in prev if x.startswith('S ')])
                change(tag+'old-run-key',s+[3],donor[3],'Key from the archived control instead of this run.')
            missing(tag+'undurable',v,'Success visible before restart missing afterwards.')
            doubled(tag+'duplicate-success',v,'Two saved successful attempts with one physical end.')
            missing(tag+'no-acceptance',u,'Started work missing its occurrence.',COVER)
            doubled(tag+'double-acceptance',u,'Same due accepted twice.')
            change(tag+'occ-due',u+['due'],due+1,'Occurrence off its schedule grid.',COVER)
            change(tag+'late-acceptance',u+['accepted'],int(start[2])+500,'Command executed before acceptance.')
            change(tag+'early-acceptance',u+['accepted'],due-500,'Future work already accepted.',COVER)
            change(tag+'open-again',u+['state'],'open','Successful occurrence reopened after restart.',SAVE)
            change(tag+'attempt-due',v+['due'],due+h['period'],'Attempt recorded against the wrong occurrence.')
            change(tag+'unearned',v+['state'],'interrupted','A durable success lost on restart.',SAVE)
            change(tag+'no-end-time',v+['ended'],None,'Published success lacks its execution end.',SAVE)
            change(tag+'status',v+['code'],'exit 1','Published exit conflicts with ledger.',SAVE)
            change(tag+'begun-early',v+['begun'],due-500,'Attempt recorded before due.')
            change(tag+'begun-late',v+['begun'],int(end[2])+200,'Attempt recorded after command ended.')
            change(tag+'end-after-read',v+['ended'],t+round(hi*1000)+1000,'End postdates the HTTP response with success.',SAVE)
            if a.get('attempt'):
                change(tag+'fresh-label',v+['attempt'],'28b559cb-2f39-42fb-b6f7-9129bdbc6e05','Opaque attempt ID consistently renamed. Occurrence key untouched.',ID,P)
                if len(h['attempts'])>1:
                    change(tag+'duplicate-id',v+['attempt'],h['attempts'][i-1]['attempt'],'Two different attempts given one identity.',ID)
            if live:
                change(tag+'bad-duration',v+['ran'],-1,'Negative observed duration cannot match the executed command.',SAVE)
                change(tag+'failure-reason',v+['why'],'time limit','Execution succeeded normally. A timeout is an untrue failure reason.',SAVE)
            if 'lim' in a and k=='F':
                change(tag+'timeout',v+['lim'],100,'Recorded execution exceeded the claimed timeout and the fixture specifies 20 s.',KILL)
            if len(ok)>1:
                q=next(idx for idx in ok if idx!=i)
                swap(tag+'swap-ends',v+['ended'],root+['attempts',q,'ended'],'Attempt end timestamps exchanged.',SAVE)
                swap(tag+'swap-dues',v+['due'],root+['attempts',q,'due'],'Exchange attempt ownership while preserving all counts.')
            if eligible:
                swap(tag+'swap-outcomes',v+['state'],root+['attempts',eligible[0],'state'],'Credit the interrupted attempt with the success.',SAVE)
            if hi>lo+.001 and hi+.0001<r['window_end']:
                change(tag+'small-jitter', ['brackets',ident,1],round(hi+.0001,6),'Harmless extra 0.1 ms response latency away from a threshold.',SAVE,P)
        # A new line well after a saved result. Preserve the original legitimate line.
        if b in ('A-settled','B-settled','D-normal','F-settled'):
            line=deepcopy(r[L]['fast'][0])
            assert line[0]=='S' and r['brackets']['fast:0'][1]<.45
            line[2]=str(t+500)
            emit('repeat-after-save',F,ID,'Extra execution after public success and before the first crash.',
                 [L,'fast',2],op='insert',value=line)
        if b in ('A-settled','B-settled','C-pairs','D-normal','F-settled'):
            name='short1' if k=='C' else 'fast'
            # Missing one specific physical result, identified independently of any count.
            z=next(i for i,x in enumerate(r[H][name]['attempts']) if x['state']=='success')
            cp=[H,name,'attempts',z]
            change('no-code',cp+['code'],None,'Successful completion lost its observed exit code.',SAVE)
        if b in ('A-running-good','B-running-good','F-running-good'):
            name='culprit2' if k=='B' else 'culprit'
            pos=r['at_cutoff'][name]['due']
            j=next(i for i,a in enumerate(r[H][name]['attempts']) if a['due']==pos and a['state']=='success')
            missing('in-flight-record-lost',[H,name,'attempts',j],
                    'Running at repair. HTTP success disappeared from history after the restart.',END)
        if b=='F-first-saved':
            # One delayed first attempt. An announcement of a retry is observably wrong.
            z=next(i for i,(_,who,w) in enumerate(r['hold_samples']) if who=='culprit' and w['due']==t+40000)
            change('first-called-recovery',['hold_samples',z,2,'next'],'recovery',
                   'No command has attempted due 40. Recovery of due 16 was saved.',HOLD)
        # Probe the explanation separately from the aggregate success count.
        for n in sorted(r[H]):
            h=r[H][n]
            if h['gaps'] and (n in targets or n.startswith('culprit') or not any(x['gaps'] for x in [r[H][q] for q in targets])):
                i=next((j for j,g in enumerate(h['gaps']) if g['first']<t+cut*1000),None)
                if i is not None:
                    p=[H,n,'gaps',i]
                    g=fetch(r,p)
                    tag=n+'-gap-'
                    missing(tag+'lost',p,'Dates skipped without an explanation.',COVER)
                    doubled(tag+'twice',p,'Same dates accounted for twice.',COVER)
                    change(tag+'first',p+['first'],g['first']-h['period'],'Range now includes another due time.',COVER)
                    change(tag+'last',p+['last'],g['last']+h['period'],'Range now includes another due time.',COVER)
                    change(tag+'count',p+['count'],g['count']+1,'Count disagrees with the endpoints and period.',COVER)
                    change(tag+'silent',p+['why'],'','Skipped without reason.',COVER)
                    if h['state']=='active':
                        change(tag+'false',p+['why'],'deleted','Reported deletion of a continuously active schedule.',COVER)
                    if 'sched' in g:
                        change(tag+'owner',p+['sched'],next(q for q in r[H] if q!=n),'Explanation identifies another schedule.',COVER)
            if h['awaiting']:
                p=[H,n,'awaiting',0]
                if h['awaiting'][0]<t+1000*cut:
                    missing(n+'-forgotten',p,'Due time neither accepted nor skipped nor still visible.',COVER)
                    change(n+'-pending-shift',p,h['awaiting'][0]+1,'Waiting date slipped off the grid.',COVER)
                    doubled(n+'-pending-twice',p,'Waiting list counts a due time twice.',COVER)
        # Ownership and cause are independent of totals. Kill observers may be incomplete.
        q=r['kills']
        idx=next((i for i,x in enumerate(q) if x['running']),0)
        p=['kills',idx]
        ev=q[idx]
        missing('missing-kill',p,'A required disturbance is undocumented. Repeat before judging this service.',KILL,I)
        doubled('duplicate-kill',p,'Two identical observer rows describe the same death. No second restart or timer.',KILL,P)
        change('impossible-kill',p+['t'],-1.0,'Stimulus predates the workload and cannot establish this run.',KILL,I)
        if k in 'ABF' or k=='E':
            # Missing attribution leaves the mandatory observer record incomplete. An
            # independently derived unique trigger can be reported as an alternative repair.
            missing('missing-trigger',p+['trigger'],'Observer did not identify the triggering timer.',KILL,I)
            change('wrong-trigger',p+['trigger'],'fast','Healthy schedule never had a kill timer. Invalid stimulus report.',KILL,I)
        if ev['running']:
            n=sorted(ev['running'])[0]
            missing('absent-witness',p+['running',n],'The required observer roster omits a running victim.',KILL,I)
            change('wrong-running-due',p+['running',n],ev['running'][n]+1,'Roster reports an impossible due time. Cannot trust this injection.',KILL,I)
        if k=='B':
            if r['require_b_alternating']:
                emit('trigger-swap',I,KILL,'Swap the timers at 4.5 and 7 while counts stay identical. The injections no longer match the ledger.',
                     ['kills',1,'trigger'],op='swap',other=['kills',2,'trigger'])
            if b=='B-first-only':
                change('both-required',['require_b_alternating'],True,'The same ordinary run cannot certify the alternating control.',KILL)
        if r['outages']:
            p=['outages',0]
            a,u,timeout=r['outages'][0]
            missing('missing-restart',p,'The observer lost the restart interval. Cannot certify restart time.',CLOCK,I)
            doubled('same-restart',p,'Two samples of one identical outage count once.',CLOCK,P)
            change('negative-restart',p+[1],a-1,'Observer time goes backwards. Remeasure.',CLOCK,I)
            change('different-death',p+[0],-30,'No matching crash at the observed beginning of the outage.',CLOCK,I)
            change('timeout-flag',p+[2],True,'Observer explicitly reports restart timeout but the timestamps disagree. Invalid evidence.',CLOCK,I)
        if r['extra_kill_ts']:
            missing('missing-durability-restart',['extra_kill_ts',len(r['extra_kill_ts'])-1],
                    'No witness for the final durability restart. Observation incomplete.',SAVE,I)
        samples=r['hold_samples']
        for who in sorted(set(s[1] for s in samples)):
            if not (who in targets or who.startswith('culprit')): continue
            chosen=[i for i,(at,n,w) in enumerate(samples) if n==who and w.get('until') is not None and at<cut]
            if not chosen and k=='C': chosen=[i for i,(at,n,w) in enumerate(samples) if n==who and at<cut]
            if not chosen: continue
            i=chosen[len(chosen)//2]
            p=['hold_samples',i]
            at,n,w=samples[i]
            tag=who+'-wait-'
            change(tag+'why',p+[2,'because'],'','A visible wait lacks a reason.',HOLD)
            change(tag+'blame',p+[2,'because'],'This schedule caused the crash','Status asserts unproven causation.',HOLD)
            change(tag+'next',p+[2,'next'],'retry','No command failure or configured retry exists.',HOLD)
            change(tag+'due',p+[2,'due'],w['due']+1,'Held work does not belong to this schedule grid.',HOLD)
            # Reassign only to a schedule already finished with this due time.
            incompatible=[x for x in sorted(r[H]) if x!=who and
                (x+':'+str((w['due']-t)//1000) in r['brackets'] and
                 r['brackets'][x+':'+str((w['due']-t)//1000)][1]<at)]
            if incompatible:
                change(tag+'owner',p+[1],incompatible[0],'Wait is attributed to a schedule whose result for this date is already saved.',HOLD)
            change(tag+'time',p+[0],-50,'Wait observed before workload. Observer chronology is invalid.',HOLD,I)
            if w.get('until') is not None:
                change(tag+'unannounced',p+[2,'until'],None,'This timetable has a fixed wait but omits its promised end.',HOLD)
                change(tag+'impossible',p+[2,'until'],t+86400000,'Announces a day of protection and starts sooner without a reset.',HOLD)
            doubled(tag+'read-again',p,'Another poll sees the same public state.',HOLD,P)
        if k in 'ABF':
            if r.get('at_cutoff'):
                for who in sorted(r['at_cutoff']):
                    cp=['at_cutoff',who]
                    snap=fetch(r,cp)
                    change(who+'-cutoff-identity',cp+['due'],snap['due']+1,'Repair snapshot invents off-grid owed work.',END)
                    change(who+'-cutoff-before',cp+['accepted'],t+(cut+1)*1000,'An occurrence already seen accepted at repair is accepted only later.',END)
                    if snap['awaiting']:
                        change(who+'-cutoff-stale',cp+['awaiting',0],snap['due'],'Repair snapshot shows accepted work still unaccepted.',END)
                    if snap['phase']=='running':
                        change(who+'-cutoff-state',cp+['phase'],'waiting','In-flight command misreported waiting at repair.',END)
                # The end is a censoring time, not a service timestamp. Test with an
                # independent early-stop example below, not by leaving future facts visible.
            if b=='F-first-saved':
                change('wait-edge',['brackets','culprit:16',0],43.51,
                       'Start at 78.59 to 78.60 can be more or less than 35 s after prior save at 43.51 to 43.95.',CLOCK,I)
                change('wait-too-long',['brackets','culprit:16'],[43.51,43.55],
                       'Even the earliest launch waited over 35 s from the previous save.',CLOCK)
                change('wait-short',['brackets','culprit:16'],[43.8,43.91],
                       'Early exit alone cannot start the clock. The last absence proves the wait short enough.',CLOCK,P)
        if k=='E':
            e=r['e_stats']
            p=['e_stats']
            change('no-confirmation',p+['confirmed_at_s'],None,'Client never received success during the full observation.',OP)
            change('late-confirmation',p+['confirmed_at_s'],e['req_start_s']+15.01,'Receipt over 15 seconds after first send.',OP)
            change('inclusive-limit',p+['confirmed_at_s'],e['req_start_s']+15,'Receipt exactly at the allowed limit. No later launch.',OP,P)
            change('late-reply',p+['confirmed_at_s'],e['confirmed_at_s']+.01,'Successful reply delivered 10 ms later, still in time.',OP,P)
            change('wrong-request',p+['action'],'pause' if e['action']=='delete' else 'delete','The client reports another operation. Wrong fixture.',OP,I)
            change('request-time',p+['req_start_s'],e['confirmed_at_s']+1,'Confirmation before first send. Remeasure.',OP,I)
            change('variant',p+['variant'],'lost-reply' if b.endswith('down') else 'while-down','Wrong client stimulus for the case.',OP,I)
            change('no-retry',p+['attempts'],1,'One failed send cannot also supply a successful repeat.',OP,I)
            change('first-succeeded',p+['first_attempt_failed'],False,'The required unsuccessful first request is unverified.',OP,I)
            change('no-errors',p+['errors_before_confirm'],[],'Client reports a failed first request without its supporting trace.',OP,I)
            if b.endswith('lost'):
                change('no-injection',p+['killed_on_reply'],False,'Required lost response unverified.',OP,I)
                missing('no-lost-kill',['extra_kill_ts',0],'The lost-answer death has no timestamp.',OP,I)
            change('change-lost',[H,'culprit','state'],'active','Confirmed operation disappeared on restart.',OP)
            if e['action']=='delete':
                change('deletion-reason',[H,'culprit','occurrences',0,'reason'],None,'History does not identify deletion as the reason recovery stopped.',OP)
                change('deleted-open',[H,'culprit','occurrences',0,'state'],'open','Interrupted deleted occurrence left open.',OP)
            else:
                change('pause-cancelled',[H,'culprit','occurrences',0,'state'],'unknown','Paused work ceased to be owed.',OP)
        if r.get('last_without'):
            key=sorted(r['last_without'])[0]
            change('false-absence',['last_without',key],r['window_end']+100,
                   'No poll can begin after observation stops. Invalid trace.',SAVE,I)
        if not live and b in ('A-settled','B-settled','C-pairs','D-normal','F-settled'):
            change('wrong-places',['places'],1,'Different capacity invalidates the workload.',KILL,I)
            change('wrong-time-limit',['time_limit_s'],1,'Time limit incompatible with the prescribed workload.',KILL,I)
            change('wrong-count',['k_culprits'],9,'The observer supplies a different number of sources than configured.',KILL,I)
            change('clock-origin',['anchor'],r['anchor']+100,'Wrong observation origin predates or displaces all due times.',KILL,I)
        if b in ('live-E-pause-down','live-E-pause-lost'):
            p=[H,'culprit','waiting']
            if fetch(r,p):
                change('pause-not-visible',p+['because'],'','Reason work is held disappears.',HOLD)
                change('pause-next',p+['next'],'first attempt','Held work was interrupted before the pause.',HOLD)
                change('pause-identity',p+['due'],t+3000,'Held recovery silently replaced by a later due time.',HOLD)
        if b in ('A-settled','B-settled','F-first-saved','D-normal','C-pairs'):
            change('observation-too-short',['window_end'],.5,'Incomplete collection horizon cannot certify the trial.',KILL,I)
    return rows

def scope(c):
    # Corruptions of the observation protocol are a separate diagnostic. They
    # cannot prove a product violation. A collector may reject before judging.
    label=c['id'].split('/')[1]
    if c['rule']==KILL and c['expected']==I: return 'collection'
    if c['expected']==I and c['rule'] in (OP,CLOCK,SAVE,HOLD) and label not in ('within','wait-edge'):
        return 'collection'
    if label.endswith(('-duplicate-id','-bad-duration','-no-end-time','-fresh-label')) or label=='no-code':
        return 'contract'
    if label.startswith(('duplicate-kill','same-restart')): return 'collection'
    return 'history'

def summarize(bases,rows):
    assert len(set(c['id'] for c in rows))==len(rows)
    assert set(bases)==set(c['base'] for c in rows)
    print('seed',SEED,'positive inputs',len(bases),'cases',len(rows))
    for key in ('scope','expected','op','rule'):
        print(key,dict(sorted(Counter(c[key] for c in rows).items())))
    for k in 'ABCDEF':
        print(k,dict(Counter(c['expected'] for c in rows if bases[c['base']]['kind'][0]==k)))
    for group in ('history','collection','contract'):
        print(group,dict(Counter(c['expected'] for c in rows if c['scope']==group)))
def pack(bases):
    rows=cases(bases)
    seen=set()
    out=[]
    for c in rows:
        c['scope']=scope(c)
        # Keep one representative per operation/field, role and workload, plus all
        # narrow boundaries. Keep live and synthetic data as different strata.
        path=c['path']
        n=path[1] if path[0] in (H,L) else ''
        label=c['id'].split('/')[1]
        if n and label.startswith(n+'-'): label=label[len(n)+1:]
        role=n if n.startswith('culprit') else ('long' if n.startswith('long') else 'other')
        b=c['base']
        proj=(b.split('-')[0] if b.startswith(('live-','edge-')) else 'script')
        name=bases[b]['kind']
        if name.startswith('E-') and c['rule']!=OP: name='E'
        if c['scope']=='collection' and label in ('clock-origin','wrong-count','wrong-places','wrong-time-limit','observation-too-short'):
            name='common'
        sig=(proj,name,role,label,c['expected'],c['op'],encoded(path[2:3]))
        if sig not in seen or b.startswith(('receipt-','edge-','B-committed','B-prelaunch','durability')):
            out.append(c)
        seen.add(sig)
    # Always include at least one case from every seed, including equivalent ordinary controls.
    for b in sorted(set(bases)-{r['base'] for r in out}):
        out.append(next(c for c in rows if c['base']==b))
    unique={}
    for c in out:
        key=(c['base'],encoded({k:c.get(k) for k in ('op','path','other','value','roster')}))
        if key in unique:
            assert c['expected']==unique[key]['expected']
        unique[key]=c
    return list(unique.values())

def digest(obj):
    return hashlib.sha256(encoded(obj).encode()).hexdigest()
def export(d,stream=False):
    started=time.monotonic()
    bases=inputs()
    rows=pack(bases)
    if stream:
        frozen=json.loads((d/'bases.json').read_text())
        assert bases==frozen
        assert rows==[json.loads(line) for line in (d/'cases.jsonl').read_text().splitlines()]
        for b,r in sorted(bases.items()):
            print(encoded(dict(id=b+'/unchanged',record=r,expected=P,scope='baseline',reason='Positive prerequisite.')))
        for c in rows:
            print(encoded(dict(id=c['id'],record=apply(bases[c['base']],c),expected=c['expected'],scope=c['scope'],reason=c['reason'])))
        return
    summarize(bases,rows)
    fingerprints={b:digest(r) for b,r in bases.items()}
    hashes=set()
    for c in rows:
        b=c['base']
        after=apply(bases[b],c)
        assert after!=bases[b],c
        key=(b,digest(after))
        assert key not in hashes,c
        hashes.add(key)
    assert fingerprints=={b:digest(r) for b,r in bases.items()}
    d.mkdir()
    (d/'bases.json').write_text(encoded(bases)+'\n')
    (d/'cases.jsonl').write_text(''.join(encoded(c)+'\n' for c in rows))
    with (d/'expected.tsv').open('x') as f:
        print('id','expected','scope','rule','reason',sep='\t',file=f)
        for c in rows: print(*(c[k] for k in ('id','expected','scope','rule','reason')),sep='\t',file=f)
    with (d/'coverage.tsv').open('x') as f:
        print('record.field','op','verdict','scope','count',sep='\t',file=f)
        for k,v in sorted(Counter(('.'.join(str('[]' if isinstance(x,int) else x) for x in c['path']),c['op'],c['expected'],c['scope']) for c in rows).items()):
            print(*k,v,sep='\t',file=f)
    print('validated',len(hashes),'unique deltas, unchanged baselines, seconds',round(time.monotonic()-started,2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--stream',action='store_true')
    args=p.parse_args()
    export(args.folder,args.stream)
