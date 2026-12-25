from adapter import adapt
from blind import judge
import json,copy
def rec(key):
 return adapt(next(x for x in map(json.loads,open('sealed/sealed.jsonl')) if x['key']==key))
def base(k):return json.load(open('sealed/src/'+k+'.json'))['record']
def row(r,d,n='medium',group='attempts'):return next(a for a in r['history'][n][group] if a['due']==r['anchor']*1000+d*1000 and a['state']=='success')
out=open('probes.jsonl','x')
def check(r,name,want='FAIL'):
 q=judge(r)
 print(name,want,q['status'],*[v for k,v in q.items() if (k.endswith('failures') or k=='inconclusive') and v])
 print(json.dumps(dict(name=name,want=want,record=r,observed=q)),file=out)
def delayed(r,a,ts):
 t=int(r['anchor']*1000+ts);a['ran']+=t-a['ended'];a['ended']=t
def sequence(t):
 r=rec('D-separate-False');z=int(r['anchor']*1000);a=row(r,30)
 for k in ['begun','ended']:a[k]+=154
 for l in r['ledger']['medium']:
  if int(l[1])==z+30000:l[2]=str(int(l[2])+154)
 r['last_without']['medium:30']=36.04;r['brackets']['medium:30']=[36.04,36.302]
 row(r,36,group='occurrences')['accepted']=z+t
 return r
check(sequence(36220),'allowed-inside-bracket','PASS')
check(sequence(36096),'prefetch-four-ms-before-physical-end')
r=sequence(36145);delayed(r,row(r,30),36250);check(r,'prefetch-105ms-before-service-sees-exit')
r=rec('D-separate-False');r['hold_samples'].append([36.211,'medium',dict(due=int(r['anchor']*1000+36000),because='brief launch delay',next='first attempt',until=None),36.193]);check(r,'wait-returned-before-acceptance')
r=rec('D-deadline-span');delayed(r,row(r,30,'long'),55020);check(r,'exit-processing-after-deadline')
r=rec('D-quota-fast-unclear');delayed(r,row(r,58,'fast'),60012);check(r,'exit-processing-after-window')
r=base('B');check(r,'real-B','PASS');r['ledger']['culprit1'][-1][3]+='-recovery';check(r,'restart-key')
r=json.load(open('e.json'))['record'];check(r,'real-delete','PASS');r['history']['culprit']['gaps'][0]['why']='busy, paused';check(r,'wrong-gap-reason-delete')
r=base('D');a=row(r,0,'long');a['ran']=a['ended']-a['due'];check(r,'duration-includes-interruptions')
