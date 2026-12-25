"""Reconstruct the single rejection. Two fresh streams bracket the measured range
and refine the near-threshold estimate around a one-second restart."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp
s=Path('verify.cpp').read_text().split('int main(')[0]
s=s.replace('void trial(','bool trace=false;\nvoid trial(')
s=s.replace('int launch=grid[p]+U(3000,20000);', '''int launch=grid[p]+U(3000,20000);
            if(trace)printf("epoch=%d job=%d date=%d rank=%d launch=%d\\n",epoch,id,w.due,w.rank,launch);''')
s=s.replace('w.due=(grid[a]+4000)/P*P;', '''if(trace)printf("  save=%d accept=%d\\n",save,grid[a]+4000);
                w.due=(grid[a]+4000)/P*P;''')
s+=r'''
int main(int argc,char**argv){
    const int j=atoi(argv[1]);
    state=j==0?804200000:804210000+j;
    Config range[]={{160,230,100000},{156,269,100000},{950,1150,200000}};
    auto cfg=range[j];
    Totals out;
    for(int i=0;i<cfg.num;i++){
        auto snap=state;
        int prev=out.both;
        trial(cfg,out);
        if(j==0&&prev!=out.both) {
            printf("Replay, zero-based index %d\n",i);
            auto finish=state;
            trace=true; state=snap;
            Totals copy; trial(cfg,copy);
            assert(copy.both==1&&state==finish); trace=false;
        }
    }
    printf("%d to %d ms, %d repeats, min %d combined %d, two sixes %d\n",cfg.low,cfg.high,cfg.num,out.min6,out.both,out.pair);
}
'''
Path('trace.cpp').write_text(s)
sp.run(['clang++','-std=c++17','-O3','trace.cpp','-o','trace'],check=True,timeout=10)
def run(i):
    return sp.check_output(['./trace',str(i)],timeout=15,text=True)
try:
    with ThreadPoolExecutor(max_workers=3) as pool:
        outputs=list(pool.map(run,[0,1,2]))
    Path('trace.txt').write_text(''.join(outputs))
    print('\n'.join(s.strip().splitlines()[-1] for s in outputs))
finally:
    Path('trace').unlink()
