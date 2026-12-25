from pathlib import Path
import csv,json,collections
ratings={x['id']:x['assessed'] for x in csv.DictReader(open('disagreements.tsv'),delimiter='\t')}
def adjudicate(x):
    y=ratings.get(x['id'],x['expected'])
    return 'INCONCLUSIVE' if y=='reject fixture' else y
exec(Path('offline.py').read_text().replace("c['expected'],c['scope']","adjudicate(c),c['scope']"))
pred={x['id']:x for x in map(json.loads,open('predictions/cases.jsonl'))}
counts=collections.Counter()
with open('old-review.tsv','x') as out:
 print('id','scope','original','prior','final','judge','match',sep='\t',file=out)
 for x in map(json.loads,open('mutations.jsonl')):
    i=x['id']; before=x['expected']
    want='FAIL' if i.endswith('-bad-duration') else before
    actual=x['result']['status']
    print(i,x['scope'],pred[i]['expected'],before,want,actual,want==actual,sep='\t',file=out)
    counts[x['scope'],actual==want]+=1
print('Final',counts)
def extra_data():
 for folder in ['boundaries','added','silence','gap-cases']:
    for p in sorted(Path(folder).glob('*.json')):
        item=json.load(open(p));yield p.stem,item['record'],item['expected'],folder,None
run('old-extra',extra_data())
