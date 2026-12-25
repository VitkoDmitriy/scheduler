import json,glob,sys
sys.path.insert(0,'source')
from judge import judge
from copy import deepcopy
f=open('direct.jsonl','x')
def test(name,r,expected='FAIL'):
 result=judge(r)
 print(json.dumps(dict(name=name,want=expected,record=r,observed=result)),file=f)
 print(name,expected,result['status'],*[v[:2] for k,v in result.items() if (k.endswith('failures') or k=='inconclusive') and v])
def read(path):return json.load(open(glob.glob(path+'/record.json')[0]))['record']
c=read('submitted/C/0*')
z=c['anchor']*1000
print(c['brackets']['short1:0'],[a for a in c['hold_samples'] if a[1]=='short1' and 6<a[0]<7])
test('baseline',c,'PASS')
for name,t in [('same-interval',6601),('four-ms-early',6587),('status-early',6980)]:
 r=deepcopy(c);r['history']['short1']['occurrences'][1]['accepted']=z+t
 test(name,r,'PASS' if t==6601 else 'FAIL')
r=deepcopy(c);r['history']['short1']['attempts'][0].update(ended=z+6648,ran=560);test('delayed-exit-callback',r)
r=deepcopy(c);r['history']['short1']['occurrences'][1]['accepted']=z+6598
# status response reports the new open occurrence. Its attempts list still lacks the older result.
w=next(a for a in r['hold_samples'] if a[1]=='short1' and 6<a[0]<7)
r['brackets']['short1:0']=[w[3],w[0]+0.107];r['last_without']['short1:0']=w[3]
test('single-response',r)
