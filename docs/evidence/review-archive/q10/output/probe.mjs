// Q10. Direct shell launch and same-UID cleanup pattern adapted from Q07-places.
import {spawn} from 'node:child_process'
import {readFileSync, readdirSync} from 'node:fs'
import {once} from 'node:events'
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
const read=p=>readFileSync(p,'utf8').trim(), mode=process.argv[2]
const log=x=>console.log(JSON.stringify(x)), cap=8192, now=()=>performance.now()
assert.equal(process.ppid,1)
assert.match(read('/proc/1/comm'),/^(docker-init|tini)$/)
assert.equal(read('/sys/fs/cgroup/pids.max'),'4196')
const shell=(uid,s,clean=false)=>spawn('/bin/sh',clean?['-c',s]:['-c','ulimit -p 512 && exec /bin/sh -c "$1"','sh',s],{
  detached:true,uid,gid:20000,env:{PATH:'/usr/bin:/bin'},stdio:clean?'ignore':['ignore','pipe','pipe']})
const check=shell(59999,'cat /proc/self/status /proc/self/limits; id -G')
let facts=''
check.stdout.on('data',d=>facts+=d)
assert.equal((await once(check,'close'))[0],0)
for(const x of [/^Uid:\s+59999\s+59999\s+59999\s+59999$/m,/^20000$/m,/^CapEff:\s+0+$/m,/^NoNewPrivs:\s+1$/m,/^Max processes\s+512\s+512/m])assert.match(facts,x)
log({mode,node:process.version,arch:process.arch,cap,mem:read('/sys/fs/cgroup/memory.max'),swap:read('/sys/fs/cgroup/memory.swap.max'),cpu:read('/sys/fs/cgroup/cpu.max')})
const left=uid=>readdirSync('/proc').filter(s=>/^\d+$/.test(s)).filter(p=>{
  try{let s=read('/proc/'+p+'/status');return +s.match(/^Uid:\s+(\d+)/m)[1]===uid&&!/^State:\s+Z/m.test(s)}
  catch(e){if(['ENOENT','ESRCH'].includes(e.code))return false;throw e}
}).length
async function clean(uid){
  for(let n=0;n<20;n++){
    const [code]=await once(shell(uid,'kill -9 -1 || { sleep 1 & kill -9 -1 && { wait; exit 0; }; exit 1; }',true),'exit')
    if(code===0&&left(uid)===0)return now()
    await new Promise(r=>setTimeout(r,10))
  }
  throw Error('unconfirmed cleanup')
}
// The sink accepts no writes during the trial. Retain every chunk in the
// control, or copy only the last cap bytes into a preallocated circular buffer.
function capture(stream,queue=false,busy=0){
  let n=0,eof=false,error=null
  const bytes=Buffer.alloc(cap), chunks=[]
  stream.on('data',d=>{
    if(queue)chunks.push(d)
    else {
      const start=Math.max(0,d.length-cap), pos=(n+start)%cap
      const copied=d.copy(bytes,pos,start)
      if(start+copied<d.length)d.copy(bytes,0,start+copied)
    }
    n+=d.length
    if(busy){const ms=busy;busy=0;Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,ms)}
  })
  stream.on('end',()=>eof=true)
  stream.on('error',e=>error=e.code??e.message)
  return ()=>{
    const k=n%cap
    let out
    if(queue){
      out=Buffer.alloc(Math.min(n,cap))
      for(let i=chunks.length-1,to=out.length;to>0;i--){
        const len=Math.min(to,chunks[i].length)
        chunks[i].copy(out,to-len,chunks[i].length-len)
        to-=len
      }
    }else out=n<=cap?bytes.subarray(0,n):Buffer.concat([bytes.subarray(k),bytes.subarray(0,k)])
    return {n,eof,error,held:queue?chunks.reduce((s,d)=>s+d.length,0):Math.min(cap,n),last:out.subarray(-12).toString('hex'),size:out.length}
  }
}
const t0=now(), base=process.memoryUsage.rss()
const usage=()=>({ms:Math.round(now()-t0),baseRSS:base,rss:process.memoryUsage.rss(),peakKiB:process.resourceUsage().maxRSS,cgroupPeak:+read('/sys/fs/cgroup/memory.peak')})
const marker=(i,j)=>'T'+i+'-end-'+j+'!'
async function pressure(i){
  const size=(mode==='ring32'?32:4)*1048576, markers=['out','err'].map(j=>marker(i,j))
  const cmd="sleep .1; set -e; head -c "+size+" /dev/zero; printf '"+markers[0]+"'; head -c "+size+" /dev/zero >&2; printf '"+markers[1]+"' >&2"
  const uid=31100+i, proc=shell(uid,cmd)
  const get=[proc.stdout,proc.stderr].map(s=>capture(s,mode==='queue4'))
  const closed=once(proc,'close')
  const [code,signal]=await once(proc,'exit')
  const atExit=get.map(f=>f()), cleanup=clean(uid)
  await closed
  const final=get.map(f=>f())
  await cleanup
  assert.equal(code,0)
  for(const [j,r] of final.entries()){
    assert.equal(r.error,null);assert.equal(r.eof,true)
    assert.equal(r.n,size+markers[j].length);assert.equal(r.size,cap)
    assert.ok(r.last.endsWith(Buffer.from(markers[j]).toString('hex')))
  }
  log({i,code,signal,atExit,final})
  return get
}
if(mode!=='ending'){
  const buffers=(await Promise.all(Array.from({length:8},(_,i)=>pressure(i)))).flat()
  const before=usage()
  const final=buffers.map(f=>f())
  log({...before,seen:final.reduce((s,r)=>s+r.n,0),retained:final.reduce((s,r)=>s+r.held,0)})
}
// A short failing shell. Its optional helper occupies both pipes, never
// writes after the handshake, and lives for eight seconds unless cleaned.
async function ending(i,helper,busy){
  const uid=31200+i
  const opening=helper?"setsid /bin/sh -c 'printf ready; exec sleep 8' & ":"printf ready; "
  const cmd=opening+"sleep .012; printf 'final-stdout'; printf 'final-stderr' >&2; exit 7"
  const begin=now(), proc=shell(uid,cmd)
  const get=[capture(proc.stdout,false,busy),capture(proc.stderr)]
  const snap=()=>get.map(f=>f())
  const closed=once(proc,'close').then(()=>({at:now(),state:snap()}))
  const [code,signal]=await once(proc,'exit')
  const exit=now(), early=snap()
  // The promise is created immediately. Neither result nor kill waits on the pipes.
  const cleanup=clean(uid).then(at=>({at,state:snap()}))
  const next=await new Promise(r=>setImmediate(()=>r(snap())))
  const empty=await cleanup, final=await closed
  assert.equal(code,7)
  const heard=states=>states.every((v,j)=>v.last===Buffer.from(j?'final-stderr':'final-stdout').toString('hex'))
  const complete=s=>s.every(v=>v.eof&&!v.error)
  const report={i,helper,busy,code,signal,exitMs:exit-begin,cleanAfter:empty.at-exit,closeAfter:final.at-exit,
    atExit:heard(early),atImmediate:heard(next),atClean:heard(empty.state),atClose:heard(final.state),
    bothEofAtExit:complete(early),early,final:final.state}
  log(report)
  assert.equal(final.state[0].n,17);assert.equal(final.state[1].n,12)
  assert.ok(report.atClose&&complete(final.state))
}
if(mode==='ending'){
  for(const busy of [0,32])for(const helper of [false,true])for(let i=0;i<8;i++)await ending(i,helper,busy)
  log(usage())
}
