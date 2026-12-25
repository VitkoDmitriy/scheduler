from hard import hard
from paper68 import calc
for i,(o,q) in enumerate(hard(9500),1):
 a=calc('Z',o,**q,limit=125)
 if a.jobs['H'].history:continue
 a=calc('Z',o,**q,limit=900)
 print(i,o,len(o),q['T']//1000,q['rec']or'-',q['faults'],'save',list(a.jobs['H'].history.values()),'others',[(k,len(j.history))for k,j in a.jobs.items() if j.history], 'elapsed',a.deaths[-1])
