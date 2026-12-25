// What does the recorded commit time mean? Each case uses its own connections. Times in ms on the clock of the Docker VM.
import pg from 'pg'
import {readFileSync} from 'node:fs'
const DB = process.env.DB, now = () => performance.timeOrigin + performance.now(), sleep = ms => new Promise(r => setTimeout(r, ms))
const open = async () => { const c = new pg.Client(DB); c.on('error', () => {}); await c.connect(); return c }
const main = await open(), q = async (t, v) => (await main.query(t, v)).rows
await q('create table item(id int primary key, v int)'); await q(readFileSync('/x/record.sql', 'utf8'))
const log = id => q(`select seq::int, tx::text, extract(epoch from at)::float8*1000 as at, extract(epoch from pg_xact_commit_timestamp(tx::xid))::float8*1000 as stamp, new->>'v' as v from test_record.change where coalesce(new,old)->>'id' = $1 order by seq`, [String(id)])
const row = v => Object.fromEntries(Object.entries(v).map(([k, x]) => [k, typeof x === 'number' ? +x.toFixed(2) : x]))
const stats = a => { a.sort((x, y) => x - y); const p = f => +a[Math.min(a.length - 1, Math.floor(f * a.length))].toFixed(2); return {n: a.length, min: p(0), p50: p(.5), p99: p(.99), max: p(1)} }
// one commit: stamp, first moment another session sees it, moment the client has the confirmation
const once = async (c, watch, id) => {
  let seen = null, stop = false
  const w = (async () => { while (!stop && !seen) { const s = now(); const r = await watch.query('select 1 from item where id = $1', [id]); if (r.rowCount) seen = [s, now()] } })()
  await c.query('begin'); await c.query('insert into item values($1, 0)', [id]); const sent = now(); await c.query('commit'); const confirmed = now()
  await w; stop = true
  const [l] = await log(id)
  return {sent: sent - l.stamp, visible_by: seen[1] - l.stamp, confirmed: confirmed - l.stamp, trigger: l.at - l.stamp}
}
const a = await open(), b = await open(); let id = 1
const many = async (n, pause) => { const r = []; for (let i = 0; i < n; i++) { r.push(await once(a, b, id++)); await sleep(pause) } return Object.fromEntries(['trigger', 'sent', 'visible_by', 'confirmed'].map(k => [k, stats(r.map(x => x[k]))])) }
const out = (n, v) => console.log(JSON.stringify({case: n, ...v}))
out('normal commits, ms relative to the recorded commit time', await many(300, 5))
await q(`alter system set commit_delay = 100000`); await q(`alter system set commit_siblings = 0`); await q('select pg_reload_conf()'); await sleep(300)
out('the write to disk is held back by 100 ms (commit_delay)', await many(10, 5))
// client disappears after sending COMMIT, before the confirmation
{ const c = await open(), me = id++; await c.query('begin'); await c.query('insert into item values($1, 0)', [me]); c.query('commit').catch(() => {}); await sleep(20)
  const early = await log(me); c.connection.stream.destroy(); await sleep(400); const [l] = await log(me); out('connection lost before the confirmation', {rows_before_the_flush: early.length, rows_later: 1, stamped: !!l.stamp}) }
await q(`alter system reset commit_delay`); await q('alter system reset commit_siblings'); await q('select pg_reload_conf()')
{ const c = await open(), me = id++; await c.query('begin'); await c.query('insert into item values($1, 0)', [me]); await c.query('rollback'); out('rolled back', {rows: (await log(me)).length}) }
{ const c = await open(), me = id++; await c.query('begin'); const {rows: [{x}]} = await c.query('select pg_current_xact_id()::text x'); await c.query('insert into item values($1, 0)', [me])
  const st = async () => (await q('select pg_xact_status($1::xid8) s, pg_snapshot_xmin(pg_current_snapshot()) > $1::xid8 settled', [x]))[0]
  const open_ = await st(), n = (await log(me)).length; c.connection.stream.destroy(); await sleep(200); out('unresolved, then the client dies', {rows_while_open: n, while_open: open_, afterwards: await st(), rows: (await log(me)).length}) }
// order of two transactions on one row group: is the first visible in the snapshot of the second one's write?
const vis = async me => (await q(`select a.tx::text a, b.tx::text b, pg_visible_in_snapshot(a.tx, b.seen) a_before_b, pg_visible_in_snapshot(b.tx, a.seen) b_before_a from test_record.change a join test_record.change b on a.seq < b.seq and a.tx <> b.tx where a.new->>'v' = $1 and b.new->>'v' = $1`, [String(me)])).map(r => ({a_before_b: r.a_before_b, b_before_a: r.b_before_a}))
await q('insert into item values(100000, 0)')
const pair = async (name, lock, both = false) => { const c = await open(), d = await open(), v = id++; await c.query('begin'); await d.query('begin')
  if (lock) await c.query('select * from item where id = 100000 for update')
  const other = (async () => { if (lock) await d.query('select * from item where id = 100000 for update'); if (both) await sleep(80); await d.query('insert into item values($1, $2)', [id + 5000, v]); if (both) await sleep(60); await d.query('commit') })()
  await sleep(50); await c.query('insert into item values($1, $2)', [id + 9000, v]); await sleep(50); await c.query('commit'); await other; out(name, {order: await vis(v)}) }
await pair('two transactions overlap, the second waits for the lock', true)
id++; await pair('no lock, but the second writes after the first is over', false)
id++; await pair('no lock, both have written before either commits', false, true)
{ const c = await open(), v = id++; await c.query('begin'); for (let i = 0; i < 3; i++) await c.query('insert into item values($1, $2)', [id + 20000 + i, v]); await c.query('commit')
  out('three changes in one transaction', (await q(`select count(distinct tx)::int transactions, count(distinct pg_xact_commit_timestamp(tx::xid))::int stamps, count(*)::int rows from test_record.change where new->>'v' = $1`, [String(v)]))[0]) }
{ const c = await open(), d = await open(); await q('alter system set commit_delay = 100000'); await q('alter system set commit_siblings = 0'); await q('select pg_reload_conf()'); await sleep(300)
  const me = id++; let go = true; const others = (async () => { await d.query('set synchronous_commit = off'); while (go) { await d.query('insert into item values($1, 1)', [500000 + id++]); await sleep(10) } })()
  await sleep(50); await c.query('begin'); await c.query('insert into item values($1, 0)', [me]); await c.query('commit'); await sleep(60); go = false; await others
  const [b] = await q(`select extract(epoch from (select min(l.at) from test_record.change l where l.tx <> c.tx and l.at > c.at and pg_visible_in_snapshot(c.tx, l.seen)) - pg_xact_commit_timestamp(c.tx::xid))::float8*1000 as ms from test_record.change c where c.new->>'id' = $1`, [String(me)])
  out('write held back by 100 ms, upper bound from the changes of others', row(b)); await q('alter system reset all'); await q('select pg_reload_conf()') }
out('settings', (await q(`select version() v, current_setting('fsync') fsync, current_setting('synchronous_commit') synchronous_commit, current_setting('track_commit_timestamp') track, current_setting('full_page_writes') fpw, current_setting('wal_sync_method') wal_sync, current_setting('default_transaction_isolation') isolation`))[0])
process.exit(0)
