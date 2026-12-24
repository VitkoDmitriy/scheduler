// Throwaway prototype for Q05: pause, resume and delete next to running, interrupted, planned and due work. One schedule per service, due every PERIOD ms, one retry.
// RULE 'hold' is the proposal. 'cancel', 'drain' and 'catch-up' are alternatives, 'x-...' is broken on purpose.
import http from 'node:http'; import {spawn} from 'node:child_process'; import pg from 'pg'
const {SCHEMA, RULE, CMDS, DIE} = process.env, N = k => +(process.env[k] ?? 0), ANCHOR = N('ANCHOR'), PERIOD = N('PERIOD'), WAIT = 2000, x = n => RULE === 'x-' + n, sleep = ms => new Promise(r => setTimeout(r, ms))
const opt = {connectionString: process.env.DB, options: `-c search_path=${SCHEMA} -c transaction_timeout=6000`}, die = () => process.kill(process.pid, 'SIGKILL')
if (N('KILL') && Date.now() < ANCHOR + N('KILL')) setTimeout(die, ANCHOR + N('KILL') - Date.now())
const db = new pg.Pool({...opt, max: 3}); db.on('error', () => {}); const read = async (s, p) => (await db.query(s, p)).rows
if (!(await read('select 1 from pg_namespace where nspname=$1', [SCHEMA.toLowerCase()])).length) {
  await read(`create schema ${SCHEMA}`)
  await read(`create table sched(id int primary key, state text default 'active', since bigint, cursor bigint, anchor bigint)`)      // cursor: the last due time that is accounted for
  await read(`insert into sched values(1, 'active', $1, $2, $3)`, [Date.now(), ANCHOR - PERIOD, ANCHOR])
  await read(`create table occ(due bigint primary key, state text default 'open')`)
  await read(`create table attempt(n serial primary key, id text, due bigint, cause text, state text default 'running', ended bigint)`)
  await read(`create table skip(first bigint, last bigint, n int, why text)`)
  await read(`create sequence once`); await read(`create sequence died`)
  await read(`create function slow() returns trigger language plpgsql as $$ begin if new.state='failure' and ${N('HANG')}>0 then if nextval('once')=1 then perform pg_sleep(${N('HANG') / 1000}); end if; end if; return null; end $$`)
  await read(`create trigger slow after update on attempt for each row execute function slow()`)      // stretches the transaction that saves the first failure
  await read(`create function late() returns trigger language plpgsql as $$ begin if new.state='${process.env.HANGTO ?? ''}' and old.state<>new.state then if nextval('once')=1 then perform pg_sleep(2.5); end if; end if; return null; end $$`)
  await read(`create constraint trigger late after update on sched deferrable initially deferred for each row execute function late()`)      // stretches the COMMIT of the first pause or resume
}
async function tx(work, lose) {                                                                          // lock first (ADR 0004)
  const c = new pg.Client(opt); c.on('error', () => {}); let timer; const run = (t, p) => c.query(t, p).then(r => r.rows)
  const job = (async () => { await c.connect(); await run('begin'); await run(`set local lock_timeout='500ms'`); const [s] = await run('select * from sched for update'); s.now = Date.now(); const r = await work(run, s)      // one point in time for the whole decision, taken after the lock
    if (lose?.(r)) c.connection.stream.pause(); await run('commit'); return r })()
  job.catch(() => {})
  try { return await Promise.race([job, new Promise((_, no) => { timer = setTimeout(() => no(new Error('no answer in time')), 1500) })]) } finally { clearTimeout(timer); c.connection.stream.destroy() }
}
// One thing at a time per schedule: a decision ends when its command is launched, so a pause that waits its turn is confirmed after the launch, never between the saved start and the launch.
let chain = Promise.resolve(); const turn = f => { const p = chain.then(f); chain = p.catch(() => {}); return p }
const boot = `${process.pid}-${Date.now()}`; let live = null, saved = null, count = 0, memory = 'active'
const lastDue = s => +s.anchor + Math.floor((s.now - s.anchor) / PERIOD) * PERIOD
let lost = !N('LOSE'); const loseOnce = go => { if (lost || !go) return false; return lost = true }      // the reply to the first saved start never arrives
// The occurrence can get no further attempt. How it ends follows from what is known (Q02-R2).
const close = async (run, due) => { const all = await run('select state from attempt where due=$1', [due]), has = t => all.some(a => a.state === t); await run('update occ set state=$2 where due=$1', [due, has('failure') ? 'failed' : has('interrupted') && !x('label') ? 'unknown' : 'not-started']) }
async function pass(run, s, upTo, why) {                                                            // accounts for due times that were not accepted
  const first = Math.max(+s.cursor + PERIOD, +s.anchor); if (upTo < first) return
  if (!x('no-record')) await run('insert into skip values($1,$2,$3,$4)', [first, upTo, (upTo - first) / PERIOD + 1, why]); await run('update sched set cursor=$1', [upTo])
}
const decide = () => tx(async (run, s) => {
  if (x('memory')) s.state = memory
  const [o] = await run(`select due from occ where state='open'`), start = async (due, cause) => { saved = `${boot}-${++count}`; await run('insert into attempt(id, due, cause) values($1,$2,$3)', [saved, due, cause]); return {id: saved, due} }
  const deleted = s.state === 'deleted', held = s.state === 'paused' && RULE !== 'drain' && !x('recover')
  if (!o) {
    if (s.state !== 'active') return null
    const due = lastDue(s); if (due <= +s.cursor || due < +s.anchor) return null
    await pass(run, s, due - PERIOD, 'newer'); await run('update sched set cursor=$1', [due]); await run('insert into occ values($1)', [due]); return start(due, 'first')
  }
  const due = +o.due, all = await run('select * from attempt where due=$1 order by n', [due]), l = all.at(-1), fails = all.filter(a => a.state === 'failure').length
  if (l.state === 'running' && l.id === saved && (!deleted || x('launch-anyway'))) return held && !x('launch-anyway') ? null : {id: l.id, due}      // saved by this process and never launched: held during a pause
  if (l.state === 'running') { await run(`update attempt set state='interrupted', ended=$2 where n=$1`, [l.n, Date.now()]); l.state = 'interrupted' }
  if (l.state === 'waiting') {                                                                      // could not be launched for lack of resources: the same attempt again, if the schedule is active
    if (!x('wait-ignores') && deleted) { await run(`update attempt set state='not-started' where n=$1`, [l.n]); return void await close(run, due) }
    if (!x('wait-ignores') && held) return null
    await run(`update attempt set state='running' where n=$1`, [l.n]); saved = l.id; return {id: l.id, due}
  }
  if (deleted && !(x('delete-recovers') && l.state === 'interrupted') && !(x('delete-retries') && l.state === 'failure')) return void await close(run, due)
  if (l.state === 'interrupted') return held ? null : start(due, 'recovery')
  if (RULE === 'cancel' && s.state === 'paused') return void await run(`update occ set state='failed' where due=$1`, [due])
  return !held && Date.now() >= (x('timer') ? Math.max(+l.ended, +s.since) : +l.ended) + WAIT ? start(due, 'retry') : null
}, loseOnce)
const launch = go => new Promise(settled => {
  live = go.id; saved = null
  const child = spawn('sh', ['-c', `echo "$0 $(date +%s%3N)" >> /ledger/log; n=$(grep -c . /ledger/log); set -- ${CMDS}; [ $n -le $# ] && shift $((n - 1)) && c=$1 || c=0:0.3
    case $c in hang) sleep 60;; crash) sleep 1; kill -9 $PPID;; *) sleep \${c#*:}; exit \${c%:*};; esac`, String(go.due)], {stdio: 'ignore', detached: true})
  child.on('spawn', settled).on('error', async e => {
    const wait = e.code === 'EAGAIN'; await tx(async run => { await run('update attempt set state=$2 where id=$1', [go.id, wait ? 'waiting' : 'not-started']); if (!wait) await close(run, go.due) }).catch(() => { saved = go.id }); live = null; settled()
  }).on('exit', async code => {
    const ended = Date.now(), ok = code === 0
    for (;;) try {
      await tx(async (run, s) => {
        const [{n}] = await run(`select count(*)::int n from attempt where due=$1 and state='failure'`, [go.due])
        if ((await run(`update attempt set state=$2, ended=$3 where id=$1 and state='running' returning n`, [go.id, ok ? 'success' : 'failure', ended])).length && (ok || n >= 1 || s.state === 'deleted')) await run('update occ set state=$2 where due=$1', [go.due, ok ? 'success' : 'failed'])
      }); break
    } catch { await sleep(100) }
    live = null
  })
})
let queued = false
setInterval(() => {
  if (queued || live) return; queued = true
  turn(async () => { if (live) return; const go = await decide(); if (!go) return; const l = (x('last-check') ? read('select state from sched').then(([s]) => s.state === 'active' || Promise.reject()) : Promise.resolve()).then(() => sleep(N('GAP'))).then(() => launch(go)); if (!x('late-launch') && !x('last-check')) await l; else live = go.id }).catch(() => {}).finally(() => { queued = false })
}, 50)
const change = async (to, old) => { if (x('read-first')) { [old] = await read('select state, cursor from sched'); await sleep(100) } return tx(async (run, s) => {      // broken: decides on what it read before it had the lock
  if (old) Object.assign(s, old); if (N('SNAP') && to === 'active') s.now = lastDue(s)                  // the test moves the resume to exactly a due time
  if (s.state === 'deleted' && to !== 'deleted') return 409
  if (s.state === to && !x('no-noop')) { if (x('since')) await run('update sched set since=$1', [Date.now()]); return 200 }      // repeated: nothing changes, not even the time
  const [o] = await run(`select due from occ where state='open'`)
  if (RULE !== 'catch-up') await pass(run, s, x('boundary') && lastDue(s) === s.now ? s.now - PERIOD : lastDue(s), s.state === 'paused' ? 'paused' : (o ? 'busy, ' : '') + to)      // each request accounts for what was due until then
  if (to === 'deleted' && o && !live && !x('wait-ignores')) {                                                             // nothing is running, so the occurrence ends now
    await run(`update attempt set state=case when id=$2 or state='waiting' then 'not-started' else 'interrupted' end where due=$1 and state in ('running', 'waiting') and not ${x('launch-anyway')}`, [o.due, saved]); if (!x('launch-anyway') && !x('delete-retries')) await close(run, o.due)
  }
  if (to === 'active' && x('rhythm')) await run('update sched set anchor=$1::bigint, cursor=$1::bigint - $2::bigint', [s.now + PERIOD, PERIOD])
  await run('update sched set state=$1, since=$2', [x('memory') ? 'active' : to, s.now]); memory = to; return 200
}) }
http.createServer(async (req, res) => {
  const to = {pause: 'paused', resume: 'active', delete: 'deleted'}[req.url.slice(1)]
  if (!to) return res.end(JSON.stringify({sched: (await read('select state, since::float8 from sched'))[0], occ: await read('select due::float8, state from occ order by due'), attempts: await read('select due::float8, cause, state from attempt order by n'), skip: await read('select first::float8, last::float8, n, why from skip order by first')}))
  let code; try { code = await (x('late-launch') || x('last-check') || x('read-first') ? change(to) : turn(() => change(to))); if (DIE && to === 'paused' && +(await read(`select nextval('died') v`))[0].v === 1) return die() } catch { code = x('early-ok') ? 200 : 503 }      // 503: not confirmed
  res.writeHead(code); res.end()
}).listen(3000)
