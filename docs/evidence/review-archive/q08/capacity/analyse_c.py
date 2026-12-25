"""Q08-31. Reconstruct C using the observer records. Times are seconds relative to first due."""
import sys,json,math,csv,collections,datetime
from pathlib import Path
from contextlib import ExitStack
from collections import Counter
from datetime import datetime,timezone

def sec(ms): return ms/1000
def fmt(ts): return '-' if ts is None else f'{ts:.6f}'
def iso(ms): return datetime.fromtimestamp(ms/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
short=[f'short{i}' for i in range(1,7)]
long=['long1','long2']
def read_cases():
    for label,f in [('old-fail','C'),('old-pass','C-repeat1')]:
        yield label,json.loads(Path('original',f+'.json').read_text())
    for f in sorted(Path('observations').glob('C-repeat*/metadata.json')):
        meta=json.loads(f.read_text())
        assert meta['clean'] and meta['exit_code']==0
        data=json.loads((f.parent/'out.jsonl').read_text())
        assert 'error' not in data,data
        yield f.parent.name[len('C-repeat'):],data

def run(out):
    out.mkdir()
    with ExitStack() as files:
        def writer(name,*title):
            dst=files.enter_context((out/(name+'.tsv')).open('x'))
            w=csv.writer(dst,delimiter='\t',lineterminator='\n')
            w.writerow(title)
            return w.writerow
        counts=writer('counts','run','verdict','by40_short1_to_6','seventh_first_http_short1_to_6','max_upper7','long1_upper','long2_upper','kill_count','max_restart')
        seven=writer('sevenths','run','schedule','definite','possible','due7','ledger_S','ledger_E','last_send_without','first_response_with','max_E_or_send','next_accepted_if_any','post_restart_success')
        timeline=writer('timeline','run','time','record','schedule','due','detail')
        priority=writer('priority','run','after_kill_target','short','next_due','accepted','prior_ended','short_rank','long1_rank','long2_rank','predict','observed','outcome')
        order=writer('order','run','round_start','long_begun','earliest_short','last_short_end','free_schedules_reaccepted_by','short_names_in_start_order','missing')
        values=[]; distributions=Counter()
        for label,r in read_cases():
            assert r['kind']=='C'
            base=1000*r['anchor']
            H=r['history']
            rel=lambda t:(t-base)/1000
            assert set(H)==set(short+long)
            k=r['kills']
            assert len(k)==len(r['outages'])==7
            events=[]
            for i,(x,(a,b,timeout)) in enumerate(zip(k,r['outages'])):
                assert x['trigger']=='fixed-timer' and x['t']==a and 0<=b-a<=15 and not timeout
                events.extend([(5*(i+1),'kill target','-',0,'not a timestamp for actual death'),
                               (a,'Docker kill returned','-',0,','.join(sorted(x['running']))),
                               (b,'HTTP ready seen','-',0,'not necessarily the first instant of service')])
            accepted={}
            successes={}
            executions={}
            for n in H:
                h=H[n]
                assert h['state']=='active'
                accepted[n]={rel(o['due']):rel(o['accepted']) for o in h['occurrences']}
                explained=[o['due'] for o in h['occurrences']]+h['awaiting']
                for g in h['gaps']:
                    ds=list(range(g['first'],g['last']+1,3000))
                    assert g['count']==len(ds) and g['why']
                    explained.extend(ds)
                assert len(set(explained))==len(explained)
                assert set(range(base,base+62000,3000)).issubset(explained)
                for d,a in accepted[n].items():
                    events.append((a,'accepted',n,d,''))
                launches=[]
                ends=[]
                for line in r['ledger'][n]:
                    tag,d,t=line[:3]
                    stamp=rel(int(t))
                    due=rel(int(d))
                    assert stamp>=due
                    if tag=='S':
                        expect=iso(int(d))
                        assert line[3:]==[n+'/'+expect,expect]
                        launches.append((due,stamp))
                    else:
                        assert tag=='E' and line[3]=='0'
                        ends.append((due,stamp))
                    events.append((stamp,tag,n,due,'' if tag=='E' else line[3]))
                attempts=h['attempts']
                assert len(launches)==len(attempts),(label,n,len(launches),len(attempts))
                saved=[]
                executions[n]=[]
                for (d,s),a in zip(launches,attempts):
                    start=rel(a['begun'])
                    assert rel(a['due'])==d and accepted[n][d]<=start<=s
                    st=a['state']
                    executed_end=rel(a['ended']) if a.get('ended') else None
                    events.append((start,'begun',n,d,st))
                    executions[n].append((start,d,s,executed_end))
                    if st=='success' and start<60:
                        assert a['code']=='exit 0'
                        assert any(o['state']=='success' and rel(o['due'])==d for o in h['occurrences'])
                        end=next(x for q,x in ends if d==q and s<=x<=executed_end)
                        events.append((executed_end,'ended',n,d,'exit 0'))
                        key=f'{n}:{int(d)}'
                        lo,hi=r['brackets'][key]
                        assert lo<=hi and end<=hi and executed_end<=hi
                        events.extend([(lo,'poll sent',n,d,'last successful read without result'),
                                       (hi,'poll received',n,d,'first successful read with result')])
                        saved.append((max(lo,end,executed_end),hi,d,s,end,lo))
                successes[n]=sorted(saved)
            for t,what,n,d,detail in sorted(events):
                timeline([label,fmt(t),what,n,f'{d:g}' if n!='-' else '-',detail])
            counts_lower=[];counts_upper=[];seven_hi=[]
            for n in short:
                xs=successes[n]
                certain=sum(hi<=40 for _,hi,*_ in xs)
                possible=sum(lo<=40 for lo,*_ in xs)
                counts_lower.append(certain);counts_upper.append(possible)
                if len(xs)>=7:
                    lower,upper,d,s,end,rawlo=xs[6]
                    seven([label,n,certain,possible,int(d),fmt(s),fmt(end),fmt(rawlo),fmt(upper),fmt(lower),
                           fmt(min((x for q,x in accepted[n].items() if q>d),default=None)),'yes'])
                    seven_hi.append(upper)
                else:
                    seven([label,n,certain,possible,'none'])
                    seven_hi.append(float('inf'))
            lhi=[successes[n][0][1] for n in long]
            assert max(lhi)<=59 and all(successes[n][0][2]==0 for n in long)
            verdict='FAIL' if min(counts_upper)<7 else ('PASS' if min(counts_lower)>=7 else 'INCONCLUSIVE')
            text=''.join(map(str,counts_lower))
            counts([label,verdict,text,' '.join(f'{hi:.6f}' for hi in seven_hi),fmt(max(seven_hi)),*map(fmt,lhi),len(k),fmt(max(b-a for a,b,_ in r['outages']))])
            print(label,verdict,text,','.join(f'{hi:.3f}' for hi in seven_hi))
            if label.isdigit(): values.append((verdict,counts_lower))
            for t in range(0,40,5):
                # Classify by fixed epoch only after verifying actual recorded order below.
                ll=[next(a[0] for a in executions[n] if t<=a[0]<t+5) for n in long]
                done=sorted((x[0],n,x[3]) for n in short for x in executions[n] if t<=x[0]<t+5)
                assert all(z and t<z<t+5 for _,_,z in done)
                assert len(set(n for _,n,_ in done))==len(done)
                assert all(when<max(ll) for when,_,_ in done)
                if t: assert all(start>k[t//5-1]['t'] for start in ll+[x[0] for x in done])
                new_accept=[min(v for v in accepted[n].values() if v>e) for _,n,e in done]
                order([label,t,','.join(fmt(x) for x in ll),fmt(min((s for s,_,_ in done),default=None)),
                       fmt(max((e for _,_,e in done),default=None)),fmt(max(new_accept,default=None)),
                       ','.join(n[-1] for _,n,_ in done),','.join(n[-1] for n in short if n not in {row[1] for row in done})])
                if not t: continue
                prevlong=[max(a[0] for a in executions[n] if a[0]<t) for n in long]
                for n in short:
                    a=next(a for a in executions[n] if a[0]>=t)
                    prior_end=max((x[3] for x in executions[n] if x[0]<t),default=None)
                    due=a[1];accept=accepted[n][due]
                    assert accept<t,(label,n,t,due,accept)
                    rank=max(due,prior_end or 0)
                    predict='yes' if rank<max(prevlong) else 'tie' if rank==max(prevlong) else 'no'
                    observed='yes' if a[0]<t+5 else 'no'
                    ok=predict in ('tie',observed)
                    state='match' if ok else 'exception'
                    distributions[(predict,observed)]+=1
                    priority([label,t,n,int(due),fmt(accept),fmt(prior_end),fmt(rank),*map(fmt,prevlong),predict,observed,state])
        print('new runs',len(values),'verdicts',dict(Counter(v for v,z in values)),'short counts',dict(Counter(i for _,xs in values for i in xs)))
        print('all rank comparisons',dict(distributions))
if __name__=='__main__':
    run(Path(sys.argv[1]))
