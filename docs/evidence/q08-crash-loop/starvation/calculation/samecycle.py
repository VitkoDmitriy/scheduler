# architect, calculation only: is the endless cycle that architect-review proved for R3e the same one under R3d?
src_=open('./alternatives.py').read(); exec(src_[:src_.index("\nfor lbl,s in cases:")])
s=cases[3][1]; tr={}
for v in ('R3d','R3e'):
    st,*_=simulate(s,h,v=v); tr[v]=[(round(t,3),run,tuple((i,p,round(l,2),hu,dl,w) for i,n,p,l,hu,dl,o,w in state)) for t,run,state in LOG]; runs=[r for t,run,_ in LOG for i,r in run if i=='h']; print(v,'crashes',len(LOG),'attempts of the command',len(runs),'longest',max(runs),'results',len(st['h']['saved']))
print('all crashes, times, waits and runs identical in R3d and R3e:',tr['R3d']==tr['R3e'])
L=tr['R3d']
for n in range(1,100):
    ok=[i for i in range(len(L)-n) if L[i][1:]==L[i+n][1:]]
    if ok and all(L[i][1:]==L[i+n][1:] for i in range(ok[0],len(L)-n)) and len(L)-n-ok[0]>3*n: print(f'R3d: from crash {ok[0]+1} on, everything repeats every {n} crashes, {L[ok[0]+n][0]-L[ok[0]][0]:.1f} s, until the end of the 30 days'); break
else: print('no repetition found')
