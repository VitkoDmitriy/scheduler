// architect: edge cases for the wording of the decision. Usage: node edge.mjs <path to croner 11.2.1>
import {pathToFileURL} from 'node:url'; import {readFileSync} from 'node:fs'
const dir=process.argv[2], pkg=JSON.parse(readFileSync(dir+'/package.json')); const {Cron}=await import(pathToFileURL(dir+'/dist/croner.js'))
console.log('croner',pkg.version,'node',process.version,'tz',process.versions.tz)
const o=tz=>({mode:'5-part',fixedTimeRule:'no-wildcard',timezone:tz,paused:true})
const seq=(p,tz,from,to)=>{const c=new Cron(p,o(tz)),f=[];let d=new Date(from);const e=new Date(to);while((d=c.nextRun(d))&&d<=e)f.push(d.toISOString().slice(5,16))
  const b=[];let x=new Date(+e+1);while((x=c.previousRuns(1,x)[0])&&x>new Date(from))b.unshift(x.toISOString().slice(5,16));console.log(tz.padEnd(20),p.padEnd(18),f.join(' ')||'none',f.join()===b.join()?'| backwards same':'| BACKWARDS DIFFERENT '+b.join(' '))}
seq('15 23 * * *','America/Nuuk','2026-03-27T12:00Z','2026-03-30T12:00Z')
seq('30 0 * * *','America/Havana','2026-03-07T00:00Z','2026-03-10T00:00Z')
seq('30 2 * * *','Europe/Berlin','2026-03-28T00:00Z','2026-03-30T12:00Z')
seq('30 2 * * *','Europe/Berlin','2026-10-24T00:00Z','2026-10-26T12:00Z')
for(const p of ['0 1-5/2 * * *','0 1,3,5 * * *','*/30 2 * * *','0,30 2 * * *']) {seq(p,'Europe/Berlin','2026-10-24T21:00Z','2026-10-25T08:00Z');seq(p,'Europe/Berlin','2026-03-28T21:00Z','2026-03-29T08:00Z')}
seq('15 2 * * *','Australia/Lord_Howe','2026-10-02T12:00Z','2026-10-04T18:00Z')
for(const p of ['0 0 31 2 *','0 0 29 2 *','0 0 * * 7','0 0 * * 0','1foo * * * *','*/0 * * * *','60 * * * *','5-1 * * * *']) {const t=performance.now();let r;try{r=new Cron(p,o('UTC')).nextRun(new Date('2096-03-01T00:00Z'))?.toISOString()??'never'}catch(e){r='refused: '+e.message}console.log(p.padEnd(14),r,(performance.now()-t).toFixed(1)+' ms')}
