from pathlib import Path
import json,collections
print('## Run-by-run results\n')
print('Every measurement batch including the clocks is listed. Each process exit status is separate from the checker outcome. Loss of a response, an HTTP failure or a failed check in an intentionally defective service is part of the recording. No runs retried.\n')
print('| UTC start | Tag | Exit | Elapsed s | Outcome |\n|---|---|---|---:|---|')
lines=Path('log.txt').read_text().splitlines()
assert len(lines)==34
for l,h in zip(lines[::2],lines[1::2]):
 day,clock,arm,act=l.split()
 assert h.split()[2]==arm and act=='start'
 z=Path('measured')/arm
 out=[]
 for p in sorted(z.glob('*/record.json')):
  name=p.parent.name
  j=json.load(open(p))
  if not j['record_enabled']:out.append(name+' external only')
  else:
   v=(z/(name+'.verdict')).read_text().splitlines()
   out.append(name+' '+v[-1].split(' ',1)[1])
  if j['kill_errors']:out.append(str(j['kill_errors']))
 if not out:out.append('duration '+str(len((z/'run.out').read_text().splitlines())-2))
 print('|',' | '.join([clock[:8],arm,(z/'status').read_text(),h.split()[-1],', '.join(out)]),'|')
print('\n## Reported reasons in the additional controls\n')
for p in sorted(Path('measured').glob('*/*.verdict')):
 if p.stem.startswith('P'):continue
 print('###',p.stem)
 for x in p.read_text().splitlines():
  if x.startswith(('UNCLEAR','FAILED','REVIEW','VERDICT')): print('   ',x)
 print()
