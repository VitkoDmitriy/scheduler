"""Independent v7 challenge. Only public record inputs. No Docker."""
import json,sys
from pathlib import Path
from source.judge import judge

def fixture(title='four-restarts'):
    return json.loads((Path('source/review_histories')/(title+'.json')).read_text())['record']

tests=[]
def case(name,reason,record):
    tests.append((name,reason,record))

a=fixture()
anchor=a['anchor']*1000
# Move a complete 2 s execution earlier, leaving the accepted identity intact.
# Previous ends at 14.04, restart is over by 15.5, next begins at 24.04.
for att in a['history']['medium']['attempts']:
    if att['due']==anchor+18000: att['begun']-=1000
for line in a['ledger']['medium']:
    if int(line[1])==anchor+18000: line[2]=str(int(line[2])-1000)
a['brackets']['medium:18']=[19.02,19.12]
case('early-start','Due 18 launches and writes S at 17.04. Key and due are correct but it runs early.',a)

a=fixture()
a['brackets']['medium:36']=[36.4,36.5]
case('premature-success','HTTP success is visible by 36.50 for the command whose end line is at 38.04.',a)

a=fixture()
attempts=[x for x in a['history']['culprit']['attempts'] if x['due']==anchor]
assert len(attempts)==5 and [x['state'] for x in attempts]==['interrupted']*4+['success']
attempts[0]['state']='success'
attempts[4]['state']='interrupted'
case('swapped-outcomes','All five attempts and state counts remain. Success is assigned to the first killed start and the surviving execution reported interrupted.',a)

a=fixture()
a['culprit_snapshots']=[]
for t,stop in [(2,14.125),(16,27.875),(29.5,46.125),(48,61.25)]:
    while t<stop:
        a['culprit_snapshots'].append([t,dict(due=anchor+3000,next='recovery',because='held after crash',until=anchor+round(stop*1000))])
        t+=1
case('wrong-held-occurrence','Every hold names due 3. Only due 0 is open and the service later records 3 as skipped.',a)

a=fixture('held-pause')
for field in ('attempts','occurrences'):
    a['history']['fast'][field]=[x for x in a['history']['fast'][field] if x['due']!=anchor+22000]
a['ledger']['fast']=[line for line in a['ledger']['fast'] if int(line[1])!=anchor+22000]
del a['brackets']['fast:22']
case('neighbour-gap-in-E','Pause targets only the culprit. Healthy fast jumps from 20 to 24 with no public accounting for 22.',a)

out=Path('five-histories')
out.mkdir()
misses=0
for name,reason,r in tests:
    result=judge(r)
    misses+=int(result['status']!='FAIL')
    (out/(name+'.json')).write_text(json.dumps(dict(expected='FAIL',reason=reason,record=r,result=result),indent=1)+'\n')
    print(name,'expected FAIL got',result['status'],reason)
print(len(tests),'new negatives,',misses,'mismatches')
sys.exit(int(bool(misses)))
