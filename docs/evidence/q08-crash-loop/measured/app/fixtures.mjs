// Test witnesses only. Fixed names and dates, no decisions for unknown workloads.
import { ANCHOR, accept, locked, pool } from './store.mjs'
export const test = process.env.FIXTURE || ''
export const seconds = ms => (ms - ANCHOR) / 1000
export const sleep = ms => new Promise(resolve => setTimeout(resolve, Math.max(0, ms)))
export const waitTo = sec => sleep(ANCHOR + sec*1000 - Date.now())
const missing = dates => Object.fromEntries(dates.map(x => [x-2,x+2.4]))
// The open occurrence stays accepted while later dates pass. Each value is a
// release time, in seconds from the anchor, never a fabricated command line.
const windows = {
  A01:['long',{0:20}], A02:['fast',{6:32}], A03:['fast',{0:14.5,14:26.5}],
  A04:['medium',{0:13,12:25.3,24:36.8}], A05:['fast',missing([28,36])],
  A06:['long',{0:35}], A07:['fast',{0:16}], A08:['medium',{0:20}],
  A09:['fast',missing([28,46,52,56])], A10:['medium',{30:42.5,48:60.5}],
  A11:['fast',{46:52.4}], A12:['long',{30:46}],
  B01:['long',{0:31}], B02:['fast',missing([42,52,62,70])],
  B03:['medium',{42:54.5,54:66.4}], B04:['fast',{54:60.4}],
  B05:['culprit2',{0:76}], B06:['fast',{0:31}], B07:['medium',{0:32}],
  C03:['long2',{0:51}], D01:['long',{0:26}], D02:['fast',missing([28])],
  D03:['medium',{30:42.5}], D04:['long',{30:46}],
  F01:['long',{0:26}], F02:['long',{30:50}], F03:['fast',missing([28,36,42,54])],
  F04:['medium',{30:42.5,48:60.5}], F05:['fast',{30:36.4}],
  F06:['culprit',{0:58.45}], F07:['fast',{0:16}], F08:['medium',{0:18}],
  O01:['medium',{12:17}], O02:['medium',{12:17}], O03:['medium',{12:17}],
  K03:['long',{30:35}], M02:['fast',{14:18.4}], M04:['fast',{14:18.4}],
  G01:['fast',{14:18.4}], G03:['fast',{14:18.4}],
  T08:['fast',{12:15.35}], Z01:['fast',{58:59.25}]
}
export async function admission(run, sched, due) {
  const [id, dates] = windows[test] || []
  let t = id === sched.id ? dates[seconds(due)] : undefined
  if (test === 'C01' && sched.id === 'short1' || test === 'C02' && sched.id.startsWith('short') || test === 'C05' && /^short[456]$/.test(sched.id)) {
    const [{n}] = await run("select count(*)::int n from occ where sched=$1 and state='success'",[sched.id])
    if (n >= (test === 'C01' ? 5 : 6)) t=40.5
  }
  if (t !== undefined && sched.now < ANCHOR + t*1000) {
    sched.held_until=ANCHOR + t*1000
    await run("update sched set held_until=$2, held_why='fixed timetable' where id=$1",[sched.id,sched.held_until])
  }
}

// A real blocked writer. The parent holds the schedule lock until the
// contender is seen waiting. The stale reader uses its old row after the wait.
export async function contender(run, id, attempt) {
  const other = await pool.connect()
  try {
    await other.query('begin')
    const {rows:[old]} = await other.query('select state from attempt where id=$1',[attempt])
    const lockedRow=other.query('select id from sched where id=$1 for update',[id])
    const stop=Date.now()+330
    for (;;) {
      const [{waiting}] = await run('select pg_backend_pid()=any(pg_blocking_pids($1)) waiting',[other.processID])
      if (waiting) break
      if (Date.now()>stop) throw Error('contender never waited')
      await sleep(5)
    }
    return async () => {
      try {
        await lockedRow
        const {rows:[current]} = await other.query('select state from attempt where id=$1',[attempt])
        const state=test==='T02'?old.state:current.state
        if (state==='running') await other.query("update attempt set state='interrupted' where id=$1",[attempt])
        else await other.query('update sched set short_int=0 where id=$1',[id])
        await other.query('commit')
      } finally { other.release(true) }
    }
  } catch(e) { other.release(true); throw e }
}
export async function beforeSave(id,due,at) {
  if (id==='medium' && seconds(due)===12 && ['O01','O02','O03'].includes(test)) {
    if (test==='O02') {
      await locked(id,(run,s)=>accept(run,s))
      await sleep(550)
    }
    if (test==='O03') await waitTo(24.4)
  }
  if (id==='culprit' && (test==='R01'||test==='R02') && seconds(at)>=60) await sleep(3600)
  if (test==='Z01' && id==='fast' && seconds(due)===58) await waitTo(60.35)
}
export function message(id,h) {
  if (id==='culprit' && h.waiting?.until) {
    if (test==='M01') h.waiting.because='This schedule caused the crash'
    if (test==='M06') h.waiting.because='Interrupted. Cause unknown'
    if (test==='M07') h.waiting.because=null
    if (test==='M08') h.waiting.until=null
    if (test==='M09') h.waiting.next='first attempt'
  }
  if (id==='fast' && h.waiting?.due===ANCHOR+14000) {
    if(test==='M02') h.waiting.due+=2000
    if(test==='M04') h.occurrences=h.occurrences.filter(o=>o.due!==ANCHOR+14000)
  }
  if(test==='M03' && id==='culprit' && h.waiting?.until)
    h.waiting.because='paused'
  if(test==='M05' && id==='fast' && seconds(Date.now())>25)
    h.attempts=h.attempts.filter(a=>a.due!==ANCHOR+14000)
  if(test==='M11' && id==='culprit' && !h.waiting && h.attempts?.length && h.state==='active' && seconds(Date.now())>61)
    h.waiting={due:ANCHOR,next:'recovery',until:ANCHOR+43000,because:'fixed timetable'}
  if(test==='G03' && id==='fast' && h.waiting?.due===ANCHOR+14000) h.awaiting=[]
  return h
}
