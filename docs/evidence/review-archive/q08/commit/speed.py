from grouped import weight, z
p=[(i,*[weight*r for r in z.recalc(-i,False)]) for i in range(101)]
for m in (1,2): print('peak, speed-up in ms:',max((v[m],v[0]) for v in p))
print('shift, conditional, aligned (%)', [v for v in p if v[0]%25==0])
