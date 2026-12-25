"""Consume every replayed test exactly as a future adapter could. No verdict program."""
import json,subprocess,time,sys,hashlib,collections
from pathlib import Path
d=Path(sys.argv[1])
want={b+'/unchanged':'PASS' for b in json.loads((d/'bases.json').read_text())}
for c in map(json.loads,(d/'cases.jsonl').read_text().splitlines()):
    assert c['id'] not in want
    want[c['id']]=c['expected']
then=time.monotonic()
n=0
sha=hashlib.sha256()
with subprocess.Popen([sys.executable,'-B','generate.py',str(d),'--stream'],stdout=subprocess.PIPE) as child:
    for s in child.stdout:
        sha.update(s)
        v=json.loads(s)
        assert v['expected']==want.pop(v['id'])
        assert 'record' in v
        n+=1
    assert child.wait(timeout=5)==0
assert not want
print(n,'records consumed',sha.hexdigest(),'seconds',round(time.monotonic()-then,2))
