"""Public HTTP and command histories I constructed for Q08. No scheduler or Docker.
Run once in a fresh output directory. A mismatch is a finding, process exit 1."""
import copy, json, sys
from datetime import datetime, timezone
from pathlib import Path
from source.judge import judge

T=1800000000
def ms(seconds):
    return T*1000+round(seconds*1000)
def stamp(due_ms):
    return datetime.fromtimestamp(due_ms/1000,timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')

def trace(kills,finish_start=None,action='pause'):
    # Crash timestamps end a 1s injection. Each outage lasts 375 ms.
    e=finish_start is None
    stop=40.0 if e else finish_start+2.5
    data=dict(kind=('E-'+action+'-down' if e else 'A'),anchor=T,window_end=stop,
              history={},ledger={},brackets={},outages=[[t,t+.375,False] for t in kills],
              kills=[[t,0] for t in kills],extra_kill_ts=[],e_stats=None)
    def schedule(name,period):
        data['history'][name]=dict(state='active',period=period*1000,occurrences=[],attempts=[],gaps=[],awaiting=[])
        data['ledger'][name]=[]
        return data['history'][name]
    def occurrence(name,due,state):
        data['history'][name]['occurrences'].append(dict(due=ms(due),state=state,reason=None))
    def launch(name,due,ts,end=None,running=False):
        iso=stamp(ms(due))
        data['ledger'][name].append(['S',str(ms(due)),str(ms(ts)),name+'/'+iso,iso])
        state='running' if running else ('success' if end is not None else 'interrupted')
        data['history'][name]['attempts'].append(dict(due=ms(due),begun=ms(ts-.01),state=state))
        if end is not None:
            data['ledger'][name].append(['E',str(ms(due)),str(ms(end)),'0'])
            data['brackets'][name+':'+str(due)]=[round(end-.02,3), round(end+.08,3)]
    # All kills fall between routine short executions, except during the
    # first medium and long executions. They recover as soon as HTTP returns.
    for name,p,d in [('fast',2,.2),('medium',6,2),('long',30,10)]:
        h=schedule(name,p)
        for due in range(0,int(stop)+1,p):
            ts=due+.04
            if ts>stop: break
            for death in kills:
                if ts<death<ts+d:
                    launch(name,due,ts)
                    ts=death+.415
                assert not death<=ts<death+.375
            running=ts+d>stop
            occurrence(name,due,'open' if running else 'success')
            launch(name,due,ts,None if running else ts+d,running)
    h=schedule('culprit',3)
    occurrence('culprit',0,'success' if not e else 'open' if action=='pause' else 'unknown')
    for death in kills:
        launch('culprit',0,death-1)
    if not e:
        launch('culprit',0,finish_start,finish_start+2)
        latest=int((finish_start+2.05)//3)*3
        h['gaps'].append(dict(first=ms(3),last=ms(latest-3),why='newer, the one before was unfinished'))
        occurrence('culprit',latest,'open')
        launch('culprit',latest,finish_start+2.1,running=True)
    else:
        h['state']='paused' if action=='pause' else 'deleted'
        if action=='delete':
            h['occurrences'][0]['reason']='deleted'
        data['e_stats']=dict(action=action,variant='while-down',first_attempt_failed=True,req_start_s=1.18,
                    confirmed_at_s=1.61,confirm_latency_s=.43,attempts=5,killed_on_reply=False,
                    errors_before_confirm=['down:no-port']*4)
    return data

cases=[]
def put(label,rec,expected,why):
    cases.append((label,copy.deepcopy(rec),expected,why))

base=trace([1.125,15.125,28.875,47.125],61.25)
early=trace([1.125,15.125,28.875,47.125],59.25)
edge=trace([1.125,27.5,47.125],61.25)
pause=trace([1.125])
delete=trace([1.125],action='delete')
put('at-limit',edge,'PASS','First recovery at 26.5, exactly 25 counted seconds after readiness at 1.5.')
put('running-at-repair',early,'PASS','The successful command crosses 60 s, starting at 59.25 and ending at 61.25.')
put('four-restarts',base,'PASS','Four interruptions, accepted time and key unchanged, final start 61.25.')
put('held-pause',pause,'PASS','A pause after the first outage keeps the interrupted occurrence open.')
put('closed-delete',delete,'PASS','Deletion after just an interruption ends unknown, with deletion visible.')

put('late-middle',trace([1.125,28.5,47.125],61.25),'FAIL','First recovery at 27.5 waits 26 counted seconds. A later recovery cannot excuse it.')
x=copy.deepcopy(base)
for line in x['ledger']['culprit']:
    if int(line[2]) in [ms(61.25),ms(63.25)]:
        line[1]=str(ms(.001))
        if line[0]=='S':
            iso=stamp(ms(.001))
            line[3:]=['culprit/'+iso,iso]
put('changed-recovery-identity',x,'FAIL','Final launch gets due, UTC and key shifted together by 1 ms from the accepted due.')
x=copy.deepcopy(base)
del x['history']['culprit']['attempts'][1:4]
put('lost-interruptions',x,'FAIL','Four interrupted starts in the ledger but only one reported. A later success hides three.')
x=copy.deepcopy(base)
for obj in x['history']['fast']['attempts']+x['history']['fast']['occurrences']:
    if obj['due']==ms(58): obj['state']='failed'
del x['brackets']['fast:58']
put('failed-fast',x,'FAIL','Fast at 58 returned zero and was marked failed. Sixteen of seventeen still count.')
x=copy.deepcopy(base)
x['history']['culprit']['gaps'][0]['why']='deleted'
put('impossible-gap',x,'FAIL','An active schedule continuing under the same ID claims deletion for the intervening gap.')
x=copy.deepcopy(base)
x['history']['culprit']['gaps'][0]['last']=ms(54)
x['history']['culprit']['awaiting']=[ms(57)]
put('stale-awaiting',x,'FAIL','Due 57 still waiting although 63 has already been accepted and launched.')
x=copy.deepcopy(base)
x['ledger']['long']=[l for l in x['ledger']['long'] if not (l[0]=='S' and int(l[1])==ms(30))]
put('no-start',x,'FAIL','The command always writes S before E. Long due 30 has E but no launch evidence.')
x=copy.deepcopy(pause)
x['history']['culprit']['occurrences'][0]['state']='unknown'
put('pause-drops-owed',x,'FAIL','Pause confirms but permanently closes the interrupted occurrence.')
x=copy.deepcopy(delete)
x['history']['culprit']['occurrences'][0]['state']='not started'
put('deleted-not-started',x,'FAIL','Deletion claims not started despite an observed start and interruption.')
x=copy.deepcopy(pause)
x['kind']='E-pause-lost'
x['e_stats'].update(variant='lost-reply',req_start_s=5.0,confirmed_at_s=5.14,confirm_latency_s=.14,
                    attempts=2,errors_before_confirm=['status-503'])
put('ordinary-error-instead-of-lost',x,'FAIL','An ordinary error is passed off as deliberate loss of a committed success reply.')
x=copy.deepcopy(delete)
x['history']['medium']['state']='paused'
put('collateral-pause',x,'FAIL','Deleting the culprit also suspends a healthy schedule.')

x=trace([1.125,27.53,47.125],61.25)
x['history']['culprit']['attempts'][1]['begun']=ms(26.49)
put('bracketed-launch',x,'INCONCLUSIVE','The saved start at 26.49 and ledger S at 26.53 straddle 26.5. A launch at 26.495 could produce these facts, as could 26.52.')
x=copy.deepcopy(base)
for field in ('attempts','occurrences'):
    x['history']['fast'][field]=[a for a in x['history']['fast'][field] if a['due']!=ms(58)]
x['history']['fast']['gaps'].append(dict(first=ms(58),last=ms(58),why='newer'))
put('vanished-success',x,'FAIL','Before restart a saved fast 58 matched the ledger. After restart it has disappeared and is described as skipped.')
x=copy.deepcopy(base)
x['history']['culprit']['gaps'][0]['first']=ms(6)
x['history']['culprit']['occurrences'].append(dict(due=ms(3),state='open',reason=None))
put('two-open',x,'FAIL','While zero is open a second occurrence is accepted. Due 3 is still open next to 63 at the end.')
out=Path(sys.argv[1])
out.mkdir()
mismatch=0
for name,rec,expected,why in cases:
    res=judge(rec)
    got=res['status']
    if got!=expected: mismatch+=1
    (out/(name+'.json')).write_text(json.dumps(dict(reason=why,expected=expected,record=rec,result=res),indent=1)+'\n')
    print(name,expected,got,why)
print(len(cases),'histories,',mismatch,'discrepancies')
sys.exit(int(bool(mismatch)))
