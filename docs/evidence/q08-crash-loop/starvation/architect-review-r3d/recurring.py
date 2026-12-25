from pathlib import Path
src=Path('paper67.py').read_text().split('if __name__')[0]
src=src.replace('limit=80,','limit=80,period=180000,').replace('180000,2030','period,2030')
exec(src)
for n in range(1,4):
 ids='XYZ'[:n]
 for f in [6,30,300,600]:
  for P in [60,600,900,1800,3000,3600,3700,4000,5000]:
   times=[]
   for v in ('g','gp'):
    z=calc('Z',ids+'H',variant=v,rec=True,period=1000*P,offset={k:round(3615000*i/n)for i,k in enumerate(ids)},faults=[f*1000]*n,limit=115)
    times.append(z.saves['H'].get(0,'-'))
   if '-' in times: print(ids,f,P,times)
