// Short switch checks only. Each child is a new copy of the experimental service.
// Gaps before the anchor offset are deliberate. No Q08 scenario is judged here.
import {spawn} from 'node:child_process'
import {writeFileSync,chmodSync,readFileSync} from 'node:fs'
import pg from '/x/app/node_modules/pg/lib/index.js'
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
const pool=new pg.Pool({connectionString:process.env.DB})
const base='http://127.0.0.1:3000/'
for (const test of (process.env.RUNS||'T01 T02 T03 T04 T05 T06 K01 K04 K05 K06 H06 M02 M04 O01 O02 O03').split(' ')){
 const id=test.startsWith('M')?'fast':'medium'
 const target=id==='fast'?14:12
 const anchor=Date.now()-target*1000-100
 await pool.query('drop table if exists gap,attempt,occ,sched')
 writeFileSync('/ledger/'+id,'');chmodSync('/ledger/'+id,0o666)
 const c=spawn('node',['/x/app/service.mjs'],{env:{...process.env,PERIODS:JSON.stringify({[id]:id==='fast'?2000:6000}),ANCHOR:String(anchor),FIXTURE:test,COMMANDS:JSON.stringify({[id]:'sleep 2; echo "E $DUE $(date +%s%3N) 0" >> /ledger/'+id+'; exit 0'})},stdio:'inherit'})
 try {
   for(let n=0;n<20;n++){try{if((await fetch(base+id+'/create')).ok)break}catch{}await sleep(50)}
   const wait=test==='O03'?12700:test.startsWith('O')?9400:test==='K06'?4900:test.startsWith('M')?1100:2900
   const markers=[]
   if (test.startsWith('O')){
      await sleep(6200)
      markers.push((await (await fetch(base+id)).json()).occurrences.map(a=>[a.state,(a.due-anchor)/1000]))
      await sleep(1050)
      markers.push((await (await fetch(base+id)).json()).occurrences.map(a=>[a.state,(a.due-anchor)/1000]))
      await sleep(wait-7250)
   }else await sleep(wait)
   const h=await (await fetch(base+id)).json()
   console.log(JSON.stringify({test,markers,states:h.attempts?.map(a=>[a.state,(a.due-anchor)/1000]),occ:h.occurrences?.map(a=>[a.state,(a.due-anchor)/1000]),waiting:h.waiting?.next,ledger:readFileSync('/ledger/'+id,'utf8').trim().split('\n').map(x=>x.slice(0,1)).join('')}))
 }finally{c.kill('SIGKILL');await new Promise(r=>c.once('close',r));await sleep(test==='O03'?2300:120)}
}
await pool.end()
