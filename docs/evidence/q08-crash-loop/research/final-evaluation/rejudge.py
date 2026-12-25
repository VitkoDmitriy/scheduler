import ast,collections,csv,contextlib,io,json,pathlib as P,runpy,sys,traceback
Path=P.Path
def test(run,fn):
 with contextlib.redirect_stdout(io.StringIO()) as out:
  try:fn(run)
  except Exception:traceback.print_exc(file=out)
 t=out.getvalue();l=t.splitlines();v=next((r[8:]for r in l if r.startswith('VERDICT ')),'ERROR')
 return t,v,sorted(set(r.split('|')[1].strip()for r in l if r.startswith(('FAILED','UNCLEAR'))))
def work():
 fn=runpy.run_path('frozen/check.py')['check_run']
 a=next(x for x in ast.parse(Path('frozen/verify_all.py').read_text()).body if isinstance(x,ast.Assign) and x.targets[0].id=='INTENDED')
 mi=ast.literal_eval(a.value)
 rows=[list(map(str.strip,l.split('|')[1:-1])) for l in Path('previous/cases.md').read_text().splitlines()[5:]if l.startswith('| ')]
 assert len(rows)==139
 exp={r[0]:r for r in rows};dest=Path('rejudge');dest.mkdir()
 S={r.split()[0]:r.split()[1]for r in open('previous/first-disposition.tsv')}
 with open(dest/'runs.tsv','w')as f:
  for d in ['raw/live','raw/ux','raw/live-norec','previous/first','previous/adapted','previous/targeted']:
   count=collections.Counter()
   for rec in sorted(Path(d).glob('*/record.json')):
    k=rec.parent.name
    t,v,r=test(rec.parent,fn)
    tag=rec.parent.parent.name
    (dest/(tag+'-'+k+'.out')).write_text(t);count[v]+=1
    row=exp.get(k,['','','','','',S.get(k,''),'',''])
    intended=mi.get(k,[])
    print(tag,k,row[5],v,row[4],row[6],','.join(r),','.join(intended),bool(set(intended)&set(r)) if intended else '-',sep='\t',file=f,flush=True)
   print(d,count,flush=True)
if __name__=='__main__':work()
