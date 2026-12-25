"""Summarize existing public records and Docker diagnostics, without running containers."""
import datetime, json, re, sys
d=list(map(json.loads,open(sys.argv[1])))
g=[x for x in d if x['kind']=='generation']
assert len(g)==3
for row in g:
    assert row['status']['OOMKilled'] and row['status']['ExitCode']==137 and not row['status']['Running']
events=next(x['observations'] for x in d if x['kind']=='events')
print('application events',events)
# A worker can die under memory pressure before the service does. Each generation
# must still have its own OOM evidence and no externally requested kill or stop.
actions=[]
last_ns=-1
for event in events:
    action, stamp=event.split()
    ns=int(stamp)
    if ns<last_ns or (ns==last_ns and action=='die'):
        raise ValueError('ambiguous or out-of-order Docker events')
    actions.append(action)
    last_ns=ns
if not re.fullmatch(' '.join([r'start (?:oom )+die']*3), ' '.join(actions)):
    raise ValueError('expected three start / one or more oom / die sequences with no other events')
a=next(x['due'] for x in d if x['kind']=='anchor')
r=next(x for x in d if x['kind']=='after_input_change')
if any(e.split()[0] in ('kill','stop') for e in r.get('events',[])):
    raise ValueError('kill or stop in the later Docker event sample')
utc=datetime.datetime.fromtimestamp(a/1000,datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
for k in ['report','medium','quick']:
    starts=[s.split() for s in r['ledger'][k] if s[0]=='S' and int(s.split()[1])==a]
    attempts=[p['state'] for p in r['history'][k]['attempts'] if p['due']==a]
    assert all(x[3:]==[k+'/'+utc,utc] for x in starts)
    assert len(starts)==len(attempts) and attempts[-1]=='success'
    print(k, [int(x[2])-a for x in starts],attempts)
print('seconds from repair before restart through first observation of all three successes',r['seconds_to_observation'])
print('report command context',r['ledger']['report-env'][:8])
print('medium skips',r['history']['medium']['gaps'])
