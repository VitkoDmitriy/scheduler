import json
for x in map(json.loads,open('scores.jsonl')):
 r=x['record'];z=r['anchor']*1000
 saved=[]
 for a in r['history']['medium']['attempts']:
    if a['state']=='success':
        d=(a['due']-z)//1000
        lo,hi=r['brackets']['medium:'+str(d)];saved.append((d,max(lo,(a['ended']-z)/1000),hi))
 print(x['name'],'certain <=60',[d for d,a,b in saved if b<=60], 'certain >60',[d for d,a,b in saved if a>60], 'uncertain',[d for d,a,b in saved if a<=60<b])
 print('reported',x['observed']['metrics']['medium']['saved_count'],x['observed']['settlement_metrics']['medium']['saved_count'])
