"""A: medium saves at 2.06, next ~27.06. Long still finishes at 24.06. Keep other thresholds."""
from pathlib import Path
from generate import normalize
import json,sys
pre=Path('make_boundaries.py').read_text().split("exec(src)")[0]
exec(pre)
src=src.replace('[0,3000,18000,43000,59400 if cross else 80000]','[2000,37000,61000]').replace('(1000,4000,19000,44000)','(3000,38000)').replace('else down)) for t,_ in crashes]','else 11000 if t==3000 else down)) for t,_ in crashes]')
exec(src)
out=Path('gap-cases')
out.mkdir()
for key,ms,status in [('near',26860,'PASS'),('edge',27060,'INCONCLUSIVE'),('late',27260,'FAIL')]:
    r=normalize(data('A',dict(saves={('medium',12):ms})))
    assert r['outages']==[[3.,14.,False],[38.,39.,False]]
    assert r['brackets']['medium:0']==[2.01,2.11]
    print(key,status,r['brackets']['medium:12'])
    (out/(key+'.json')).write_text(json.dumps(dict(expected=status,reason='Q02-R1 longest gap 25 s. Compare medium 0 and 12 saves.',record=r))+'\n')
