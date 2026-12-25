"""Feasibility only. Judges order and keys from two sources: the database's own record of every change, and the lines written by the commands.
Usage: order.py CASE_DIR"""
import json,sys,datetime,collections
D=sys.argv[1]; rec=json.load(open(D+'/record.json'))['record']; A=rec['anchor']*1000
ch=[json.loads(l) for l in open(D+'/change.jsonl')]; bad=[]; saved=collections.defaultdict(dict); final={}; gap=[]
t=lambda ms:round(ms/1000-rec['anchor'],3)
by=collections.defaultdict(list)
for c in ch: by[c['row'].get('sched') or c['row']['id']].append(c)
iso=lambda ms:datetime.datetime.fromtimestamp(ms/1000,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.')+'%03dZ'%(ms%1000)
for name,cs in by.items():
    open_=None; running=None; period=next(c['row']['period'] for c in cs if c['tbl']=='sched'); starts={}
    for c in cs:
        r,at=c['row'],c['at']
        if c['tbl']=='occ' and c['op']=='INSERT':
            if open_ is not None: bad.append(f'{name}: {t(r["due"]):g} accepted at {t(at)} before {t(open_):g} was over')
            if r['due']!=A+(at-A)//period*period and at-r['due']>period+50: bad.append(f'{name}: {t(r["due"]):g} accepted at {t(at)}, not the latest')
            open_=r['due']
        elif c['tbl']=='occ' and r['state']!='open':
            if open_==r['due']: open_=None
        elif c['tbl']=='attempt' and c['op']=='INSERT':
            if running: bad.append(f'{name}: second attempt at {t(at)}')
            running=r['id']; starts.setdefault(r['due'],[]).append(at)
        elif c['tbl']=='attempt' and r['state']!='running':
            running=None
            if r['state']=='success': saved[name][r['due']]=at
    ends={}
    for p in rec['ledger'][name]:
        due,when=int(p[1]),int(p[2])
        if p[0]=='S':
            if p[3]!=f'{name}/{iso(due)}' or p[4]!=iso(due): bad.append(f'{name}: wrong key {p[3]}')
            if not any(s<=when+1 for s in starts.get(due,[])): bad.append(f'{name}: started {t(when)} without a saved attempt')
        else: ends[due]=when
    for due,at in saved[name].items():
        if due not in ends or at<ends[due]-1: bad.append(f'{name}: {t(due):g} saved at {t(at)}, but it ended {ends.get(due)}')
        else: gap.append(at-ends[due])
        if not any(a['due']==due and a['state']=='success' for a in rec['history'][name]['attempts']): bad.append(f'{name}: {t(due):g} saved, but gone after the restart')
    final[name]=sum(t(a)<=40 for a in saved[name].values())
gap.sort(); print(D.split('/')[-1],'| changes',len(ch),'| counts at 40 s',[final[k] for k in sorted(final) if k[0]=='s'],'| from end to save, ms: median',round(gap[len(gap)//2],1),'max',round(gap[-1],1),'| violations',len(bad))
for b in bad[:4]: print('   ',b)
