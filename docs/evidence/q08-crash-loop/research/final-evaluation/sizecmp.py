from rejudge import *
runs=[p.parent for q in 'size/live size/ux size/canary previous/first previous/adapted previous/targeted'.split()for p in sorted(Path(q).glob('*/record.json'))]
assert len(runs)==207
allfn={k:runpy.run_path('size/'+k+'.py')['check_run']for k in ['check-976','cmp-A','cmp-B','cmp-C','cmp-D']}
out=open('size/compare.tsv','w')
for k,fn in allfn.items():
 a={}
 for p in runs:
  t,v,r=test(p,fn);a[p]=v
  print(k,p,v,';'.join(r),file=out)
  if p.name=='H05' or v=='ERROR':(Path('size')/(k+'-'+p.name+'.out')).write_text(t)
 if k=='check-976':orig=a
 print(k,sum(a[p]==orig[p]for p in runs),[str(p)for p in runs if orig[p]!=a[p]],collections.Counter(a.values()),flush=True)
