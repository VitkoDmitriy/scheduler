// Throwaway prototype for Q03, based on q02-recovery-limits: a schedule runs one occurrence at a time while another command keeps crashing the service.
// NEXT says what it runs when it is free: 'latest' due time (older ones are skipped) or 'all' in order. Empty: due times of one schedule may overlap, as in Q02.
import pg from 'pg'; import {spawn} from 'node:child_process'; import fs from 'node:fs'
const {SCHEMA, ANCHOR, PLAN, STRATEGY, NEXT = '', SPARSE = '', PRESTART = '0'} = process.env, plan = JSON.parse(PLAN)
const BASE = 1000, CAP = 4000            // scaled down: the proposal uses 30 s and 15 min
const db = new pg.Client({connectionString: process.env.DB, options: `-c search_path=${SCHEMA}`}); await db.connect()
const q = (s, p) => db.query(s, p)
await q(`create schema if not exists ${SCHEMA}`)
await q(`create table if not exists occ(sched text, due bigint, state text not null default 'pending', cuts int not null default 0, last_cut bigint, alone boolean not null default false, ended bigint, exit int, reason text, primary key(sched, due))`)
let found = []
if (STRATEGY.startsWith('isolate')) found = (await q(`update occ set state='suspended', cuts=cuts+1, reason='crashed the service while running alone' where state='running' and alone returning sched`)).rows
await q(`update occ set state='pending', cuts=cuts+1, last_cut=$1 where state='running'`, [Date.now()])
if (STRATEGY === 'limit3') await q(`update occ set state='gave-up', reason='interrupted three times' where state='pending' and cuts>=3`)
if (STRATEGY === 'isolate+' && found.length) await q(`update occ set cuts=1 where state='pending' and cuts>=2`)      // a culprit was found: the others stop waiting for their turn alone
process.on('SIGUSR2', () => process.exit(137))      // stands for any fault that lets a command take the service down
const prestart = () => { const n = fs.existsSync('/l/pre') ? +fs.readFileSync('/l/pre') : 0; if (n < +PRESTART) { fs.writeFileSync('/l/pre', String(n + 1)); process.exit(137) } }
const run = async (o, alone = false) => {
  o.state = 'running'; o.alone = alone; await q(`update occ set state='running', alone=$3 where sched=$1 and due=$2`, [o.sched, o.due, alone]); prestart()
  const p = plan[o.sched]
  spawn('sh', ['-c', `echo "start ${o.sched} ${o.due} $(date +%s%3N)" >> /l/ledger; sleep ${p.secs}; ${p.crash ? 'kill -USR2 1; sleep 9' : `echo "done ${o.sched} ${o.due} $(date +%s%3N)" >> /l/ledger`}`], {stdio: 'ignore'})
    .on('exit', code => q(`update occ set state='done', exit=$3, ended=extract(epoch from clock_timestamp()) * 1000 where sched=$1 and due=$2`, [o.sched, o.due, code]))
}
let busy = false
setInterval(async () => {
  if (busy) return; busy = true
  try {
    const now = Date.now()
    for (const [s, p] of Object.entries(plan)) for (let d = +ANCHOR, k = 0; d <= now && (p.every || !k); d += p.every, k++) await q(`insert into occ(sched, due) values($1,$2) on conflict do nothing`, [s, d])
    const open = (await q(`select * from occ where state in ('pending','running','suspended') order by due, sched`)).rows
    const wait = o => ['backoff', 'queue'].includes(STRATEGY) && o.cuts >= 2 ? Math.min(BASE * 2 ** (o.cuts - 2), CAP) : 0
    const since = o => +(o.last_cut ?? 0) + wait(o), oldest = (a, b) => since(a) - since(b) || a.due - b.due || (a.sched < b.sched ? -1 : 1)
    const running = open.filter(o => o.state === 'running')
    let ready = open.filter(o => o.state === 'pending' && now >= since(o))
    if (NEXT) {
      const owed = new Set(open.filter(o => o.state !== 'pending' || o.cuts).map(o => o.sched)), pick = {}      // these schedules are not free
      const last = Object.fromEntries((await q(`select sched, max(ended) e from occ where state='done' group by 1`)).rows.map(r => [r.sched, +r.e])), some = NEXT !== 'all'
      for (const o of open) {
        if (owed.has(o.sched) || +SPARSE && last[o.sched] > now - (SPARSE - 1) * plan[o.sched].every) continue      // a bad idea that must not pass: after each result, wait n - 1 periods and then take the latest due time
        if (some && pick[o.sched]) await q(`update occ set state='skipped', reason=$3 where sched=$1 and due=$2`, [o.sched, pick[o.sched].due, last[o.sched] > pick[o.sched].due ? 'earlier occurrence unfinished' : 'not reached in time'])
        if (some || !pick[o.sched]) pick[o.sched] = o
      }
      ready = ready.filter(o => o.cuts || pick[o.sched] === o)
    }
    const again = ready.filter(o => o.cuts >= 2).sort(oldest)
    if (STRATEGY === 'queue') {                      // repeated recoveries run one at a time, beside normal runs
      ready = ready.filter(o => o.cuts < 2)
      if (again.length && !running.some(o => o.cuts >= 2)) ready.push(again[0])
    }
    if (STRATEGY.startsWith('isolate')) {                    // repeated recoveries run alone; a crash then suspends
      if (running.some(o => o.alone)) ready = []
      else if (again.length) { ready = []; if (!running.length) await run(again[0], true) }
    }
    for (const o of ready) await run(o)
  } finally { busy = false }
}, 100)
