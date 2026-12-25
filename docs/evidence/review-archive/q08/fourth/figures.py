"""Independent physical counts, exit cohorts, and persistence intervals. No evaluator imports."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
from statistics import median
import json,csv,signal,bisect,sys
signal.alarm(25)
span=dict(A=60,B=75,C=62,D=60,E=40,F=60)
def paths(which):return sorted(Path(which).glob('*/*/record.json') if which!='live' else Path('.').glob('*/ledger/*/record.json'))
def calc(which):
    output=open(which+'-figures.tsv','w')
    issues=open(which+'-differences.txt','w')
    evidence=open(which+'-ledger.tsv','w')
    print('id','schedule','before_or_at_cut','after','physical_E0','file_tail','pre_repeats','post_repeats','utc_and_key_errors',sep='\t',file=evidence)
    cnt=Counter()
    extra=defaultdict(list)
    allfiles=paths(which)
    replayed={row['path']:row['v'] for row in map(json.loads,open(which+'.jsonl'))}
    for p in allfiles:
        doc=json.load(open(p)); r=doc['record']
        out=doc['verdict'] if not replayed else replayed[str(p)]
        ncase=p.parent.parent.name+'/'+p.parent.name if which!='live' else p.parents[2].name+'/'+p.parent.name
        kind=r['kind'];anchor=r['anchor']*1000
        kill=sorted([x['t'] for x in r['kills']]+r['extra_kill_ts'])
        def rel(ms):return (int(ms)-anchor)/1000
        def life(x):return bisect.bisect_left(kill,x)
        w=r['window_end'];cut=span[kind[0]]
        for n,h in r['history'].items():
            cnt['schedules']+=1
            ll=r['ledger'][n]; raw=[row.split() for row in (p.parent/n).read_text().splitlines() if row]
            if raw[:len(ll)]!=ll:cnt['file-mismatch']+=1;print(ncase,n,'file-mismatch',file=issues)
            if len(raw)>len(ll):
                cnt['longer-file']+=1
                if any(rel(e[2])<=w for e in raw[len(ll):]):cnt['late-file-in-window']+=1
            lines=[(l[0],rel(l[1]),rel(l[2]),l[3]) for l in ll]
            starts=sorted((t,d) for z,d,t,_ in lines if z=='S' and t<=w)
            seen=set();extras=[];begins=defaultdict(list)
            badkeys=0
            for t,d in starts:
                if d in seen:extras.append(t)
                seen.add(d)
                begins[d,life(t)].append(t)
            for l in ll:
                if l[0]!='S' or rel(l[2])>w:continue
                stamp=datetime.fromtimestamp(int(l[1])/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
                if l[4]!=stamp or l[3]!=n+'/'+stamp or rel(l[1])%(h['period']/1000)!=0:badkeys+=1
            cnt['keys']+=badkeys
            exits=defaultdict(list)
            for z,d,t,code in lines:
                if z=='E' and code=='0' and any(x<=t for x in begins[d,life(t)]): exits[d,life(t)].append(t)
            print(ncase,n,sum(t<=cut for t,d in starts),sum(t>cut for t,d in starts),sum(map(len,exits.values())),len(raw)-len(ll),sum(t<=cut for t in extras),sum(t>cut for t in extras),badkeys,sep='\t',file=evidence)
            decisions=defaultdict(list);saved=[]
            for att in h['attempts']:
                d,b=rel(att['due']),rel(att['begun'])
                if b>w:continue
                decisions[d,life(b)].append(b)
                if att['state']!='success':continue
                ee=exits.get((d,life(b)))
                if not ee:cnt['unwitnessed']+=1; print(ncase,n,'success-no-E',d,b,file=issues);continue
                e=max(ee)
                tag=n+':'+str(int(d))
                bracket=r['brackets'].get(tag)
                lower=max(e,rel(att['ended']),bracket[0] if bracket else r['last_without'].get(tag,0))
                upper=min([bracket[1] if bracket else 1e9]+[q for q in kill if q>=e]+[rel(o['accepted']) for o in h['occurrences'] if rel(o['due'])>d])
                if lower>upper+.002:cnt['empty-interval']+=1;print(ncase,n,'empty-interval',d,lower,upper,file=issues)
                bs = (max(e,bracket[0]),bracket[1]) if bracket else (max(e,r['last_without'].get(tag,0)),min([q for q in kill if q>w]+[float('inf')]))
                saved.append((e,d,bracket,lower,upper,bs))
            unc=[]
            for ident,seq in decisions.items():
                k=len(seq)-len(begins[ident])
                if k>0:unc+=sorted(seq)[-k:]
            skips=set()
            for gap in h['gaps']:
                skips.update(rel(m) for m in range(gap['first'],gap['last']+1,h['period']))
            for group in ('metrics','settlement_metrics'):
                if group not in out:continue
                is_base=group=='metrics'
                tag='common' if is_base else 'extension'
                def included(t):return 0<=t<=min(cut,w) if is_base else cut<t<=w
                pc=sum(included(t) for t,d in starts)
                u=sum(map(included,unc))
                from itertools import combinations
                def fits(bounds):
                    lo,hi=bounds
                    return (included(lo) and included(hi),lo<=min(cut,w) if is_base else hi>cut and lo<=w)
                observed=[((round(bs[0]-d,3),round(bs[1]-d,3)) if br else None,fits(bs),fits((lo,hi))) for e,d,br,lo,hi,bs in saved]
                fixed=[x for x,(f,pos),_ in observed if f]
                vary=[x for x,(f,pos),_ in observed if not f and pos]
                sets=[fixed+list(combo) for i in range(len(vary)+1) for combo in combinations(vary,i)]
                measured=dict(physical_starts=pc,additional_attempts=sum(map(included,extras)),uncertain_attempts=u,total_attempts=u+pc,skipped_count=sum(map(included,skips)))
                for k,fun in [('saved_count',len),('delay_n',lambda s:len(s)-s.count(None)),('delay_censored',lambda s:s.count(None))]:
                    limits=sorted(set(map(fun,sets)))
                    measured[k]=limits[0] if len(limits)==1 else [limits[0],limits[-1]]
                for lbl,op in [('p50',median),('max',max)]:
                    for j,sfx in enumerate(('_lo_s','_s')):
                        vals=[op([x[j] for x in s if x]) for s in sets if any(s)]
                        measured['delay_'+lbl+sfx]=round((min,max)[j](vals),3) if vals else None
                low=sum(f for _,_,(f,pos) in observed)
                high=sum(pos for _,_,(f,pos) in observed)
                got=out[group][n]
                diff={k:(v,got.get(k)) for k,v in measured.items() if v!=got.get(k)}
                if diff:print(ncase,n,tag,'DIFF',diff,file=issues);cnt['different']+=1
                if low!=got['saved_count_min'] or high!=got['saved_count_max']:
                    print(ncase,n,tag,'TIGHTER',low,high,got['saved_count'],file=issues);cnt['tighter']+=1
                if low!=high:cnt['uncertain-save-count']+=1
                if not cnt['rows']:print('case','schedule','interval',*measured.keys(),'min_saves','max_saves','differences',sep='\t',file=output)
                print(ncase,n,tag,*measured.values(),low,high,str(diff),sep='\t',file=output)
                cnt['rows']+=1;cnt['start-lines']+=pc;cnt['repeats']+=measured['additional_attempts']
    print(which,len(allfiles),dict(cnt))
    output.close();issues.close();evidence.close()
if __name__=='__main__':calc(sys.argv[1])
