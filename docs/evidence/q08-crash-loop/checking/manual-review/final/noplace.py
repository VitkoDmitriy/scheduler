# Every answer "no place" of a service that is meant to be good: were all places taken, counted until the result was saved?
import json,sys
D=sys.argv[1]
for c in sys.argv[2:]:
    d=json.load(open(f'{D}/{c}/record.json')); A=d['anchor_s']*1000; P=d['places']
    off=[(p['offset_mid_ms']-p['half_rtt_ms'],p['offset_mid_ms']+p['half_rtt_ms']) for p in d['clock_probes']]; lo=min(o[0] for o in off); hi=max(o[1] for o in off)
    kills=sorted(e['time_vm_ms'] for e in d['container_events'] if e['action']=='die')
    att={}
    for l in open(f'{D}/{c}/change.jsonl'):
        x=json.loads(l)
        if x['tbl']=='attempt' and x['new']:
            r=x['new']; a=att.setdefault(r['id'],{'s':r['sched'],'from':x['commit_ms'],'to':None})
            if r['state'] in('success','failed') and a['to'] is None: a['to']=x['commit_ms']
    for a in att.values():
        k=next((k for k in kills if k>=a['from']),1e18); a['to']=min(a['to'] or 1e18,k)
    rel=[u for l in open(f'{D}/{c}/change.jsonl') for x in [json.loads(l)] if x['tbl']=='sched' and x['new'] and (u:=x['new'].get('held_until'))]
    n=t=0; bad=[]
    for p in d['http_polls']:
        w=p.get('waiting') if p['status']==200 else None
        if not w or w['because']!='no place': continue
        n+=1; s,r=p['t_send_ms']+lo,p['t_recv_ms']+hi
        full=sum(a['from']<=r and a['to']>=s for a in att.values())
        if full>=P: t+=1; continue
        ups=[e['time_vm_ms'] for e in d['container_events'] if e['action']=='start' and e['time_vm_ms']<=r]
        own=[a['from'] for a in att.values() if a['s']==p['sched'] and a['from']>=s]
        bad.append((p['sched'],round((s-A)/1000,3),f'{full}/{P}','since start',round(r-max(ups)) if ups else None,'since release',round(r-max([u for u in rel if u<=r],default=-1e15)) if any(u<=r for u in rel) else None,'until next own attempt',round(min(own)-s) if own else None))
    print(c,'answers "no place":',n,'all taken:',t,'not:',len(bad)); [print('   ',b) for b in bad[:12]]
