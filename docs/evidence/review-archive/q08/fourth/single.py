exec(open('direct.py').read().replace("open('direct.jsonl','x')","open('single.jsonl','x')").split("test('baseline',c")[0])
r=deepcopy(c)
w=next(a for a in r['hold_samples'] if a[1]=='short1' and 6<a[0]<7)
r['brackets']['short1:0']=[w[3],w[0]+0.107];r['last_without']['short1:0']=w[3]
for t in (6598,6653):
 r['history']['short1']['occurrences'][1]['accepted']=z+t
 test('single-response-'+str(t),r)
r=deepcopy(c)
# Prefetch while result handler awaits inherited pipe; accepted 6.644, callback 6.74, positive read not until 6.76.
r['brackets']['short1:0'][1]=w[0]+0.107
r['history']['short1']['attempts'][0].update(ended=z+6740,ran=652)
test('delayed-callback-96',r)
