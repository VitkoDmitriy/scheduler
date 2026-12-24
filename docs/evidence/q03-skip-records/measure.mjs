// Q03 evidence: one history entry per skipped due time, or one entry per gap? A 1 s interval after 7 days of downtime, and the cost of counting cron due times.
import pg from 'pg'; import {CronExpressionParser} from 'cron-parser'; import {Cron} from 'croner'
const db = new pg.Client({connectionString: process.env.DB}); await db.connect(); const q = async (s, p) => (await db.query(s, p)).rows
const DAY = 86400e3, ms = async f => { const a = performance.now(); const r = await f(); return [performance.now() - a, r] }, f1 = x => x < 100 ? x.toFixed(1) : String(Math.round(x))
await q(`create table run(sched int, due timestamptz, started timestamptz, exit int, primary key(sched, due))`)
await q(`insert into run select 1, d, d, 0 from generate_series(timestamptz '2027-01-01', timestamptz '2027-01-01' + interval '999 s', '1 s') d`)
const last = Date.parse('2027-01-01T00:16:39Z'), now = last + 7 * DAY, N = 7 * 86400 - 1, SIZE = 50
console.log(`\n1 s interval, 7 days down: ${N} skipped due times, then one run\n`)
for (const kind of ['one entry per due time, list sent by the service', 'one entry per due time, generated in the database', 'one entry per gap']) {
  await q(`drop table if exists skip`); await q(`delete from run where due=$1`, [new Date(now)]); const gap = kind.endsWith('gap')
  await q(gap ? `create table skip(sched int, first timestamptz, last timestamptz, n int, reason text, primary key(sched, last))` : `create table skip(sched int, due timestamptz, reason text, primary key(sched, due))`)
  await q('checkpoint'); const [{w: w0}] = await q(`select pg_current_wal_lsn() w`)
  const [saved] = await ms(async () => {                                      // the choice and its skips are saved in one transaction, before the command may start
    await q('begin')
    if (gap) await q(`insert into skip values(1,$1,$2,$3,'not reached in time')`, [new Date(last + 1000), new Date(now - 1000), N])
    else if (kind.includes('generated')) await q(`insert into skip select 1, d, 'not reached in time' from generate_series($1::timestamptz, $2::timestamptz, '1 s') d`, [new Date(last + 1000), new Date(now - 1000)])
    else for (let i = 0; i < N; i += 5000) await q(`insert into skip select 1, unnest($1::timestamptz[]), 'not reached in time'`, [Array.from({length: Math.min(5000, N - i)}, (_, k) => new Date(last + (i + k + 1) * 1000))])
    await q(`insert into run values(1,$1,now(),0)`, [new Date(now)]); await q('commit')
  })
  const [{wal}] = await q(`select pg_wal_lsn_diff(pg_current_wal_lsn(), $1)::float8 wal`, [w0]); const [{size}] = await q(`select pg_total_relation_size('skip')::float8 size`)
  await q('analyze skip'); let before = new Date(now + 1), pages = 0, runs = 0; const at = gap ? 'last' : 'due'
  const [read] = await ms(async () => { while (runs < 2) { pages++; const r = await q(`select * from ((select due at, 'run' kind from run where sched=1 and due < $1 order by due desc limit ${SIZE}) union all (select ${at}, 'skip' from skip where sched=1 and ${at} < $1 order by ${at} desc limit ${SIZE})) x order by at desc limit ${SIZE}`, [before]); runs += r.filter(x => x.kind === 'run').length; before = r.at(-1).at } })
  console.log(`${kind.padEnd(52)} saved in ${f1(saved).padStart(6)} ms | table and index ${(size / 1024 / 1024).toFixed(2).padStart(6)} MB | write-ahead log ${(wal / 1024 / 1024).toFixed(2).padStart(6)} MB | pages of ${SIZE} from the new run back to the last one: ${String(pages).padStart(5)} (${f1(read)} ms)`)
}
await db.end()
console.log('\nCounting cron due times one by one, Europe/Berlin\n')
const TZ = 'Europe/Berlin', cases = [['* * * * * *', '2027-01-01T00:00:00Z', 7], ['* * * * *', '2027-01-01T00:00:00Z', 7], ['* * * * *', '2027-01-01T00:00:00Z', 365], ['*/5 * * * *', '2027-01-01T00:00:00Z', 7], ['0 * * * *', '2027-03-25T00:00:00Z', 7], ['0 * * * *', '2026-10-22T00:00:00Z', 7], ['30 2 * * *', '2027-03-25T00:00:00Z', 7], ['30 2 * * *', '2026-10-22T00:00:00Z', 7]]
for (const [expr, from, days] of cases) {
  const a = new Date(from), b = new Date(+a + days * DAY), out = []
  const [t1, n1] = await ms(() => { const it = CronExpressionParser.parse(expr, {currentDate: a, tz: TZ}); let n = 0; while (+it.next().toDate() < +b) n++; return n })
  const [t2, n2] = n1 > 20000 ? [NaN, 'not run'] : await ms(() => {             // about a minute each, see README
    const c = new Cron(expr, {timezone: TZ}); let n = 0, d = a; while ((d = c.nextRun(d)) && d < b) n++; return n })
  const [t3, l] = await ms(() => CronExpressionParser.parse(expr, {currentDate: b, tz: TZ}).prev().toDate().toISOString())
  console.log(`${expr.padEnd(12)} ${String(days).padStart(3)} days from ${from.slice(0, 10)} | cron-parser ${String(n1).padStart(6)} in ${f1(t1).padStart(6)} ms | croner ${String(n2).padStart(7)} in ${(n1 > 20000 ? '-' : f1(t2)).padStart(6)} ms | only the latest one: ${l} in ${f1(t3)} ms`)
}
{ // the same year again, in slices of 50 due times, so that other work can run in between
  const a = new Date('2027-01-01T00:00:00Z'), b = +a + 365 * DAY, it = CronExpressionParser.parse('* * * * *', {currentDate: a, tz: TZ}); let n = 0, open = true, worst = 0, prev = performance.now()
  const [took] = await ms(async () => { while (open) { for (let i = 0; i < 50 && open; i++) if (+it.next().toDate() < b) n++; else open = false; await new Promise(r => setImmediate(r)); const t = performance.now(); worst = Math.max(worst, t - prev); prev = t } })
  console.log(`\nThe year counted in slices of 50: ${n} in ${f1(took)} ms, longest time between two pauses, including the wait to be scheduled again ${f1(worst)} ms`)
}
