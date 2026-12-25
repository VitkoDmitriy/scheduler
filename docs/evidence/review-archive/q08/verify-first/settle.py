from fmt import *
import pathlib,subprocess as sp,collections,csv,shutil
D=pathlib.Path('baselinepolls');D.mkdir()
# The mapping should change no earlier wait. Restore precisely the start-of-window polls of the real PC
# before the delayed short4 completion; the first adapter mistakenly marked already waiting as launched.
for i in ('S01','S02','S03'):
 d=D/i;shutil.copytree('adapted/'+i,d)
 r=json.load(open(d/'record.json'))
 b=json.load(open('copies/live/PC/record.json'));a=b['anchor_s']*1000
 idx=[j for j,o in enumerate(r['http_polls']) if o['sched']=='short4'and o['t_send_ms']-a<37090 and o!=b['http_polls'][j]]
 for j in idx:r['http_polls'][j]=b['http_polls'][j]
 (d/'record.json').write_text(json.dumps(r)+'\n')
 (d/'restored').write_text(str(idx))
 out=sp.run(['python3','-B','frozen/check.py',str(d),str(d/'review.json')],text=True,capture_output=True)
 (d/'restored.out').write_text(out.stdout);(d/'restored.err').write_text(out.stderr)
 print(i,idx,out.stdout.splitlines()[-1])
with open('first-disposition.tsv','w')as f:
 for y in csv.DictReader(open('sealed/design.tsv'),delimiter='\t'):
  i=y['id']
  vals=[]
  for path in (pathlib.Path('raw1',i+'.out'),pathlib.Path('adapted',i,'out'),D/i/'restored.out'):
   vals.append(path.read_text().splitlines()[-1][8:] if path.exists() else '-')
  print(i,y['verdict'],*vals,sep='\t',file=f)
