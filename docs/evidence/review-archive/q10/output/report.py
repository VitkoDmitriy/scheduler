"""Summarise the saved rows only, no containers."""
import json, sys, pathlib
trials=('queue4','ring4','ring32','ending')
for mode in trials:
    lines=pathlib.Path(mode+'-1.txt').read_text().splitlines()
    assert lines[-1]=='exit 0' and lines[-2]=='removed '+lines[1]
    objects=[json.loads(line) for line in lines if line.startswith('{')]
    meta,*rows,usage,state=objects
    assert meta['mode']==mode and not state['OOMKilled'] and state['ExitCode']==0
    if mode!='ending':
        assert len(rows)==8 and all(r['code']==0 and r['signal']==None for r in rows)
        n=32 if mode=='ring32' else 4
        assert usage['seen']==16*(n*1048576+11)
        assert usage['retained']==(usage['seen'] if mode=='queue4' else 16*8192)
        print(mode,'input, retained, start RSS MiB, max RSS MiB, group peak MiB, ms',usage['seen'],usage['retained'],round(usage['baseRSS']/1048576,2),round(usage['peakKiB']/1024,2),round(usage['cgroupPeak']/1048576,2),usage['ms'])
        pairs=[(r['i'],stream,x,y) for r in rows for stream,x,y in zip(('out','err'),r['atExit'],r['final'])]
        print('EOF streams at exit',sum(x['eof'] for _,_,x,y in pairs),'of',len(pairs))
        for i,stream,x,y in pairs:
            marker=('T%d-end-%s!'%(i,stream)).encode()
            assert y['eof'] and not y['error'] and y['n']==n*1048576+len(marker) and y['last'].endswith(marker.hex())
            if x['n']!=y['n']:
                assert not x['eof']
                print('late',i,stream,y['n']-x['n'],'marker at exit',x['last'].endswith(marker.hex()))
    else:
        assert len(rows)==32 and all(r['code']==7 and r['signal']==None for r in rows)
        print('busy_ms helper N bothMarkers_exit immediate cleanup close EOF_exit maxClean_ms maxClose_ms')
        for b in [0,32]:
            for h in [False,True]:
                g=[r for r in rows if r['busy']==b and r['helper']==h]
                assert len(g)==8 and all(r['atClose'] and [s['n']for s in r['final']]==[17,12] for r in g)
                print(b,h,len(g),*(sum(r[k]for r in g) for k in ['atExit','atImmediate','atClean','atClose','bothEofAtExit']),*(round(max(r[k] for r in g),3) for k in ['cleanAfter','closeAfter']))
