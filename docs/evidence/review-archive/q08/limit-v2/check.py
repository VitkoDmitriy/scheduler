"""Q08-35 independent calculation only. Integer ms. Two identical places start a pair together.
L is the pair of 9 s commands. A, B, C are the three pairs of 0.5 s commands.
All due at 0 and every 3000 ms. Nothing else runs and no protection is present.
"""
def verify(tag,offsets,first_pair_cleanup,answer1):
    # A free schedule accepts as soon as its result is saved. This can precede or
    # follow cleanup. Every next due date here is already past at that point.
    # All pairs have simultaneous starts. Sort afresh at every place release.
    state={s:(0,0,0) for s in 'LABC'} # ready, oldest eligible timestamp, accepted due
    output={s:[] for s in state}
    trace=[]
    print(tag,'all times in ms')
    for i,offset in enumerate([30]+offsets):
        t=i*5000+offset
        answer=(i*5000+(answer1 if i==1 else offset-20)) if i else 0
        assert i==0 or 0<=answer-i*5000<=2000
        assert answer<=t
        if i:state['L']=(answer,state['L'][1],0)
        print('kill',i*5000 if i else '-', 'answer',answer,'first',t, 'order with start, wait since, due',end=' ')
        order=''
        while True:
            eligible=[s for s in state if state[s][0]<=t]
            s=min(eligible,key=lambda s:(state[s][1],'LABC'.index(s)))
            ready,rank,due=state[s]
            order+=s
            print('%s(%d,%d,%d)'%(s,t,rank,due),end=' ')
            assert rank<=t and ready<=t and due<=ready
            end=t+(9000 if s=='L' else 500)
            if s=='L':
                if i<7:
                    kill=(i+1)*5000
                    assert t<kill<end
                    state[s]=(kill,t,due)
                else:
                    assert end+60<=59000
                    output[s].append(end+60)
                break
            save=end+60
            cleanup=first_pair_cleanup if i==1 and len(order)<=2 else 20
            release=end+cleanup
            assert max(release,save)<(i+1)*5000
            assert save>=due+3000
            newdue=save//3000*3000
            output[s].append(save)
            state[s]=(max(save,release),max(end,newdue),newdue)
            t=release
        print();trace.append(order)
    counts=[len(output[s]) for s in 'ABC']
    print('order',*trace,'results',counts,'long saved',output['L'])
    print('saves',output)
    return counts
if __name__=='__main__':
    assert verify('fast regular', [420]*7,20,400)==[7,6,6]
    rest=[420,1420,420,420,1940,420]
    assert verify('variable, both clocks below 2 s',[1960]+rest,250,1940)==[6,6,5]
    assert verify('variable, quick replies, 20 ms cleanup',[2420]+rest,20,1950)==[6,6,5]
