const net=require('node:net')
const peers = new Set()
let armed=false
let report=(o)=>console.log(JSON.stringify({t:Date.now(),...o}))
function drain(p){
  for(const b of p.pending)p.front.write(b)
  p.pending=[]
}
function reset(){
  for (const p of peers) {
    drain(p)
    p.delay=false
    if (p.ended) p.front.destroy()
  }
  armed=false
}
net.createServer(front=>{
  const back=net.connect(5432,'db')
  const p={front,back,pending:[],delay:false,ended:false}
  peers.add(p)
  front.on('data',b=>{if (!back.destroyed)back.write(b)})
  back.on('data',b=>{
    if (p.delay) return
    if (p.pending.length || (armed && b.includes(Buffer.from('COMMIT\x00')))){
      p.pending.push(b)
      report({waiting:back.localPort})
    } else front.write(b)
  })
  back.on('connect',()=>p.port=back.localPort)
  back.on('close',()=>{
    p.ended=true
    if (!p.delay)front.destroy()
  })
  front.on('close',()=>{back.destroy();peers.delete(p)})
  front.on('error',()=>{});back.on('error',()=>{})
}).listen(5432,'0.0.0.0')
net.createServer(s=>{
  s.on('data',d=>{
    const [op,n]=String(d).trim().split(' ')
    if(op==='arm')armed=true
    if(op==='flush')for (const p of peers)drain(p)
    if(op==='open'){armed=false;for(const p of peers)drain(p)}
    if(op==='reset') reset()
    if(op==='delay')for (const p of peers)if(p.port==n)p.delay=true
    let state={t:Date.now(),op,armed,waiting:[],delay:[],ended:[]}
    for (const p of peers) {
      if(p.pending.length)state.waiting.push(p.port)
      if(p.delay)state.delay.push(p.port)
      if(p.ended)state.ended.push(p.port)
    }
    s.write(JSON.stringify(state)+'\n')
    if (op!=='status') report(state)
  });s.on('error',()=>{})
}).listen(9000,'127.0.0.1')
