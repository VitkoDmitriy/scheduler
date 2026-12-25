"""Forecast solely from v7.1 and Q02–07. Independent test driver. No evaluator imports."""
from pathlib import Path
from copy import deepcopy
from datetime import datetime,timezone
from collections import Counter
import json,random,hashlib,gzip,signal
signal.alarm(30)
SEED=8039
rng=random.Random(SEED)
b=json.load(open('predictions/bases.json'))
P,F,I='PASS','FAIL','INCONCLUSIVE'
out=gzip.open('paired.jsonl.gz','xt')
index=open('forecast.tsv','x')
seen=set();counts=Counter()
def put(key,expect,reason,r):
    enc=json.dumps(r,sort_keys=True,separators=(',',':'))
    sha=hashlib.sha256(enc.encode()).hexdigest()
    assert sha not in seen,key
    seen.add(sha)
    counts[expect]+=1
    print(key,expect,reason,sha,sep='\t',file=index)
    print(json.dumps(dict(key=key,want=expect,reason=reason,record=r),separators=(',',':')),file=out)
def stamp(ts):
    return datetime.fromtimestamp(ts/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
def segment(base,s,rows,gaps=(),name='fast'):
    # Replace four successive complete dates in a kill-free eight-second span.
    r=deepcopy(b[base])
    a=r['anchor']*1000; z=a+s*1000
    assert not any(s<=k['t']<=s+8 for k in r['kills'])
    h=r['history'][name]
    for k in ('attempts','occurrences'):
        h[k]=[v for v in h[k] if not z<=v['due']<z+8000]
    ll=r['ledger'][name]=[l for l in r['ledger'][name] if not z<=int(l[1])<z+8000]
    for off in range(0,8,2):
        del r['brackets'][name+':'+str(s+off)]
    for d,accept,launch,commit in rows:
        due=z+d
        h['occurrences'].append(dict(due=due,state='success',reason=None,accepted=z+accept))
        h['attempts'].append(dict(due=due,state='success',cause='first',begun=z+launch-10,ended=z+launch+200,code='exit 0',lim=r['time_limit_s']*1000))
        iso=stamp(due)
        ll.extend([['S',str(due),str(z+launch),name+'/'+iso,iso],['E',str(due),str(z+launch+200),'0']])
        r['brackets'][name+':'+str(s+d//1000)]=[s+(commit-60)/1000,s+(commit+40)/1000]
    for d,reason in gaps:
        h['gaps'].append(dict(first=z+d,last=z+d,count=1,why=reason))
    for n,f in [('attempts','begun'),('occurrences','accepted'),('gaps','first')]:h[n].sort(key=lambda x:x[f])
    ll.sort(key=lambda x:int(x[2]))
    return r
for base,options in [('A-settled',[6,8,10,26,28,30,32,34,46,48,50]),('B-settled',[10,12,26,28,30,32,34,36,50,52,54,56,58,60]),('D-normal',[12,14,16,18]),('F-settled',[8,10,12,14,26,28,30,32,34,36,38,50])]:
 for s in rng.sample(options,4):
    v=rng.randint(253,285)
    pk=base[0]+'-'+str(s)+'-'
    def record(what,label,why,rows,miss=None):
        g=[] if miss is None else [(miss,'newer, the one before was unfinished')]
        put(pk+what,label,why,segment(base,s,rows,g))
    # Times are relative milliseconds. Most commands wait 20 ms for their own launch.
    end=[(4000,4000,4020,4260),(6000,6000,6020,6260)]
    first=rng.randint(1860,1960)
    waiting=first+v
    second=(2000,waiting,waiting+20,waiting+v)
    late0=(0,0,first,waiting)
    record('busy',P,'Prior command ends after next date; acceptance waits until saved.',[late0,second]+end)
    record('reserve',F,'Prefetched and durably accepted next date during previous command. Actual launches do not overlap.',[late0,(2000,2000,*second[2:])]+end)
    record('double-book',F,'Two different accepted occurrences physically overlap on one schedule.',[late0,(2000,2000,2020,2260)]+end)
    record('unsaved',F,'Previous E is in, but both next acceptance and start precede last observed absence of previous save.',[(0,0,20,2680),(2000,2020,2040,2300)]+end)
    record('late-save',P,'Previous E is in. Both acceptance and launch wait for a delayed save.',[(0,0,20,2680),(2000,2680,2700,2960)]+end)
    record('uncertain',P,'Acceptance at true save inside poll interval. No external contradiction.',[(0,0,20,2680),(2000,2680,2690,2960)]+end)
    record('skip',P,'One busy period spans two dates. Accept latest and explain the skipped one.',[(0,0,20,4190),(4000,4190,4210,4470),end[1]],2000)
    record('stale',F,'Queued an older date when a newer date was already due. Correct keys, real successful executions and quotas.',[(0,0,20,4190),(2000,4190,4210,4470),end[1]],4000)
    record('vanish',F,'Drop the entire skipped date without an explanation.',[(0,0,20,4190),(4000,4190,4210,4470),end[1]])
    record('future',F,'New date prebooked 350 ms before due. The corresponding physical run also starts early.',[(0,0,20,260),(2000,1650,1670,1930)]+end)
    # All dates remain saved but the first run without a crash repeats before a late save.
    r=segment(base,s,[(0,0,20,1200),(2000,2000,2020,2260)]+end)
    h=r['history']['fast'];key=r['anchor']*1000+s*1000
    a=next(x for x in h['attempts'] if x['due']==key)
    h['attempts'].insert(h['attempts'].index(a),dict(begun=key+10,due=key,state='interrupted',cause='first',lim=a['lim']))
    a.update(begun=key+890,ended=key+1100,cause='recovery')
    l=r['ledger']['fast'];j=next(i for i,x in enumerate(l) if int(x[1])==key)
    l[j+2:j+2]=[l[j][:2]+[str(key+900)]+l[j][3:],['E',str(key),str(key+1100),'0']]
    put(pk+'spurious-recovery',F,'Invented interruption and repeated a completed command without a kill.',r)
# A real completion before death need not be a *saved* result. Vary E separately from the commit.
for base in ['D-normal','A-settled','F-settled','B-settled']:
    k=base[0]; r0=b[base];a=r0['anchor']*1000
    for style in ('unlaunched','hidden','running','lost-result','duplicated-save','skip-recovery','wrong-key'):
        r=deepcopy(r0)
        name='fast'
        h=r['history'][name];l=r['ledger'][name];one=h['attempts'][0]
        initial=rng.randint(718,787)
        reboot=round(r['outages'][0][1]*1000)
        second=reboot+40
        if style=='unlaunched':
            initial=998
        elif style in ('running','wrong-key'):initial+=119
        pre=dict(due=a,begun=a+initial-2,lim=one['lim'],cause='first',state='interrupted')
        h['attempts'].insert(0,pre)
        one.update(begun=a+second-10,ended=a+second+200,cause='recovery')
        l[0][2]=str(a+second);l[1][2]=str(a+second+200)
        r['brackets']['fast:0']=[(second+188)/1000,(second+288)/1000]
        if style!='unlaunched':
            l.insert(0,l[0][:2]+[str(a+initial)]+l[0][3:])
            if initial+200<1000:l.insert(1,['E',str(a),str(a+initial+200),'0'])
            else:r['kills'][0]['running'][name]=0
        if style=='duplicated-save':
            r['brackets']['fast:0']=[(initial+191)/1000,(initial+210)/1000]
        if style=='wrong-key':l[1][3]='fast/'+stamp(a+2000)
        if style=='hidden':h['attempts'].pop(0)
        if style=='skip-recovery':del l[2]
        # The clocks of A,B,F: next date 2 is past when 0 succeeds. Re-admit after save.
        if reboot==2000:
            h['occurrences'][1]['accepted']=a+second+240
            h['attempts'][2].update(begun=a+second+250,ended=a+second+460)
            l[-len(l)+next(j for j,x in enumerate(l) if x[0]=='S' and int(x[1])==a+2000)][2]=str(a+second+260)
            next(x for x in l if x[0]=='E' and int(x[1])==a+2000)[2]=str(a+second+460)
            r['brackets']['fast:2']=[(second+450)/1000,(second+550)/1000]
        reason={'unlaunched':'Commit immediately before death without a physical start.','running':'Legitimate interrupted physical attempt and successor.','lost-result':'Physical end without a durable result before the crash, recovery owes same key.','duplicated-save':'Already visible success repeated on recovery.','wrong-key':'Recovery delivers wrong key.','hidden':'Drop the interrupted attempt from durable history despite S.','skip-recovery':'S from old life cannot justify a second E after restart.'}
        put(k+'-life-'+style,P if style in ('unlaunched','running','lost-result') else F,reason[style],r)
# UTC changes, IDs and poll multiplicity should not alter any outcome.
for name in sorted(b):
    if not (name.startswith('live-') or name in ('D-normal','F-settled','A-settled','B-settled','C-pairs')):continue
    r=deepcopy(b[name])
    for h in r['history'].values():
        for a in h['attempts']:
            if 'attempt' in a:a['attempt']='%032x'%rng.getrandbits(128)
    for k in ('culprit_snapshots','hold_samples'):
        if r.get(k):r[k]=[x for x in r[k] for _ in range(rng.choice((1,2,3)))]
    if r!=b[name]:put(name+'-polls',P,'Opaque IDs and repeated reads of the same hold carry no extra executions.',r)
    r=deepcopy(b[name]); shift=rng.randrange(1,450)*86400000
    def roll(v):
        if isinstance(v,dict):return {k:roll(x) for k,x in v.items()}
        if isinstance(v,list):return [roll(x) for x in v]
        if isinstance(v,int) and v>1000000000000:return v+shift
        return v
    r=roll(r);r['anchor']+=shift//1000
    for nm,ls in r['ledger'].items():
        for l in ls:
            for j in [1,2]:l[j]=str(int(l[j])+shift)
            if l[0]=='S':l[4]=stamp(int(l[1]));l[3]=nm+'/'+l[4]
    put(name+'-dates',P,'All absolute times, keys and ledger dates translated by whole UTC days.',r)
out.close();index.close();print(SEED,counts,len(seen))
