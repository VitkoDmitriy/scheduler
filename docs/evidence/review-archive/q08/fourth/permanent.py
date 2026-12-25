import sys,gzip,json,csv,collections,signal
from pathlib import Path
signal.alarm(25)
t=Path(sys.argv[1])
sys.path.insert(0,'source')
from judge import judge
truth={x['name']:x for x in csv.DictReader((t/'decisions.tsv').open(),delimiter='\t') if x['disposition']!='expected'}
orig={x['key']:x for f in t.glob('paired*.jsonl.gz') for x in map(json.loads,gzip.open(f,'rt'))}
print(collections.Counter(x['disposition'] for x in truth.values()))
with open('comparison.txt','x') as out:
 for x in map(json.loads,gzip.open('source/regression_final3.jsonl.gz','rt')):
    k=x['key']; old=truth.pop(k);o=orig[k]
    assert json.dumps(o['record'],sort_keys=True)==json.dumps(x['record'],sort_keys=True),k
    assert x['expected']==old['forecast']==o['want'] and x['reason']==old['why']==o['reason'] and x['disposition_in_final3']==old['disposition']
    y=judge(x['record'])
    assert y['status']==x['expected']
    if x.get('expected_figures'):
        d=x['expected_figures'];n=d['schedule']
        assert d['common_saved']==y['metrics'][n]['saved_count'] and d['settle_saved']==y['settlement_metrics'][n]['saved_count']
        print(k,d)
    print(k,[v for key,v in y.items() if 'failures' in key and v],file=out)
assert not truth
for x,res in zip(map(json.loads,open('sealed/sealed.jsonl')),map(json.loads,open('adapted.jsonl'))):
    assert x['key']==res['key']
    if 'common_medium' in x:
        m=res['result']['metrics']['medium']
        if x['common_medium']!=[m['saved_count_min'],m['saved_count_max']]:print('metric',x['key'],x['common_medium'],m)
print('completed')
