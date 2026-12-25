import pg from 'pg'
import {readFileSync} from 'node:fs'
const open=async()=>{ const c=new pg.Client(process.env.DB);await c.connect();return (t,v)=>c.query(t,v).then(r=>r.rows) }
const a=await open(), b=await open(), o=await open()
await o('create table parent(id int primary key); insert into parent values(1); create table fact(id int primary key, v int); insert into fact values(0,0)')
await o(readFileSync('/x/record.sql','utf8'))
const print=(k,v)=>console.log(JSON.stringify({k,v}))
const [{pid}]=await b('select pg_backend_pid() pid')
async function wait(){
 for (let i=0; i<200; i++){
    if ((await o("select 1 from pg_stat_activity where pid=$1 and wait_event_type='Lock'",[pid])).length) return
    await new Promise(r=>setTimeout(r,5))
 }
 throw Error('no actual wait')
}
const compare=(x,y)=>o(`select a.seq,b.seq as later,a.new,b.new as other, pg_visible_in_snapshot(a.tx,b.seen) earlier_seen,pg_visible_in_snapshot(b.tx,a.seen) later_seen from test_record.change a,test_record.change b where a.new->>'id'=$1 and b.new->>'id'=$2`,[String(x),String(y)])
let i=10
for(const iso of ['read committed','repeatable read','serializable']){
 await a('begin');await a('select * from parent for update')
 await b('begin isolation level '+iso)
 const block=b('select * from parent for update')
 await wait()
 await a('insert into fact values($1,1)',[i]);await a('commit')
 await block
 await b('insert into fact values($1,2)',[i+1]);await b('commit')
 print(iso+' lock before separate independent writes',await compare(i,i+1));i+=2
}
// Single statement with a snapshot before a commit and a trigger snapshot afterwards.
await a('begin'); await a('select * from parent for update')
const doing=b('insert into fact select 21, (select count(*) from fact where id=20) from (select * from parent for update) q')
await wait(); await a('insert into fact values(20,1)');await a('commit');await doing
print('single statement counted preceding row?',await compare(20,21))
await a('begin');await a('savepoint s');await a('insert into fact values(30,1)');await a('rollback to s')
await a('insert into fact values(31,1)');await a('release s');await a('insert into fact values(32,1)');await a('commit')
print('savepoint',await o("select seq,tx::text,new from test_record.change where (new->>'id')::int between 30 and 32 order by seq"))
await a('begin');await a("alter table fact disable trigger test_record")
await a("update fact set v=1 where id=0");await a("alter table fact enable trigger test_record");await a("commit")
await a("begin");await a("alter table fact disable trigger test_record");await a("update fact set v=0 where id=0");await a("alter table fact enable trigger test_record");await a("commit")
print('two committed changes invisible',await o("select v,tgenabled,(select count(*) from test_record.change where new->>'id'='0') as records from fact,pg_trigger where id=0 and tgrelid='fact'::regclass and tgname='test_record'"))
await a('begin');await a('set local synchronous_commit=off');await a('insert into fact values(40,1)');await a('commit')
print('async visibility',await o("select id,pg_current_wal_flush_lsn()<pg_current_wal_insert_lsn() as wal_outstanding from fact where id=40"))
process.exit(0)
