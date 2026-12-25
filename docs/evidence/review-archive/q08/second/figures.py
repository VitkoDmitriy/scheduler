"""Compute physical ledgers and report conservatively what cannot be derived from those ledgers."""
from pathlib import Path
import json,statistics,collections,csv,sys
from datetime import datetime,timezone
from generate import apply
def read(p):return list(map(json.loads,open(p)))
def periods(n,kind):
    if kind=='C':return 3
    if n.startswith('culprit'):return 4 if kind=='F' else 3
    return dict(long=30,fast=2,medium=6)[n]
def physical(lines,a,t):
    return [(int(l[1])-a)//1000 for l in lines if l[0]=='S' and int(l[2])-a<=t*1000+1e-5]
def extra(x):return len(x)-len(set(x))
def verify(rows,a,n,p):
    errors=[]
    for l in rows:
        if l[0]=='S':
            stamp=datetime.fromtimestamp(int(l[1])/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
            if (int(l[1])-a)%(1000*p) or l[3]!=n+'/'+stamp or l[4]!=stamp:errors.append(l)
    return len(errors)
def csvout(path,names):
    out=csv.writer(open(path,'w'),delimiter='\t',lineterminator='\n')
    out.writerow(names.split())
    return out
def rounding(x):
    return round(x,3) if x is not None else ''
def summary(d):
    return [rounding(stat(d)) if d else '' for stat in [statistics.median,max]]
def archived():
    b=json.load(open('predictions/bases.json'))
    tests=read('baseline.jsonl')
    c=next(c for c in read('predictions/cases.jsonl') if c['id']=='B-committed/extra-physical')
    b[c['id']]=apply(b[c['base']],c)
    tests.append(next(y for y in read('mutations.jsonl') if y['id']==c['id']))
    table=csvout('recorded.tsv','history schedule starts extra total_rep extra_rep saves_definite saves_possible saves_rep delay_n median_hi max_hi median_rep max_rep skips skips_rep flags')
    tally=collections.Counter()
    for t in tests:
        id=t['id'];r=b[id];a=r['anchor']*1000;w=r['window_end']
        for n,h in r['history'].items():
            m=t['result']['metrics'][n]
            p=periods(n,r['kind'])
            seq=physical(r['ledger'][n],a,w)
            assert not verify(r['ledger'][n],a,n,p)
            ended={int(l[1]) for l in r['ledger'][n] if l[0]=='E' and l[3]=='0'}
            good={(o['due']-a)//1000 for o in h['occurrences'] if o['state']=='success' and o['due'] in ended and (o['due']-a)//1000 in seq}
            bounds={ds:r['brackets'].get(n+':'+str(ds)) for ds in good}
            certain=sum(bool(pair and pair[1]<=w) for pair in bounds.values())
            intervals=[round(pair[1]-ds,3) for ds,pair in bounds.items() if pair]
            # Count grid points independently instead of trusting the returned gap count.
            sk={d for d in range(0,int(w)+1,p) if any(g['first']<=a+d*1000<=g['last'] for g in h['gaps'])}
            rep=[rounding(m[k]) for k in ['delay_p50_s','delay_max_s']]
            flags=[]
            if len(seq)!=m['total_attempts'] or extra(seq)!=m['additional_attempts']:flags.append('physical')
            if len(good)!=m['saved_count']:flags.append('result')
            if certain!=len(good):flags.append('edge')
            if len(intervals)!=len(good):flags.append('partial')
            if len(sk)!=m['skipped_count']:flags.append('skip')
            if summary(intervals)!=rep:flags.append('delay')
            tally.update(flags+['rows'])
            table.writerow([id,n,len(seq),extra(seq),m['total_attempts'],m['additional_attempts'],certain,len(good),m['saved_count'],len(intervals),*summary(intervals),*rep,len(sk),m['skipped_count'],','.join(flags)])
    print('archived',tally)
def live():
    table=csvout('live.tsv','suite mode kind status schedule end starts_L starts_U total_rep extra_L extra_U extra_rep unique_E0 saves_rep skips_holes skips_max skips_rep median_end_min max_end_min median_rep max_rep flags')
    tally=collections.Counter()
    for folder in ['defects0','B1','C2','D3','pause4','pause5','pause6','F7','calm8']:
        d=Path(folder)
        if not (d/'metadata.json').exists():continue
        codes=[]
        for idx,x in enumerate(read(d/'out.jsonl')):
            dir_=next((d/'ledger').glob(str(idx)+'-*'))
            led={f.name:[l.split() for l in f.read_text().splitlines()] for f in dir_.iterdir() if f.is_file()}
            a=min(int(l[1]) for ls in led.values() for l in ls if l[0]=='S')
            w=x['window_end_s']
            codes.append(x['kind']+' '+x['mode']+' '+x['status'])
            for n,m in x['metrics'].items():
                p=periods(n,x['kind']);lines=led.get(n,[])
                lo=physical(lines,a,w-.050001);hi=physical(lines,a,w+.050001)
                alerts=[]
                if verify(lines,a,n,p):alerts.append('key')
                if not(len(lo)<=m['total_attempts']<=len(hi) and extra(lo)<=m['additional_attempts']<=extra(hi)):alerts.append('physical')
                elif lo!=hi:alerts.append('edge')
                # Independent upper bound. An exit by itself does not establish a persisted result.
                e={}
                for l in lines:
                    if l[0]=='E' and l[3]=='0':
                        ds=(int(l[1])-a)//1000
                        if ds in hi:e[ds]=min(e.get(ds,float('inf')),(int(l[2])-int(l[1]))/1000)
                if len(e)<m['saved_count']:alerts.append('unsupported-save')
                if len(e)>m['saved_count']:alerts.append('unsaved-or-edge')
                holes=len(set(range(0,max(lo,default=0),p))-set(hi))
                maxsk=len(set(range(0,int(w+.051)+1,p))-set(lo))
                if not holes<=m['skipped_count']<=maxsk:alerts.append('gap')
                min_d=summary(sorted(e.values())[:m['saved_count']])
                measured=[rounding(m[k]) for k in ['delay_p50_s','delay_max_s']]
                if any(b!='' and (v=='' or v+.003<b) for b,v in zip(min_d,measured)):alerts.append('delay-coverage')
                tally.update(alerts+['rows'])
                table.writerow([folder,x['mode'],x['kind'],x['status'],n,w,len(lo),len(hi),m['total_attempts'],extra(lo),extra(hi),m['additional_attempts'],len(e),m['saved_count'],holes,maxsk,m['skipped_count'],*min_d,*measured,','.join(alerts)])
        print(folder,len(codes),', '.join(codes))
    print('live',tally)
if __name__=='__main__':archived();live()
