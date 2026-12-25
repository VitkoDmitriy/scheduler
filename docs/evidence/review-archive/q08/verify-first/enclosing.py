import json
for mode in ['normal','loaded']:
 z=[json.loads(l)for l in open('measured/'+mode+'/run.out')][1:-1]
 e=[x['E']-x['S']-(x['end']-x['pre']['l']) for x in z]
 print(mode,len(z),max(e),sum(y>2 for y in e))
for x in ('PD','PE1','PE3'):
 r=json.load(open('copies/live/'+x+'/record.json'))
 print(x,r['anchor_s'],[(round(v['offset_mid_ms'],3),round(v['half_rtt_ms'],3))for v in r['clock_probes']])
