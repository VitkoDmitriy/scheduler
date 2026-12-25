# Reasons for skipped due times: compared with the state of the occurrence before them
import json,sys
D=sys.argv[1]
for c in sys.argv[2:]:
    d=json.load(open(f'{D}/{c}/record.json')); first={}; done={}; n=0; bad=[]
    for l in open(f'{D}/{c}/change.jsonl'):
        x=json.loads(l); r=x['new']
        if x['tbl']=='attempt' and r: first.setdefault((r['sched'],r['due']),x['commit_ms'])
        if x['tbl']=='occ' and r and r['state']!='open': done.setdefault((r['sched'],r['due']),x['commit_ms'])
    for s,h in d['history'].items():
        occ=sorted(o['due'] for o in h['occurrences'])
        for g in h['gaps']:
            prev=max((o for o in occ if o<g['first']),default=None); n+=1; why=g['why']
            open_=prev is not None and done.get((s,prev),9e99)>g['first']; started=prev is not None and first.get((s,prev),9e99)<=g['last']
            ok={'newer, the one before was unfinished':open_ ,'newer, the one before waited to start':open_ and first.get((s,prev),9e99)>g['first'],'newer':True,'busy, paused':h['state']=='paused','busy, deleted':h['state']=='deleted'}.get(why)
            if not ok: bad.append((s,why,(g['first']-d['anchor_s']*1000)/1000,open_,started))
    print(c,'reasons',n,'not confirmed',len(bad),bad[:4])
