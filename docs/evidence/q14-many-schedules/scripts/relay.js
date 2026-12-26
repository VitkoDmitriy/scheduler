const net=require('node:net')
const lag=4
let id=0
net.createServer(client=>{
 const seq=++id
 const server=net.connect(5432,'db')
 let started=false,count=0,bytes=0,wait=0
 client.on('data',b=>{
   if(!started){
     started=true
     const options=b.toString('latin1').match(/(?:transaction_timeout|lock_timeout|statement_timeout)=[0-9]+/g)
     console.log(JSON.stringify({seq,t:Date.now(),options}))
   }
   if(!server.destroyed)server.write(b)
 })
 server.on('data',b=>{
   const start=performance.now()
   setTimeout(()=>{
     if(!client.destroyed){
       client.write(b)
       count++;bytes+=b.length;wait+=performance.now()-start
     }
   },lag)
 })
 server.on('close',()=>setTimeout(()=>client.end(),lag+1))
 client.on('close',()=>{
    server.destroy()
    console.log(JSON.stringify({seq,count,bytes,lag,mean:count?wait/count:null}))
 })
 client.on('error',()=>{});server.on('error',()=>{})
}).listen(5432,'0.0.0.0')
