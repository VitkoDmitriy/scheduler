// Throwaway prototype for Q02: interval schedules, two recovery rules, optional defects.
import pg from 'pg'; import http from 'node:http'; import {spawn} from 'node:child_process'; import fs from 'node:fs'
const {MODE, DEFECT = '', CRASH_AT = '', RETRY = '', ANCHOR, INTERVAL, SCHEMA, SCHEDS} = process.env
// Startup check: is this container certain to die with the service?
const own = process.pid === 1 || (process.ppid === 1 && ['docker-init', 'tini'].includes(fs.readFileSync('/proc/1/comm', 'utf8').trim()))
const others = fs.readdirSync('/proc').filter(p => /^\d+$/.test(p) && +p !== 1 && +p !== process.pid)      // and is nothing else alive in it?
if (DEFECT === 'half-clean') try { process.kill(+fs.readFileSync('/tmp/helper-a', 'utf8'), 'SIGKILL') } catch {}
if (process.env.CHECK && (!own || others.length)) { fs.appendFileSync('/ledger/refused', 'x'); console.error('refusing to run commands: this container does not belong to the service alone'); process.exit(78) }
const db = new pg.Client({connectionString: process.env.DB, options: `-c search_path=${SCHEMA}`}); await db.connect()
const q = (s, p) => db.query(s, p)
await q(`create schema if not exists ${SCHEMA}`)
await q(`create table if not exists occ(sched text, due bigint, state text not null default 'pending', primary key(sched, due))`)
await q(`create table if not exists att(id serial primary key, sched text, due bigint, exit int, outcome text)`)
fs.writeFileSync('/ledger/pid', String(process.pid))
const crashOnce = () => { if (CRASH_AT && !fs.existsSync('/ledger/crashed')) { fs.writeFileSync('/ledger/crashed', ''); process.exit(137) } }

// Recovery: every attempt without a saved exit was cut off.
const cut = (state, outcome) => q(`update occ set state=$1 where state='running'`, [state])
  .then(() => q(`update att set outcome=$1 where outcome is null`, [outcome]))
if (DEFECT === 'fake-success') await cut('done', 'success')
else if (DEFECT === 'mislabel' || DEFECT === 'swap') await cut('pending', 'success')
else if (DEFECT === 'silent-rerun') { await q(`delete from att where outcome is null`); await cut('pending', 'interrupted') }
else if (DEFECT !== 'stuck') await cut(MODE === 'alo' ? 'pending' : 'interrupted', 'interrupted')
if (DEFECT === 'replay-done') await q(`update occ set state='pending' where state='done'`)

http.createServer(async (_, res) => res.end(JSON.stringify(
  (await q(`select sched, due::float8 as due, coalesce(outcome,'running') as outcome from att order by id`)).rows))).listen(8080)

const loop = sched => { let busy = false; setInterval(async () => {
  if (busy) return; busy = true
  try {
    for (let d = +ANCHOR; d <= Date.now(); d += +INTERVAL) await q(`insert into occ values($1,$2) on conflict do nothing`, [sched, d])
    if ((await q(`select 1 from occ where sched=$1 and state='running'`, [sched])).rowCount) return
    const r = await q(`select due from occ where sched=$1 and state='pending' order by due limit 1`, [sched]); if (!r.rowCount) return
    const due = r.rows[0].due
    await q(`update occ set state='running' where sched=$1 and due=$2`, [sched, due])
    const id = (await q(`insert into att(sched, due) values($1,$2) returning id`, [sched, due])).rows[0].id
    crashOnce()
    const iso = new Date(+due).toISOString()
    const key = DEFECT === 'key-per-attempt' ? `${sched}/${iso}/${id}` : DEFECT === 'key-due-only' ? iso : `${sched}/${iso}`
    const go = () => spawn('/bin/sh', ['/app/probe.sh', sched], {stdio: 'ignore', env: {...process.env, SCHEDULER_IDEMPOTENCY_KEY: key}})
    if (DEFECT === 'double-next' && due !== ANCHOR) go()
    const child = go()
    let code = await new Promise(ok => { child.on('exit', ok); if (DEFECT === 'truncate-next' && due !== ANCHOR) setTimeout(() => child.kill('SIGKILL'), 500) })
    if (DEFECT === 'truncate-next') code = 0
    const outcome = DEFECT === 'swap' && due === ANCHOR ? 'interrupted' : code === 0 ? 'success' : 'failure'
    // one statement: a kill cannot separate the saved result from the closed due time
    await q(`with a as (update att set exit=$1, outcome=$2 where id=$3) update occ set state=$4 where sched=$5 and due=$6`,
      [code, outcome, id, outcome === 'failure' && RETRY ? 'pending' : 'done', sched, due])
  } finally { busy = false }
}, 100) }
SCHEDS.split(',').forEach(loop)
