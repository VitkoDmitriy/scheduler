from pathlib import Path
from collections import Counter
import json,csv,gzip
def data(file):return [json.loads(x) for x in open(file)]
def check_mutations():
 tally=Counter()
 with open('decisions.tsv','w') as f:
    print('name','forecast','result','disposition','why',sep='\t',file=f)
    for group in ('','-edge','-derived'):
        originals={item['key']:item for item in map(json.loads,gzip.open('paired'+group+'.jsonl.gz','rt'))}
        for item in data('new'+group+'.jsonl'):
            orig=originals.pop(item['id']);name=item['id']
            want=orig['want'];result=item['result']['status'];assert want==item['expected']
            typ='expected'
            if want!=result:
                typ='incorrect verdict'
            elif name in ('A-settled-after','F-settled-after','A-split-True'):
                typ='wrong save period'
            tally[want,result]+=1
            print(name,want,result,typ,orig['reason'],sep='\t',file=f)
        assert not originals
 print('new',sum(tally.values()),tally)
 rows=list(csv.DictReader(open('old-review.tsv'),delimiter='\t'))
 print('old as adjudicated',Counter((x['scope'],x['prior']==x['judge'] or x['prior']=='INCONCLUSIVE' and x['judge']=='FAIL' and x['scope']=='collection') for x in rows))
 print('old negative durations corrected',Counter((x['scope'],x['match']=='True' or x['final']=='INCONCLUSIVE' and x['judge']=='FAIL' and x['scope']=='collection') for x in rows))
 print('observer differences',Counter((x['final'],x['judge']) for x in rows if x['scope']=='collection'))
 print('erroneous observer pass',[x['id'] for x in rows if x['scope']=='collection' and x['match']=='False' and x['judge']=='PASS'])
 print('archive',Counter((json.load(open(x['path']))['verdict']['status'],x['v']['status']) for x in data('replayed.jsonl')))
def live():
 expected=['FFFFP','FP','PF','PF','PPPP','PPPP','FFFFP','PPPP']
 for name,goal in zip('defects0 B1 C2 D3 pause4 pause5 F6 calm7'.split(),expected):
    d=Path(name)
    if not (d/'metadata.json').is_file():continue
    rows=data(d/'out.jsonl')
    m=json.load(open(d/'metadata.json'));assert m['exit_code']==0 and m['clean']
    print(name,m['seconds'],goal,''.join(row.get('status','ERROR')[0] for row in rows))
    for n,row in enumerate(rows):
        if 'error' in row:print('ERROR',row);continue
        doc=json.load(open(next((d/'ledger').glob(str(n)+'-*/record.json'))))
        assert all(row[k]==v for k,v in doc['verdict'].items())
        r=doc['record'];typ=r['kind'];lbl=row['mode']
        if typ.startswith('E'):
            stats=r['e_stats'];dt=stats['confirmed_at_s']-stats['req_start_s']
            assert dt<=15 and stats['attempts']>=2
            assert not any(int(l[2])/1000-r['anchor']>stats['confirmed_at_s'] for l in r['ledger']['culprit'] if l[0]=='S')
            print(' ',typ,dt,r['history']['culprit']['state'])
        elif typ=='C':
            print(' ',lbl,'calm',r['no_kills'],'short by 40',[sum(1 for tag,p in r['brackets'].items() if tag.startswith('short'+str(i)+':') and p[1]<=40) for i in range(1,7)],'first longs',[r['brackets'].get('long'+str(i)+':0') for i in (1,2)])
        else:
            print(' ',typ,lbl,'kills',len(r['kills']),row['status'],[a[0][:95] for k,a in row.items() if k.endswith('failures') and a])
if __name__=='__main__':check_mutations();live()
