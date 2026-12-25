"""Feasibility only. Order, keys and starts of one case, from the database's record of every change, dated at the commit, and the lines of the commands.
Usage: order.py CASE_DIR EVENTS CONTAINER"""
import json,sys,datetime,collections
D=sys.argv[1]; rec=json.load(open(D+'/record.json'))['record']; A=rec['anchor']*1000; bad=[]; gap=[]; late=[]; counts=[]
dies=sorted(int(l.split()[0])/1e6 for l in open(sys.argv[2]) if l.split()[1:]==['die',sys.argv[3]])
t=lambda ms:round(ms/1000-rec['anchor'],3)
iso=lambda ms:datetime.datetime.fromtimestamp(ms/1000,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.')+'%03dZ'%(ms%1000)
by=collections.defaultdict(list)
for l in open(D+'/change.jsonl'): c=json.loads(l); by[c['row'].get('sched') or c['row']['id']].append(c)
for name,cs in sorted(by.items()):
    period=next(c['row']['period'] for c in cs if c['tbl']=='sched'); open_=running=None; before=0; last=None; free=collections.defaultdict(list); saved={}
    for c in cs:                                  # changes of one schedule never overlap: each transaction locks it first
        r,at=c['row'],c['saved']
        if last and last['tx']!=c['tx']: before=last['saved']     # the transaction before this one
        last=c
        if c['op']=='DELETE': bad.append(f'{name}: row deleted at {t(at)}')
        elif c['tbl']=='occ' and c['op']=='INSERT':
            if open_ is not None: bad.append(f'{name}: {t(r["due"]):g} accepted at {t(at)} before {t(open_):g} was over')
            if not before-1<=r['accepted']<=at+1 or r['due']!=A+(r['accepted']-A)//period*period: bad.append(f'{name}: {t(r["due"]):g} was not the latest at {t(r["accepted"])}')
            open_=r['due']
        elif c['tbl']=='occ' and r['state']!='open': open_=None if open_==r['due'] else open_
        elif c['tbl']=='attempt' and c['op']=='INSERT':
            if running: bad.append(f'{name}: second attempt at {t(at)}')
            running=r['id']; free[r['due']].append(at)
        elif c['tbl']=='attempt' and r['state']!='running':
            running=None
            if r['state']=='success': saved[r['due']]=at; late.append(at-c['at'])
    ends={}; busy=None
    for kind,due,when,*key in rec['ledger'][name]:
        due,when=int(due),int(when)
        if kind=='E': ends[due]=when; busy=None; continue
        if busy and not any(busy<=d<=when for d in dies): bad.append(f'{name}: two commands at {t(when)}')
        busy=when; life=max((d for d in dies if d<=when),default=0); fit=[s for s in free[due] if life<s<=when+1]   # saved since the last crash
        if fit: free[due].remove(max(fit))
        else: bad.append(f'{name}: started at {t(when)} without a saved attempt')
        if key!=[f'{name}/{iso(due)}',iso(due)]: bad.append(f'{name}: wrong key {key}')
    for due,at in saved.items():
        if due not in ends or at<ends[due]-1: bad.append(f'{name}: {t(due):g} saved at {t(at)} before its command ended')
        else: gap.append(at-ends[due])
        if not any(a['due']==due and a['state']=='success' for a in rec['history'][name]['attempts']): bad.append(f'{name}: {t(due):g} saved, but gone after the restart')
    if name[0]=='s': counts.append(sum(t(a)<=40 for a in saved.values()))
m=lambda v:f'{sorted(v)[len(v)//2]:.1f}/{max(v):.1f}'
print(D.split('/')[-1],'| at 40 s',*counts,'| ms, median/max: end to commit',m(gap),', record to commit',m(late),'| violations',len(bad),dict(collections.Counter('order' if 'accepted' in b else 'start' if 'started' in b else 'other' for b in bad)))
for b in bad[:3]: print('   ',b)
