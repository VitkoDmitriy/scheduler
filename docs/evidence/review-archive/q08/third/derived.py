"""Extra independent controls derived from two archived recordings. No live changes."""
import json,gzip,hashlib
from pathlib import Path
out=gzip.open('paired-derived.jsonl.gz','xt');idx=open('forecast-derived.tsv','x')
def put(label,status,reason,r):
    print(label,status,reason,hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest(),sep='\t',file=idx)
    print(json.dumps(dict(key=label,want=status,record=r,reason=reason)),file=out)
def rec():return json.load(open('archived/A/4-timetable-A/record.json'))['record']
def bracket(r,d,lower,upper):
    tag='fast:'+str(d)
    r['brackets'][tag]=[lower,upper]
    r['last_without'][tag]=lower
def move(r,d,shift):
    zero=r['anchor']*1000;dm=zero+d*1000
    att=next(x for x in r['history']['fast']['attempts'] if x['due']==dm)
    att['begun']+=shift;att['ended']+=shift
    for l in r['ledger']['fast']:
        if int(l[1])==dm:l[2]=str(int(l[2])+shift)
    return next(x for x in r['history']['fast']['occurrences'] if x['due']==dm)
for lag in (15,125,215):
    r=json.load(open('archived/C/0-unprotected-C/record.json'))['record']
    sample=next(s for s in r['hold_samples'] if s[1]=='short6' and s[0]==6.535)
    sample[0]+=lag/1000;r['hold_samples'].sort(key=lambda x:x[0])
    put('C-delay-'+str(lag),'PASS','Same correct first-attempt wait read before 6.578. Only response transport takes '+str(lag)+' ms longer. Ambiguity cannot prove a violation.',r)
for hold in [False,True]:
    r=rec()
    bracket(r,6,8.155147075653076,8.264811038970947)
    if hold:
        o=move(r,8,175);o['accepted']=r['anchor']*1000+8200
        bracket(r,8,8.367,8.477)
    put('A-async-'+str(hold),'PASS' if hold else 'FAIL','A fast due 6 visibility delayed until 8.20. Next launch '+('after persistence.' if hold else 'before confirmed absence.'),r)
for later in (False,True):
    r=rec();move(r,58,1710)
    if later:
        bracket(r,58,60.014,60.124)
        o=move(r,60,45);o['accepted']=r['anchor']*1000+60070
        bracket(r,60,60.226,60.335)
    else:
        bracket(r,58,59.88,59.99)
    put('A-split-'+str(later),'PASS','Fast 58 exits at 59.939. Save follows cutoff.' if later else 'Same physical exit but save precedes cutoff.',r)
out.close();idx.close()
