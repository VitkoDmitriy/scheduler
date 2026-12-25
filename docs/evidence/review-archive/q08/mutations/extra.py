"""Additional one-event boundaries, kept separate from ordinary malformed fields."""
def extra_bases(bases,clone):
    # The last command writes just after commit. Receipt can be before,
    # inside, or after this interval without changing the ledger.
    for action in ('pause','delete'):
        r=clone(bases['live-E-'+action+'-down'])
        e=r['e_stats']
        anchor=r['anchor']*1000
        s=r['ledger']['culprit'][-1]
        assert s[0]=='S' and int(s[2])-anchor<e['confirmed_at_s']*1000
        s[2]=str(anchor+round(1000*e['confirmed_at_s'])+20)
        e['confirmed_at_s']=round(e['confirmed_at_s']+.07,3)
        bases['receipt-'+action]=r
    # Additional observer coverage on the last restart. No other work in this
    # history extends past it, so no retroactive conflict with an earlier GET.
    r=clone(bases['D-normal'])
    k=r['extra_kill_ts'][-1]
    r['outages'].append([k,k+.25,False])
    bases['durability']=r
    # Fixed run known to be missing one or more of the required seven results.
def extra(b,r,change,missing):
    if b.startswith('receipt-'):
        earlier=(r['history']['culprit']['attempts'][-1]['begun']-r['anchor']*1000)/1000
        later=(int(r['ledger']['culprit'][-1][2])-r['anchor']*1000)/1000
        p=['e_stats','confirmed_at_s']
        assert r['e_stats']['req_start_s']<earlier-.01<later<r['e_stats']['confirmed_at_s']
        for label,x,status,text in [
            ('before',earlier-.01,'FAIL','Even the earliest launch followed confirmation.'),
            ('within',(earlier+later)/2,'INCONCLUSIVE','Launch could be on either side of confirmation.'),
            ('after',later+.01,'PASS','Even the command line preceded confirmation.')]:
            change(label,p,round(x,3),text,'Pause and deletion in E',status)
        return True
    if b=='durability':
        idx=len(r['outages'])-1
        t=r['outages'][idx][0]
        for ms,answer in [(14999,'PASS'),(15000,'PASS'),(15001,'FAIL')]:
            change('duration-'+str(ms),['outages',idx,1],round(t+ms/1000,3),
                   'Restart took %d ms. The limit is inclusive.'%ms,'Limit for the culprit / restart',answer)
        return True
    return False
