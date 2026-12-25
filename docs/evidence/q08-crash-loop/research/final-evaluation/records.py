from pathlib import Path
import json,sys,copy,datetime,collections
def read(p):return json.loads(p.read_text())
def lines(p):return [json.loads(l)for l in p.read_text().splitlines()]
def wr(p,v):p.write_text(json.dumps(v)+'\n')
def wl(p,v):p.write_text(''.join(json.dumps(l)+'\n'for l in v))
def load(n):
 global r,b,f,c,j,d
 d=Path('raw/live')/n
 r=read(d/'record.json');b=r['anchor_s']*1000
 c=lines(d/'change.jsonl');j=lines(d/'snapshots.jsonl');f=read(d/'final_tables.json')
def delta(t):return round((t-b)/1000,4)if t else None
def utc(t):return datetime.datetime.fromtimestamp(t/1000,datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
def show(n):
 load(n)
 print(n,r['window_end_s'],b,[(q['trigger'],round(q['t_s'],2))for q in r['kills']],r['extra_kill_ts_s'])
 if n.startswith('PE'):print(str(r['e_stats'])[:700])
 for name,occ in r['history'].items():
  a=[(x[0],delta(int(x[1])),delta(int(x[2]))) for x in r['ledger'][name]]
  print(name,len(a),a[:30] if name.startswith('short') else (a[:10]+a[-4:] if len(a)>14 else a))
 if n=='PA':
  print('HTTP',next(x for x in r['http_polls']if x['waiting']))
  print('h',str(r['history']['culprit'])[:1250]); print('db',[(k,str(v)[:280]) for k,v in f.items()])
  print('C',[(x['tbl'],x['op'],x['new']) for x in c if x['tbl']=='attempt'][:2])
if __name__=='__main__':
 for n in sys.argv[1:]:show(n)
