from pathlib import Path
import json,collections,csv
out=csv.writer(open('coverage.tsv','w'),delimiter='\t')
out.writerow(['run','schedule','observation_end','200s after anchor','held polls','200s in first 40','longest blind interval incl edges seconds','interval from','interval to','end lines by 40','first positive after anchor','last positive before end'])
for loc in ['raw/live','raw/live-norec','fresh/record','fresh/no-record']:
 for path in sorted(Path(loc).glob('*/record.json')):
  r=json.load(open(path));b=r['anchor_s']*1000
  for n,y in r['ledger'].items():
   p=[z for z in r['http_polls'] if z['sched']==n and z['status']==200 and b<=z['t_send_ms']<b+r['window_end_s']*1000]
   t=sorted(round((z['t_send_ms']-b)/1000,5)for z in p)
   end=round(r['window_end_s'],5)
   length,left,right=max((round(d-c,5),c,d)for c,d in zip([0]+t,t+[end]))
   out.writerow([path.parent,n,end,len(p),sum(bool(z['waiting'])for z in p),sum(x<40 for x in t),length,left,right,sum(z[0]=='E'and int(z[2])-b<40000 for z in y),t[0]if t else '-',t[-1]if t else '-'])
