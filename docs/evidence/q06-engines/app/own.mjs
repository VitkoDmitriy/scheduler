// Candidate 1: our own engine. A loop asks the tables what to do.
import {randomUUID} from 'node:crypto'
import {RETRIES, WAIT, launch, serve, sleep} from './common.mjs'
import {accept, change, close, create, history, locked, schedules, setup, turn} from './store.mjs'
const running = new Map(), unlaunched = new Map(), asked = new Set()
const decide = id => locked(id, async (run, sched) => {
  const start = async due => {
    const attempt = randomUUID()
    unlaunched.set(id, attempt)
    await run('insert into attempt(id, sched, due) values($1, $2, $3)', [attempt, id, due])
    return {id: attempt, due}
  }
  const [open] = await run(`select due from occ where sched = $1 and state = 'open'`, [id])
  if (!open) { const due = await accept(run, sched); return due && start(due) }
  const [last] = await run('select * from attempt where sched = $1 and due = $2 order by n desc limit 1', [id, open.due])
  if (last.state === 'running' && last.id === unlaunched.get(id)) return sched.state === 'active' ? last : null
  if (last.state === 'running') await run(`update attempt set state = 'interrupted' where id = $1`, [last.id])
  if (sched.state === 'deleted') return void await close(run, sched, open.due, 'deleted')
  if (sched.state === 'paused') return null
  return last.state === 'failed' && sched.now < last.ended + WAIT ? null : start(open.due)
})
const save = (id, attempt, due, ok, ended) => locked(id, async (run, sched) => {
  const changed = await run(`update attempt set state = $2, ended = $3 where id = $1 and state = 'running' returning id`, [attempt, ok ? 'success' : 'failed', ended])
  if (!changed.length) return
  const [{failures}] = await run(`select count(*)::int failures from attempt where sched = $1 and due = $2 and state = 'failed'`, [id, due])
  if (ok || failures > RETRIES || sched.state === 'deleted') await close(run, sched, due, sched.state === 'deleted' ? 'deleted' : null)
})
async function finish(id, {id: attempt, due}, ended) {
  const ok = (await ended) === 0, at = Date.now()
  while (!(await save(id, attempt, due, ok, at).then(() => true, () => false))) await sleep(200)
  running.delete(id)
}
await setup()
serve({create, change: (id, to) => change(id, to, () => running.has(id), () => unlaunched.get(id)), history})
for (;; await sleep(50)) for (const id of await schedules().catch(() => [])) if (!running.has(id) && !asked.has(id)) asked.add(id) && turn(id, async () => {      // at most one decision waits, so a request is not held up
  const next = await decide(id)
  if (!next) return
  const {ended} = await launch(id, next.due)
  running.set(id, next.id)
  unlaunched.delete(id)
  finish(id, next, ended)
}).catch(() => {}).finally(() => asked.delete(id))
