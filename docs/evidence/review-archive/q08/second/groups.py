from pathlib import Path
import json,collections,re
cs={x['id']:x for x in map(json.loads,open('predictions/cases.jsonl'))}
def group(c):
 return re.sub(r'^(?:culprit[12]?|short\d+|long\d*|medium|fast)-','',c['id'].split('/')[1])
def misses():
 for x in map(json.loads,open('mutations.jsonl')):
    if not x['match']:
        c=cs[x['id']]
        yield c,group(c),x['result']
if __name__=='__main__':
 m=collections.defaultdict(list)
 for c,g,v in misses(): m[(c['scope'],g,v['status'])].append((c,v))
 for (scope,g,s),ps in sorted(m.items()):
    c,v=ps[0]
    msg=' | '.join(i for k,a in v.items() if k.endswith('failures') for i in a)
    print(scope[0],g,s,len(ps),c['base'],msg[:100])
