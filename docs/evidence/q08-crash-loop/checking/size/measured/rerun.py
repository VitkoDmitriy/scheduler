import importlib.util, json, subprocess as sp, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
A=Path(sys.argv[1]); OUT=Path(__file__).parent
spec=importlib.util.spec_from_file_location('c',str(A.parents[1]/'architect-review/q08/architect-review-q08-cases/cases.py')); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
MAN={'M01','M03','M06','G02'}
def one(row,prog):
    cid,scen,svc,_,rule,exp=row[:6]; d=A/('live' if svc.startswith('live ') else 'ux')/cid
    r=sp.run(['python3','-B',str(prog),str(d),str(A/'review_benign.json')],capture_output=True,text=True,timeout=120)
    L=r.stdout.splitlines(); v=next((l[8:] for l in reversed(L) if l.startswith('VERDICT ')),'CRASH '+(r.stderr.strip().splitlines() or ['?'])[-1][:90])
    return dict(id=cid,exp=exp,act=v,fail=sorted({l.split(' | ')[1] for l in L if l.startswith('FAILED')}),unc=sorted({l.split(' | ')[1] for l in L if l.startswith('UNCLEAR')}),rev=[l for l in L if l.startswith('REVIEW')])
for name,prog in (('new',A/'check.py'),('base',A/'base/check.py')):
    with ThreadPoolExecutor(6) as ex: res=list(ex.map(lambda r:one(r,prog),m.R))
    json.dump(res,open(OUT/f'{name}.json','w'),indent=1)
    good=[r for r in res if r['act']==r['exp'] or (r['id'] in MAN and r['act']=='review open')]
    print(name,len(res),'right verdict',len(good),'expected',Counter(r['exp'] for r in res))
    print(Counter((r['exp'],r['act'][:70]) for r in res if r not in good))
    print([ (r['id'],r['exp'],r['act'][:12]) for r in res if r not in good])
    if name=='new':
        only=defaultdict(list)
        for r in res:
            f=r['fail'] if r['act']=='failed' else r['unc'] if r['act']=='inconclusive' else []
            if len(f)==1: only[f[0]].append(r['id'])
        for k,v in sorted(only.items()): print('  only',k,v)
