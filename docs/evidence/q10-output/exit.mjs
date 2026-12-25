// architect, own short version. Is the last line of stderr there at 'exit', and when do both streams end?
import {spawn} from 'node:child_process'
const once=(e,n)=>new Promise(r=>e.once(n,(...a)=>r(a)))
const one=async(cmd)=>{const c=spawn('/bin/sh',['-c',cmd],{stdio:['ignore','pipe','pipe']});let err='';c.stderr.on('data',d=>err=(err+d).slice(-8192));c.stdout.resume()
  const ends=Promise.all([once(c.stdout,'end'),once(c.stderr,'end')]);await once(c,'exit');const t=performance.now(),at=err.includes('LAST')
  await ends;return{at,after:err.includes('LAST'),ms:performance.now()-t}}
const run=async(name,cmd)=>{const r=[];let i=0;await Promise.all(Array.from({length:8},async()=>{while(i++<60)r.push(await one(cmd))}))
  const m=r.map(x=>x.ms).sort((a,b)=>a-b);console.log(name.padEnd(34),`runs ${r.length} missing at exit ${r.filter(x=>!x.at).length}, after end ${r.filter(x=>!x.after).length}, wait median ${m[m.length>>1].toFixed(1)} max ${m.at(-1).toFixed(1)} ms`)}
await run('ends at once','echo LAST >&2; exit 1')
await run('12 ms before the last line','sleep .012; echo LAST >&2; exit 1')
await run('works 200 ms, then fails','echo a; sleep .2; echo LAST >&2; exit 1')
await run('node script that throws',`node -e "setTimeout(()=>{throw new Error('LAST')},20)"`)
