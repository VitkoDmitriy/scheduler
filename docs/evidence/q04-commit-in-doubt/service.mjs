// Throwaway prototype for Q04: the service dies, or loses its connection, while the database works on its last transaction.
// Schedule a: its command fails after 1.5 s, one retry 3 s later. Schedule b: healthy, due every second. RULE 'lock first' is the proposal, 'x-...' is broken on purpose.
import http from 'node:http'; import {spawn} from 'node:child_process'; import pg from 'pg'
const {SCHEMA, RULE, DIE, GEN, FREEZE, LOSE, SLOW} = process.env, ANCHOR = +process.env.ANCHOR, HANG = +process.env.HANG, WAIT = 3000, x = n => RULE === 'x-' + n, sleep = ms => new Promise(r => setTimeout(r, ms))
const opt = {connectionString: process.env.DB, options: `-c search_path=${SCHEMA} -c transaction_timeout=${x('no-limit') ? 0 : 5000}`}      // the database server itself ends a transaction after 5 s
const die = () => process.kill(process.pid, 'SIGKILL'); if (process.env.KILL) setTimeout(die, ANCHOR + 1000 * process.env.KILL - Date.now())
const db = new pg.Pool({...opt, max: 4}); db.on('error', () => {}); const read = async (s, p) => (await db.query(s, p)).rows      // only for the setup and for the test's view over HTTP
if (GEN === '1') {
  await read(`create schema ${SCHEMA}`)
  await read(`create table sched(name text primary key)`); await read(`insert into sched values('a'),('b')`)
  await read(`create table occ(sched text, due bigint, state text not null default 'open', primary key(sched, due))`)
  await read(`create table attempt(id text primary key, n serial, sched text, due bigint, cause text, state text default 'running', ended bigint)`)
  await read(`create sequence once`)
  await read(`create function slow() returns trigger language plpgsql as $$ begin if new.sched='a' and new.state='failure' and ${HANG}>0 then if nextval('once')=1 then perform pg_sleep(${HANG}); end if; end if; return null; end $$`)
  await read(`create constraint trigger slow after update on attempt deferrable initially deferred for each row execute function slow()`)      // stretches the first COMMIT of a failure
}
let held = null; if (FREEZE && GEN === '1') { held = new pg.Client({...opt, application_name: 'held-' + SCHEMA}); held.on('error', () => {}); await held.connect() }      // the test stops this session on the server
const once = n => { if (LOSE !== n || lost) return false; lost = true; return true }; let lost = false, slowed = false
// Every decision and every result goes through here, with everything it reads. The lock on the schedule is confirmed first, so a request that arrives late can lock but never write.
async function tx(s, work, {lose, lock = true, use, slow} = {}) {
  const c = use ?? new pg.Client(opt); c.on('error', () => {}); let timer
  const run = (t, p) => c.query(t, p).then(r => r.rows), deaf = () => c.connection.stream.pause()      // from here on no reply is read
  const job = (async () => {
    if (!use) await c.connect()
    if (lock === 'none') return work(run)                                                         // broken: one message, without a transaction and a confirmed lock
    if (slow) await sleep(slow)
    await run('begin'); await run(`set local lock_timeout='500ms'`); if (lock) await run(`select 1 from sched where name=$1 for update`, [s])
    if (lose === 'read') deaf()
    const r = await work(run); if (lose === 'commit') deaf()
    await run('commit'); return r
  })()
  job.catch(() => {})
  try { return await (x('no-bound') ? job : Promise.race([job, new Promise((_, no) => { timer = setTimeout(() => no(new Error('no answer in time')), 1500) })])) }      // bounds connecting, waiting, reading and the last reply together
  finally { clearTimeout(timer); c.connection.stream.destroy() }                                   // this connection is never used again
}
const doubt = {}, live = new Set(), settled = new Set(), saved = {}; let count = 0      // saved: the attempt this process asked for and has not launched yet
const latest = s => { const now = Date.now(); return s === 'a' ? Math.max(...process.env.DUES.split(',').map(d => ANCHOR + +d).filter(d => d <= now), 0) : ANCHOR + Math.floor((now - ANCHOR) / 1000) * 1000 }
async function decide(s, unsafe = x('read')) {
  const id = `${GEN}-${++count}`, early = latest(s), before = saved[s], add = (run, due, cause) => run(`insert into attempt(id, sched, due, cause) values($1,$2,$3,$4)`, [id, s, due, cause]).then(() => ({id, due, cause}))
  const accept = (run, due) => run(`with o as (insert into occ(sched, due) values($2,$3)) insert into attempt(id, sched, due, cause) values($1,$2,$3,'first')`, [id, s, due]).then(() => ({id, due, cause: 'first'}))
  const use = FREEZE === 'accept' && s === 'a' ? held : null, slow = SLOW && s === 'a' && !slowed ? +SLOW : 0; if (slow) slowed = true
  try {
    const go = await tx(s, async run => {
      if (use && x('no-fence')) return accept(run, early)
      const [o] = await run(`select due from occ where sched=$1 and state='open' order by due limit 1`, [s])
      if (!o) { const [{m}] = await run(`select max(due)::float8 m from occ where sched=$1`, [s]), due = x('early-choice') ? early : latest(s); saved[s] = id; return due > (m ?? 0) ? accept(run, due) : null }
      const l = (await run(`select id, state, cause, ended from attempt where sched=$1 and due=$2 order by n desc limit 1`, [s, o.due]))[0], due = +o.due
      if (l.state === 'running' && l.id === before && !x('forget')) return {id: l.id, due, cause: l.cause}      // saved by this process, but it never learned of it and launched nothing
      if (l.state === 'running' || x('assume-rollback') && l.id.startsWith('1-') && GEN === '2') {              // its process is gone
        saved[s] = id; if (!unsafe) await run(`update attempt set state='interrupted', ended=$2 where id=$1`, [l.id, Date.now()]); return add(run, due, 'recovery')
      }
      if (Date.now() >= +l.ended + WAIT) { saved[s] = id; return add(run, due, 'retry') }
      return null
    }, {lock: use && x('no-fence') ? 'none' : !unsafe, use, slow, lose: s === 'a' && GEN === '2' && once('decision') ? 'commit' : ''})
    delete doubt[s]; settled.add(s); if (go) launch(s, go)                                          // nothing starts before its own transaction is confirmed
  } catch { doubt[s] ??= Date.now(); if (x('timeout-go') && !unsafe) return decide(s, true) }
}
async function launch(s, {id, due, cause}) {
  live.add(s); delete saved[s]
  if (x('hold') && s === 'a') { const h = new pg.Client(opt); h.on('error', () => {}); await h.connect(); await h.query('begin'); await h.query(`select 1 from sched where name=$1 for update`, [s]) }      // broken: a transaction stays open while the command runs
  spawn('sh', ['-c', `echo "$0 $1 $(date +%s%3N)" >> /ledger/log; sleep $2; exit $3`, s, String(due), s === 'a' ? (cause === 'first' ? process.env.LONG : '1.5') : '0.1', s === 'a' ? '1' : '0'], {stdio: 'ignore', detached: true})
    .on('exit', async code => { await save(s, due, id, s === 'a' && cause === 'first', code); live.delete(s) })
}
async function save(s, due, id, first, code) {
  const args = [id, code ? 'failure' : 'success', Date.now()], when = first && GEN === '1' ? DIE : ''
  if (when === 'after commit') setTimeout(die, 500)
  for (let use = FREEZE === 'save' && s === 'a' ? held : null; ; use = null) {                         // the same result again until its outcome is certain: it is written only if the attempt has none yet
    try {
      await tx(s, async run => {
        if (x('overwrite')) return run(`with a as (update attempt set state=$2, ended=$3 where id=$1) update occ set state=case when $2='success' then 'success' when exists(select 1 from attempt where sched=$4 and due=$5 and state='failure') then 'failed' else 'open' end where sched=$4 and due=$5`, [...args, s, due])
        const [{n}] = await run(`select count(*)::int n from attempt where sched=$1 and due=$2 and state='failure'`, [s, due])
        if ((await run(`update attempt set state=$2, ended=$3 where id=$1 and (state='running' or ${x('save-again')}) returning id`, x('save-again') ? [...args.slice(0, 2), Date.now()] : args)).length) await run(`update occ set state=$1 where sched=$2 and due=$3`, [code ? (n >= 1 ? 'failed' : 'open') : 'success', s, due])
        if (when === 'before commit') die()
      }, {lose: when === 'after commit' ? 'commit' : first && once('save') ? 'read' : '', lock: x('overwrite') ? 'none' : !x('read') && !x('timeout-go'), use})
      delete doubt[s]; return
    } catch { doubt[s] ??= Date.now(); if (x('rerun')) return; await sleep(200) }
  }
}
const busy = new Set()
setInterval(() => ['a', 'b'].forEach(async s => {                                                  // schedules do not wait for each other
  if (busy.has(s) || live.has(s) || Date.now() < ANCHOR || x('block-all') && s === 'b' && !settled.has('a')) return
  busy.add(s); try { await decide(s) } finally { busy.delete(s) }
}), 50)
http.createServer(async (_, res) => res.end(JSON.stringify({attempts: await read(`select cause, state from attempt where sched='a' order by n`), states: (await read(`select state from occ where sched='a' order by due`)).map(r => r.state), doubt}))).listen(3000)
