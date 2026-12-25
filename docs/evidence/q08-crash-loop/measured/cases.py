R=[]      # id, workload, service. The other columns are unused here
for w in ['A','B','C','D','F','E-pause-down','E-delete-down','E-pause-lost','E-delete-lost']:
    for m in ['r3d','sp','unprotected']:
        for n in range(1,11): R.append((f'{w}.{m}.{n}',w,'live '+m,'','','','',''))
