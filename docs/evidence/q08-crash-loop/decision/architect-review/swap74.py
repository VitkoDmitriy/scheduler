from compare_all import run_ar_sim
base = [dict(id='culprit', p=30, dur=2.0, role='c', fault=1.0, first_only=False),
        dict(id='fast', p=2, dur=0.2, role='h'), dict(id='medium', p=6, dur=2.0, role='h'), dict(id='long', p=30, dur=10.0, role='h')]
for perm in range(4):
    scheds=[dict(s,uid=30000+((i+perm)%len(base)))for i,s in enumerate(base)]
    st, crs, _, dlb=run_ar_sim(scheds,8,60,3600,fixed_kills=(),restart_fn=lambda:.3,end_limit=210,stop_when_settled=True)
    print(perm,len(crs),{k:sum(t<=60 for t in row['saved'].values())for k,row in st.items()if k in ('fast','medium','long')})
