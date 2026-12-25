from math import lgamma,log,log1p,exp
import csv,sys
# right tail of P(X<=k) by backwards recurrence from k
def upper(k,n):
    l=k/n;h=1
    for _ in range(41):
        p=(l+h)/2; prob=exp(lgamma(n+1)-lgamma(n-k+1)-lgamma(k+1)+k*log(p)+(n-k)*log1p(-p)); s=prob
        for i in range(k,0,-1):
            prob *= i/(n+1-i) * ((1-p)/p)
            s+=prob
            if prob<1e-17:break
        if s>.05:l=p
        else:h=p
    return h
for k,n in [(6136,12000),(7445,12000),(1,24),(1,44)]:
 u=upper(k,n)
 print(k,n,'95% one-sided percent',u*100,'iid pair upper percent',u*u*100,'iid pair estimate percent',100*(k/n)**2)
x=sys.argv[1]
data=[d for d in csv.DictReader(open(x+'/outages.tsv'),delimiter='\t') if d['run'].isdigit()]
print('ten new',len(data),min(d['restart'] for d in data),max(d['restart'] for d in data))
data=list(csv.DictReader(open(x+'/paired-traces.tsv'),delimiter='\t'))
print('long starts + short acceptances paired to 1ms',sum(max(float(d[k]) for k in ('long_delta','accept_delta'))<.001001 for d in data),'of',len(data))
for group in ['original','prospective','pooled']:
 rows=[d for d in data if d['cohort']==group]
 print('unique within cohort',group,sum(max(float(d[k]) for k in ('long_delta','accept_delta'))<.001001 for d in rows),'of',len(rows))
