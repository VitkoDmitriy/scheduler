// Can a reading 20 times a second prove that a visible result is also on disk? Times in ms from the recorded commit time.
import pg from 'pg'
const DB = process.env.DB, sleep = ms => new Promise(r => setTimeout(r, ms))
const open = async () => { const c = new pg.Client(DB); c.on('error', () => {}); await c.connect(); return c }
const main = await open(), q = async (t, v) => (await main.query(t, v)).rows, out = v => console.log(JSON.stringify(v))
if (process.argv[2] === 'after') { out({after_the_kill: (await q('select id, note from item where id >= 900000 order by id'))}); process.exit() }
await q('create table item(id int primary key, note text, tx xid8 default pg_current_xact_id())')
// The reading: which transactions are visible, then how far the log is written, how far it is on disk, and the time after both.
const READ = `select pg_current_snapshot()::text snap, pg_current_wal_insert_lsn()::text written, pg_current_wal_flush_lsn()::text disk, extract(epoch from clock_timestamp())::float8*1000 as at`
const lsn = s => { const [a, b] = s.split('/'); return (BigInt('0x' + a) << 32n) + BigInt('0x' + b) }
const sees = (snap, tx) => { const [min, max, list] = snap.split(':'); return BigInt(tx) < BigInt(max) && !list.split(',').includes(tx) }
const reads = [], watch = await open(); let on = true
const watching = (async () => { while (on) { reads.push((await watch.query(READ)).rows[0]); await sleep(50) } })()
const proof = tx => { const i = reads.findIndex(r => sees(r.snap, tx)); if (i < 0) return {}; const j = reads.findIndex((r, k) => k >= i && lsn(r.disk) >= lsn(reads[i].written)); return {seen: reads[i].at, disk: reads[j]?.at} }
const stats = a => { a = a.filter(x => x !== undefined && !Number.isNaN(x)).sort((x, y) => x - y); const p = f => a.length ? +a[Math.min(a.length - 1, Math.floor(f * a.length))].toFixed(1) : null; return {n: a.length, p50: p(.5), p95: p(.95), max: p(1)} }
let id = 1; const w = await open()
const many = async (name, n, pause, before, after) => { const from = id
  for (let i = 0; i < n; i++) { await w.query('begin'); if (before) await w.query(before); await w.query('insert into item(id) values($1)', [id++]); if (after) await w.query(after); await w.query('commit'); await sleep(pause + 7 * (i % 11)) }
  await sleep(1500); const rows = await q('select tx::text tx, extract(epoch from pg_xact_commit_timestamp(tx::xid))::float8*1000 stamp from item where id >= $1 and id < $2', [from, id])
  const p = rows.map(r => ({...proof(r.tx), stamp: r.stamp}))
  out({case: name, first_reading_that_sees_it: stats(p.map(x => x.seen - x.stamp)), proved_on_disk: stats(p.map(x => x.disk - x.stamp)), never_proved: p.filter(x => !x.disk).length, later_than_seen: p.filter(x => x.disk > x.seen).length}) }
await many('normal commits', 200, 20)
await many('synchronous_commit switched off after the last change', 60, 20, null, 'set local synchronous_commit = off')
{ const o = await open(); await o.query('begin'); await o.query(`insert into item(id, note) select 500000 + g, repeat('x', 500) from generate_series(1, 50) g`); await many('normal commits while another transaction stays open', 60, 20); await o.query('rollback') }
{ const o = await open(); let go = true; const noise = (async () => { while (go) { await o.query('begin'); await o.query(`insert into item(id, note) select 600000 + g, repeat('x', 200) from generate_series(1, 20) g`); await o.query('rollback'); await sleep(5) } })(); await many('normal commits, another session rolls back all the time', 60, 20); go = false; await noise }
// Real loss: the background writer of the log sleeps 10 s, then the database is killed.
await q(`alter system set wal_writer_delay = '10s'`); await q('select pg_reload_conf()'); await sleep(1500)
await w.query(`insert into item(id, note) values(900001, 'normal')`); await sleep(400)
await w.query('begin'); await w.query(`insert into item(id, note) values(900002, 'switched off')`); await w.query('set local synchronous_commit = off'); await w.query('commit'); await sleep(400)
on = false; await watching
for (const [n, i] of [['normal', 900001], ['switched off', 900002]]) { const [{tx}] = await q('select tx::text tx from item where id = $1', [i]), p = proof(tx); out({before_the_kill: n, visible: !!p.seen, proved_on_disk: !!p.disk}) }
process.exit()
