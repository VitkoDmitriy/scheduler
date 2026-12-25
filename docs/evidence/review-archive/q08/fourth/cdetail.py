import json
from pathlib import Path
for p in sorted(Path("C2/ledger").glob('*/record.json')):
 d=json.load(open(p));r=d['record'];z=r['anchor']*1000
 out=d["verdict"]["c_report"]
 print(p,out["restart_durations_s"])
 for i in range(6):
  n='short'+str(1+i);true=[l for l in r['ledger'][n] if l[0]=='E' and int(l[2])<z+40000]
  ds={int(l[1]) for l in true}
  done=[(a['due']-z)//1000 for a in r['history'][n]['attempts'] if a['state']=='success' and a['due'] in ds and r['brackets'][n+':'+str((a['due']-z)//1000)][1]<=40]
  print(n,len(true),len(done),done); assert len(done)==out['short_counts_40'][n]
 if out['below_7_explanations']:
  print(out['below_7_explanations']['short1'])
  print('long starts either side of third kill',r['kills'][2])
  for n in ['long1','long2']:
   print(n,[(int(l[2])-z)/1000 for l in r['ledger'][n] if l[0]=='S' and 10000<int(l[2])-z<16000])
