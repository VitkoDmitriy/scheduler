import records as m
def trace(n,name):
 m.load(n); r=m.r;b=m.b
 print(n,name)
 print("at",[(m.delta(a['due']),m.delta(a['begun']),a['state'][:3],m.delta(a['ended'])) for a in r['history'][name]['attempts']])
 print('occ',[(m.delta(a['due']),m.delta(a['accepted']),a['state']) for a in r['history'][name]['occurrences']])
 print('waits',sorted(set((m.delta(p['waiting'].get('due')),m.delta(p['waiting'].get('until')) or 0,p['waiting'].get('next'))for p in r['http_polls'] if p['sched']==name and p['waiting'])))
 print('gap',str(r['history'][name].get('gaps'))[:165])
for n,t in [('PF','culprit'),('PB','culprit2'),('PC','short1'),('PC','long1')]:trace(n,t)
print(m.r['outages'][-1],m.r['kills'][0]);print((m.d/'short1').read_text()[:270])
for n in ['short1','short2','short3','short4','short5','short6','long1','long2']:
 print(n,[(m.delta(a['due']),m.delta(a['ended'])) for a in m.r['history'][n]['attempts']if a['ended']])
m.load('PA')
print(next(x for x in m.r['http_polls']if x['saved_attempts']))
print(m.r['record_proof'].__str__()[-460:])
print(m.c[-1])
print(m.r['history']['medium']['attempts'][2])
print(m.r['http_polls'][-1].keys())
