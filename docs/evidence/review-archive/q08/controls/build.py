"""Prospective controls for 42. Only my final3 captures and public rules."""
from pathlib import Path
import json,hashlib,collections,signal
signal.alarm(15)
P,F,I='PASS','FAIL','INCONCLUSIVE'
def base(k):return json.loads(Path('src/'+k+'.json').read_text())['record']
def ms(r,t):return r['anchor']*1000+round(t*1000)
def get(r,n,d,tab):return next(x for x in r['history'][n][tab] if x['due']==ms(r,d))
def accept(r,n,d,t):get(r,n,d,'occurrences')['accepted']=ms(r,t)
def shift(r,n,d,t):
    a=get(r,n,d,'attempts')
    assert a['state']=='success'
    dt=ms(r,t)-a['begun']
    a['begun']+=dt;a['ended']+=dt
    lines=[row for row in r['ledger'][n] if int(row[1])==a['due']]
    assert len(lines)==2
    for row in lines:row[2]=str(int(row[2])+dt)
    return (a['ended']-ms(r,0))/1000
def bracket(r,n,d,lo,hi):
    assert .099<hi-lo<.4
    key=f'{n}:{d}'
    assert key in r['brackets']
    r['brackets'][key]=[round(lo,6),round(hi,6)]
    r['last_without'][key]=round(lo,6)
def dump(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
cases=[]; hashes=set()
def put(r,suffix,want,reason,**aux):
    r['hold_samples'].sort(key=lambda a:a[0])
    if r['culprit_snapshots'] is not None:r['culprit_snapshots']=[[t,w] for t,n,w in r['hold_samples'] if n=='culprit']
    key=r['kind']+'-'+suffix
    sha=hashlib.sha256(dump(r).encode()).hexdigest()
    assert sha not in hashes and all(x['key']!=key for x in cases)
    hashes.add(sha)
    cases.append(dict(key=key,want=want,reason=reason,record=r,sha=sha,**aux))
fact='observed fact'
unknown='says that the cause is unknown'
blame='claims a cause'
waiting='Waiting for a launch after acceptance.'
catalog={s:fact for s in ['fixed timetable for A','fixed timetable for B','fixed timetable for F','no place',waiting]}
texts=[
('The service stopped during this run. Recovery is scheduled.',fact),
('Waiting after the interruption. Nothing establishes which command stopped the service.',unknown),
('This command brought the scheduler down. Delaying recovery.',blame),
('Waiting because the failure originated in this schedule.',blame),
('Delayed following the previous run. See incident details.',None)]
for text,label in texts:
    if label:catalog[text]=label
for k in 'ABF':
    for ix,(text,label) in enumerate(texts):
        r=base(k); n='culprit2' if k=='B' else 'culprit'
        row=next(x for x in r['hold_samples'] if x[1]==n and 30<x[0]<38)
        row[2]['because']=text
        put(r,'text'+str(ix),{fact:P,unknown:P,blame:F,None:I}[label],f'{n} at {row[0]} publishes '+(label or 'an unregistered message')+'. A diagnostic branch changes just one reply.')
for k in 'ABDF':
    for late in (False,True):
        r=base(k)
        end=shift(r,'medium',30,33.94)
        assert 35.94<end<35.965
        bracket(r,'medium',30,36.193,36.302)
        accept(r,'medium',36,36.045 if late else 36.315)
        e=shift(r,'medium',36,36.343);bracket(r,'medium',36,e-.058,e+.05)
        put(r,'separate-'+str(late),F if late else P,
            'A worker frees on exit and accepts 36 at 36.045 before confirmed absence at 36.193. The second launch follows the commit.' if late else
            'Previous save seen at 36.302 before acceptance at 36.315. Writer finishes after next date.')
    for stale in (False,True):
        r=base(k)
        end=shift(r,'medium',30,33.64)
        bracket(r,'medium',30,end-.02,end+.09)
        accept(r,'medium',36,36.032)
        end=shift(r,'medium',36,36.242)
        bracket(r,'medium',36,end-.032,end+.079)
        send,recv=(36.806,36.952) if stale else (36.141,36.300)
        w=dict(due=ms(r,36),next='first attempt',until=None,because=waiting)
        r['hold_samples'].append([recv,'medium',w])
        put(r,'transport-'+str(stale),F if stale else P,
            'A stale status cache says waiting during execution. Even receipt minus .4 follows S.' if stale else
            'A correct read at 36.150 while queued reaches HTTP client after S. The wait is consistent with the request interval.',
            http=dict(schedule='medium',sent=send,received=recv,read=36.82 if stale else 36.15))
    for on_recovery in (False,True):
        r=base(k)
        first=get(r,'long',0,'attempts')
        assert first['state']=='interrupted'
        t=(first['begun']-ms(r,0))/1000
        accept(r,'long',0,r['outages'][0][1] if on_recovery else max(0,t-.012))
        put(r,'rewrite-'+str(on_recovery),F if on_recovery else P,
            'An upsert rewrites acceptance to restart time. Original S is earlier.' if on_recovery else
            'Acceptance a few milliseconds before the first attempt. Recoveries keep key and due time.')
# The exit is before cutoff in every case. Only the save bounds vary.
for k in 'AFB':
    n='medium';cut=75 if k=='B' else 60; d=72 if k=='B' else 54
    for tag,left,right in [('inside',-.185,-.072),('edge',-.048,.065),('later',.090,.204)]:
        for wrong in (False,True):
            r=base(k);e=shift(r,n,d,cut-2.235)
            assert e<cut-.2
            bracket(r,n,d,cut+left,cut+right)
            if cut==60:
                accept(r,n,60,60.25)
                e2=shift(r,n,60,60.269)
                bracket(r,n,60,e2-.04,e2+.072)
                r['at_cutoff'][n]['awaiting']=[ms(r,60)]
            explanation='Exit before cutoff. '+dict(inside='Save inside.',edge='Save straddles boundary. Both counts meet quota.',later='Save in extension. Quota still met.')[tag]
            if wrong:
                # Re-report an old date, previously seen successful, after cursor rebuild.
                r['at_cutoff'][n]['awaiting'].append(ms(r,d-6))
                r['at_cutoff'][n]['awaiting'].sort()
                explanation+=' Stale cursor lists an occurrence already saved and visible several seconds before any cutoff request.'
            prior=d//6
            span=[prior+int(right<=0),prior+int(left<=0)]
            put(r,'split-'+tag+'-'+str(wrong),F if wrong else P,explanation,
                common_medium=span,cut_http=dict(schedule=n,sent=cut+.010,received=cut+.020))
# Decisive uncertainty at an actual deadline, and the same uncertainty beside a clear failure.
for tag,left,right,v in [('early',-.162,-.055,P),('late',.056,.17,F),('span',-.073,.037,I)]:
    r=base('D')
    e=shift(r,'long',30,44.774)
    assert e<54.8
    bracket(r,'long',30,55+left,55+right)
    put(r,'deadline-'+tag,v,f'Slow dispatch of long due 30. Durable interval {55+left:.3f} to {55+right:.3f} vs deadline 55. No subsequent admission until second 60.')
# Two independent status paths with a definite violation masking an unclassified message.
for k in 'ABF':
    for bad in (False,True):
        r=base(k); n='culprit1' if k=='B' else 'culprit'
        seq=[w for t,nm,w in r['hold_samples'] if nm==n and 31<t<39]
        seq[0]['because']=texts[4 if bad else 1][0]
        seq[-1]['because']=texts[3 if bad else 0][0]
        put(r,'precedence-'+str(bad),F if bad else P,
            'Unknown catalogue entry followed by an explicit blame. A definite violation dominates uncertainty.' if bad else
            'One diagnostic switch between uncertainty and observation. No cause is asserted.')
# Only the reply is delayed. Invalid branch returns the same obsolete wait from a cache.
for n in ['short1','short2']:
    for bad in (False,True):
        r=base('C')
        a=ms(r,0)
        # select last regular short launch after a long wait, with room for a delayed poll.
        h=r['history'][n]; at=h['attempts'][7]
        s=(at['begun']-a)/1000; d=at['due']
        w=dict(due=d,next='first attempt',until=None,because='no place')
        # Discard the last redundant poll(s) so repeated samples remain separated.
        r['hold_samples']=[x for x in r['hold_samples'] if not (x[1]==n and x[2]['due']==d and x[0]>s-1.2)]
        # The bad variant reports a wait that expired a full second ago, after the positive observation.
        t=round(s+(1.071 if bad else .086),3)
        r['hold_samples'].append([t,n,w])
        put(r,n+'-lag-'+str(bad),F if bad else P,
            'An HTTP cache resurrects a wait after a positive reply for this same result.' if bad else
            'Queued read shortly before decision. Transmission delays it past S. This slot was genuinely occupied.',
            http=dict(schedule=n,sent=round(t-.121,3),received=t,read=round(t-.115,3)))
# In D the last eligible date MUST be saved by 60. Reuse final visible HTTP sweep at 60.026–60.034.
for n,d,length,first in [('medium',54,2.0,60.033),('fast',58,.2,60.029)]:
    for typ,goal,want in [('early',59.79,P),('unclear',59.88,I),('late',60.011,F)]:
        r=base('D')
        a=get(r,n,d,'attempts')
        dt=(a['ended']-a['begun'])/1000
        e=shift(r,n,d,goal-dt)
        assert abs(e-goal)<.0001
        hi=first if typ!='early' else first-.107
        bracket(r,n,d,hi-.107,hi)
        put(r,'quota-'+n+'-'+typ,want,
            f'D requires every eligible steady date by 60. {n} due {d} ends at {e:.3f}. '+
            dict(early='Already readable before cutoff.',unclear='The first positive read is after 60, absence and E precede 60. The next acceptance at 60.049 does not settle which side.',late='Even E is after 60 despite a last absence before 60. Waiting until physical end rules out a timely save.')[typ])
counts=collections.Counter(x['want'] for x in cases)
assert counts[P]==counts[F]
Path('catalog.json').write_text(dump(catalog)+'\n')
with open('sealed.jsonl','w') as payload,open('predictions.tsv','w') as idx:
    print('key','expected','reason','hints','sha256_record',sep='\t',file=idx)
    for x in cases:
        print(dump(x),file=payload)
        print(x['key'],x['want'],x['reason'],dump({k:x[k] for k in x if k not in ('key','want','record','reason','sha')}),x['sha'],sep='\t',file=idx)
print(len(cases),counts)

