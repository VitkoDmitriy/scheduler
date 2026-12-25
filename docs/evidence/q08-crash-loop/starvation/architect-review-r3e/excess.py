from paper68 import calc
for T in (3600,86400):
 for names in ('H','Habcdef','Habcdefghijklmnopqrstuvwabcdefg'[:24]):
    assert len(set(names))==len(names)
    others={i:(365*86400000,10030) for i in names}
    offset={k:i*20000 for i,k in enumerate(names+'X')}
    warm=[i*20000+v for i in range(len(names)) for v in (1000,4000)]
    a=calc('Z',names+'X',faults=[5000],T=T*1000,offset=offset,warm=warm,others=others,alltime=True,limit=len(warm)+27)
    assert all(len(a.saves[k])==1 and a.jobs[k].n==2 and a.jobs[k].solo==2 for k in names)
    w,cap,when,k,n,charge=max(a.waits)
    print(T,len(names),n, w/1000,cap/1000,'excess',(w-cap)/1000,'at',when/1000, 'strikes',charge)
