from fmt import *
import shutil,subprocess
p,r,a,c,t=read('PD')
d=pathlib.Path('targeted/PrematureInterruption')
shutil.copytree(p,d)
# Put one erroneous state transition in the idle gap during the first healthy command.
v=next(x for x in c if x['seq']==17);assert v['new']['sched']=='long'and v['new']['state']=='interrupted'
v.update(tx='827',at_ms=a+526,commit_ms=a+527,seen='827:827:')
c.sort(key=lambda x:x['seq']-.0 if x!=v else 15.1)
for j,x in enumerate(c):x['seq']=j+1
snapshots=list(map(json.loads,open(p/'snapshots.jsonl')))
for z in snapshots:
 if a+527<z['at_vm_ms']<a+1500:z['snap']='828:828:'
(d/'snapshots.jsonl').write_text(''.join(json.dumps(x)+'\n'for x in snapshots))
b=''.join(json.dumps(x)+'\n'for x in c).encode()
(d/'change.jsonl').write_bytes(b)
sha=hashlib.sha256(b).hexdigest()
r['record_proof']['end'].update(change_sha256_db=sha,change_sha256_file=sha)
(d/'record.json').write_text(json.dumps(r)+'\n')
v0=next(y for y in snapshots if y['at_vm_ms']>a+527)
print('t=527, witness=',v0['at_vm_ms']-a,v0['written'],v0['disk'],'death=',next(z['time_vm_ms']-a for z in r['container_events']if z['action']=='die'))
q=subprocess.run(['python3','-B','frozen/check.py',str(d),'frozen/review_benign.json'],text=True,capture_output=True)
(d/'actual.txt').write_text(q.stdout);(d/'err.txt').write_text(q.stderr)
print(q.stdout.splitlines()[-1])
