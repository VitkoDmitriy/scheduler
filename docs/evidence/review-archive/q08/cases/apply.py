"""Recreate the fixtures from the untouched q08-final4/app. Run once on a clean copy."""
from pathlib import Path
def change(path,old,new):
 s=path.read_text()
 assert s.count(old)==1, old
 path.write_text(s.replace(old,new))
p=Path("app/service.mjs")
def sub(a,b): change(p,a,b)
sub("import http", """import {test, waitTo, seconds, admission, contender, beforeSave, message} from './fixtures.mjs'
import http""")
sub("= TT.A ??", """= ['R02','R03'].includes(test) ? [0,3,18,43,59.45] : test==='R04' ? [0,3,18,43,95] : TT.A ??""")
sub("= TT.F ??", """= test==='R05' ? [0,21,46,87] : TT.F ??""")
sub("if (due) open = {due}", "if (due) { open = {due}; if (test) await admission(run,sched,due) }")
sub("if (last?.state === 'running') {", """if (last?.state === 'running') {
    if (test==='H04' && id==='long' && !sched.short_int) {
      await run("update sched set short_int=1 where id=$1",[id])
      await run("update attempt set state='failed',why='crashed' where id=$1",[last.id])
      return null
    }""")
sub("  return {id: attempt, due: open.due, uid: sched.uid}", """  const next = {id: attempt, due: open.due, uid: sched.uid}
  if (test==='K05' && id==='medium' && seconds(open.due)===12) {
    next.child=await start(id,next)
    await sleep(180)
  }
  return next""")
sub("    await run(`update attempt set state = 'interrupted' where id = $1`, [last.id])", '    if (test===\'H07\' && id===\'long\') {\n      await run("delete from attempt where id = $1",[last.id])\n    } else await run("update attempt set state = \'interrupted\' where id = $1",[last.id])')
sub("  await locked(id, async (run, sched) => {\n    const changed", """  let join
  await locked(id, async (run, sched) => {
    const target = id==='medium' && seconds(due)===12
    if (target && ['T01','T02'].includes(test)) join=await contender(run,id,attempt)
    if (target && test==='T03') {
      await run('savepoint phantom')
      await run("update attempt set state='failed' where id=$1",[attempt])
      await run('rollback to phantom')
      await run('release savepoint phantom')
    }
    if (target && test==='T04') await sleep(350)
    if (target && test==='H01') code='exit 19'
    if (target && test==='H02') ok=false
    if (id==='long' && test==='H03' && seconds(due)===0) ran=at-due
    if (target && test==='H05') at-=800
    const changed""")
sub("  running.delete(id)", """  if(join) await join()
  running.delete(id)""")
sub("  const end = await ended(child)", """  if (test==='O01' && id==='medium' && seconds(due)===12)
    waitTo(18.15).then(()=>locked(id,(run,s)=>accept(run,s)))
  if(test==='H06' && id==='medium' && seconds(due)===12)
    await save(id,attempt,due,true,Date.now(),'exit 0','exit 0',0)
  const end = await ended(child)""")
sub("  await until(() => save(id,", """  if (test) await beforeSave(id,due,at)
  if(test==='K06' && id==='medium' && seconds(due)===12) {
    await until(()=>save(id,attempt,due,true,at,why,code,ran))
    await sleep(450)
    await start(id,{due,uid})
    return
  }
  await until(() => save(id,""")
sub("const start = (id, {due, uid}) => shell", """const start = (id, {due, uid}) => {
  const iso=new Date(due).toISOString()
  const suffix=(test==='K01' && id==='medium' && seconds(due)===12) ||
    (test==='K03' && id==='long' && seconds(due)===30 && seconds(Date.now())>40) ? '/again':''
  const envDue=test==='K02' && id==='long' && due===ANCHOR && seconds(Date.now())>9 ? new Date(due+30000).toISOString():iso
  return shell""")
sub("SCHEDULER_IDEMPOTENCY_KEY: `${id}/${new Date(due).toISOString()}`, SCHEDULER_DUE_TIME: new Date(due).toISOString()", "SCHEDULER_IDEMPOTENCY_KEY: `${id}/${iso}${suffix}`, SCHEDULER_DUE_TIME: envDue")
sub("return child })\n\nconst shown","return child })\n}\n\nconst shown")
sub("const child = await start(id, next)","""const child = next.child ?? await start(id, next)
    if(test==='K04' && id==='medium' && seconds(next.due)===12) await start(id,next)""")
sub("while (!(await setup()", """if (test==='R06' && seconds(Date.now())>0 && seconds(Date.now())<15) await sleep(15800)
while (!(await setup()""")
sub("      const code = await change", """      if(test==='E01' && seconds(Date.now())<18) {r.statusCode=503;return r.end('retry')}
      const code = await change""")
sub("      r.statusCode = code;", """      if ((test==='E02'||test==='E03') && code===200 && id==='culprit' && to!=='active') {
        setTimeout(async()=>{
          const h=await history(id)
          await start(id,{due:ANCHOR,uid:h.uid})
        },700)
      }
      r.statusCode = code;""")
sub("    } else r.end(JSON.stringify({...await shown(id)}))", """    } else {
      const h=await shown(id)
      if(test==='M10' && id==='culprit' && h.waiting?.until && h.waiting.until-Date.now()<165) await sleep(210)
      r.end(JSON.stringify(test ? message(id,h) : h))
    }""")
p=Path('app/store.mjs')
sub('  const due = lastDue(sched.now, sched.period), before = due - sched.period', """  const latest = lastDue(sched.now,sched.period)
  const due = process.env.FIXTURE==='O03' && sched.id==='medium' && sched.cursor===ANCHOR+12000 && latest>=ANCHOR+24000 ? latest-sched.period : latest
  const before = due - sched.period""")
sub("  await run('insert into gap values", """  if (process.env.FIXTURE==='G01' && sched.id==='fast') return
  if (process.env.FIXTURE==='G02' && sched.id==='culprit' && why.endsWith('deleted')) why='paused'
  await run('insert into gap values""")


sub("  if (sched.state === to) return 200","""  if (sched.state === to) {
    if (process.env.FIXTURE==='E04') return 409
    return 200
  }""")
sub("export async function locked", """let rolledBack=false, dropped=false
export async function locked""")
sub("  const run = async (text, values) => (await client.query(text, values)).rows", """  let fault = ''
  const run = async (text,values) => {
    if(id==='medium' && values?.[1]==='success' && text.startsWith('update attempt set state = $2')) fault=process.env.FIXTURE
    return (await client.query(text,values)).rows
  }""")
sub("    await run('commit')", """    if(fault==='T06' && !rolledBack) {
      rolledBack=true
      await run('rollback')
      throw Error('abort first save')
    }
    if(fault==='T05' && !dropped) {
      dropped=true
      client.connection.stream.pause()
      client.query('commit').catch(()=>{})
      await new Promise(resolve=>setTimeout(resolve,230))
      throw Error('discard COMMIT response')
    }
    if(process.env.FIXTURE==='T07' && id==='long' && result?.due===ANCHOR && Date.now()<ANCHOR+950)
      await new Promise(resolve=>setTimeout(resolve,1300))
    await run('commit')""")
sub("  await run('insert into occ(sched, due, accepted)", """  if(process.env.FIXTURE==='T08' && sched.id==='fast' && due===ANCHOR+14000)
    await new Promise(resolve=>setTimeout(resolve,850))
  await run('insert into occ(sched, due, accepted)""")
p=Path("app/service.mjs")
sub("const TIMETABLE_B_S = TT.B", "const TIMETABLE_B_S = test==='R07' ? {culprit1:[0,6,22,47,76],culprit2:[0,31,53,76]} : TT.B")
sub("if (taken < SLOTS)", "if (taken < SLOTS + (test==='C04' ? 1 : 0))")
