from pathlib import Path
import json
for n in ('X16','X19','X25','X26'):
 root=Path('copies/ux')/n;data=json.loads((root/'record.json').read_text());A=data['anchor_s']*1000
 print('\n'+n,data['window_end_s'],'outages',data['outages'])
 print('trigger records',[(x['t_s'],x['running'].get('culprit'))for x in data['kills']])
 print('actual deaths',[(k['time_vm_ms']-A)*.001 for k in data['container_events'] if k['action']=='die'])
 for line in data['ledger']['culprit']:
  print('command',line[0],(int(line[1])-A)/1000,(int(line[2])-A)/1000)
 for y in map(json.loads,(root/'change.jsonl').read_text().splitlines()):
  x=y.get('new') or {}
  if y['tbl']=='attempt' and x.get('sched')=='culprit'and x.get('state')=='success':
   print('success due, committed (s)',(x['due']-A)/1000,(y['commit_ms']-A)/1000)
