// Independent discrete-time simulation. Integer microseconds, per-round starts ranked
// once because a just completed short cannot overtake either waiting long.
// Build: c++ -O3 -std=c++17 verify.cpp -o verify
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cassert>
#include <vector>
using namespace std;
using Times=array<int,8>;
static uint64_t state;
static inline unsigned draw(){
    auto z=(state+=UINT64_C(0x9e3779b97f4a7c15));
    z=(z^(z>>30))*UINT64_C(0xbf58476d1ce4e5b9);
    z=(z^(z>>27))*UINT64_C(0x94d049bb133111eb);
    return unsigned((z^(z>>31))>>32);
}
static inline int U(int l,int h){return l+int((uint64_t(draw())*(h-l))>>32);}
static constexpr int P=3000000,cycle=5000000,endtime=40000000,inf=50000000;
// At each epoch either a delayed saved result, a previous interruption,
// or an accepted unstarted occurrence supplies the next priority.
struct Schedule {
    int due=0,rank=0,count=0;
    bool owes=true;
};
struct Config { int low,high,num; };
struct Totals { int min6=0,both=0,pair=0,single=0,zero=0; };
void trial(const Config& cfg, Totals& out){
    Schedule q[8];
    int next=U(5000,30000);
    for(int epoch=0;epoch<8;epoch++){
        int death=epoch==7?endtime:(epoch+1)*cycle+U(150000,350000);
        // Only polls and launches before the cutoff matter.
        int grid[112],size=0;
        for(int t=next;t<death;t+=U(50000,56000))grid[size++]=t;
        grid[size]=inf;
        next=death+U(cfg.low*1000,cfg.high*1000);
        if(!size)continue;
        auto poll=[&](int t){return int(lower_bound(grid,grid+size,t)-grid);};
        // Determine when a pending new occurrence can first be selected.
        Times ready{};
        int waiting=255;
        for(int j=0;j<8;j++){
            if(epoch==0)ready[j]=1; // first poll accepts, next dispatches
            else if(!q[j].owes){
                int p=poll(q[j].due+P);
                if(p==size){waiting&=~(1<<j); continue;}
                q[j].due=(grid[p]+4000)/P*P;
                q[j].rank=max(q[j].rank,q[j].due);
                q[j].owes=true;
                ready[j]=p+1;
            }
        }
        int lanes[2]={0,0};
        while(waiting){
            int lane=lanes[1]<lanes[0];
            int p=lanes[lane];
            if(p>=size)break;
            int id=-1,soon=size;
            for(int k=waiting;k;k&=k-1){
                int j=__builtin_ctz((unsigned)k);
                if(ready[j]<=p){
                    if(id<0||q[j].rank<q[id].rank)id=j;
                } else soon=min(soon,ready[j]);
            }
            if(id<0){lanes[0]=max(lanes[0],soon);lanes[1]=max(lanes[1],soon);continue;}
            waiting&=~(1<<id);
            auto &w=q[id];
            int launch=grid[p]+U(3000,20000);
            w.rank=launch; // interruption if not durably saved
            lanes[lane]=size;
            if(id<2)continue;
            int finish=poll(launch+500000+U(1000,20000));
            if(finish>=size)continue;
            int exit=grid[finish];
            int save=exit+U(3000,60000);
            int cleanup=U(0,3);
            lanes[lane]=poll(exit+(cleanup==0?0:(cleanup==1?U(10000,60000):U(50000,250000))));
            if(save>death)continue;
            w.count++; w.owes=false; w.rank=exit;
            int a=poll(max(save,w.due+P));
            if(a<size){
                w.due=(grid[a]+4000)/P*P;
                w.rank=max(w.rank,w.due);w.owes=true;
            }
            // All still-waiting longs carry older ranks than a second turn.
        }
    }
    int low=7,six=0;
    for(int i=2;i<8;i++) { low=min(low,q[i].count);six+=q[i].count==6; }
    out.min6+=low<6;
    out.both+=low<6||six>2;
    out.pair+=low==6&&six==2;
    out.single+=low==6&&six==1;
    out.zero+=low==7;
}
int main(int argc,char**argv){
    int part=atoi(argv[1]),i=0;
    vector<Config> configs={{160,230,100000},{150,250,60000},{150,500,20000},
        {400,600,20000},{150,1000,30000},{150,1200,30000},{150,1400,30000},{150,1600,30000},{150,1800,20000},{150,2000,20000}};
    for(int mid=800;mid<=1600;mid+=50)configs.push_back({mid-100,mid+100,mid>=950 && mid<=1150 ? 100000 : 30000});
    configs.push_back({1900,2100,15000});
    for(int hi:{1100,1150,1250,1300,1350,1450,1500})configs.push_back({150,hi,50000});
    for(auto cfg:configs){
        int id=i++;
        if(id%3!=part)continue;
        state=804200000+id;
        Totals o;
        for(int j=0;j<cfg.num;j++)trial(cfg,o);
        assert(o.min6<=o.both && o.both+o.single+o.pair+o.zero==cfg.num);
        printf("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%.5f\t%.5f\n",cfg.low,cfg.high,cfg.num,o.zero,o.single,o.pair,o.min6,o.both,100.*o.min6/cfg.num,100.*o.both/cfg.num);
        fflush(stdout);
    }
}

