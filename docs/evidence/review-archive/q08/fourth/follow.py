exec(open('direct.py').read().replace("open('direct.jsonl','x')","open('follow.jsonl','x')").split("test('baseline',c")[0])
r=read('submitted/E2/0*');z=r['anchor']*1000
print('extra_kills',r['extra_kill_ts'],'anchor',z,'window',r['window_end'])
print(r['ledger']['long'][-3:]);print(r['history']['long']['attempts'][-2:])
test('base-E2',r,'PASS')
r['ledger']['long'][-1][3]+='-recovery'
test('regenerated-key-in-window-date',r)
r=read('submitted/E2/3*')
print(r['history']['culprit']['gaps']);r['history']['culprit']['gaps'][0]['why']='busy, paused';test('delete-gap-as-pause',r)
r=read('submitted/D/0*')
a=next(a for a in r['history']['long']['attempts'] if a['due']==r['anchor']*1000 and a['state']=='success')
print('duration ms',a['ran'],'begun to end ms',a['ended']-a['begun'],'since due ms',a['ended']-a['due'])
a['ran']=a['ended']-a['due']
test('interruption-time-in-duration',r)
