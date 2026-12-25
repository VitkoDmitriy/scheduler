-- Read once, when the service is stopped and no transaction is open. One snapshot for everything.
begin isolation level repeatable read read only;
create function pg_temp.lines() returns setof text language sql as $$
  select row_to_json(x)::text from (select seq, tx::text, seen::text, tbl, op, old, new,
    extract(epoch from at)::float8 * 1000 at_ms,
    extract(epoch from pg_xact_commit_timestamp(tx::xid))::float8 * 1000 commit_ms
    from test_record.change order by seq) x $$;
select json_build_object('open', (select count(*) from pg_stat_activity where xact_start is not null and pid <> pg_backend_pid()),
  'fsync', current_setting('fsync'), 'created', (select json_agg(c) from test_record.created c),
  'not_permanent', (select count(*) from pg_class where relkind = 'r' and relnamespace = 'public'::regnamespace and relpersistence <> 'p'),
  'triggers', (select count(*) from pg_trigger where tgname = 'test_record' and tgenabled = 'O'),
  'tables', (select count(*) from pg_tables where schemaname = 'public'),
  'count', (select count(*) from test_record.change),
  'sum', (select md5(string_agg(l, E'\n')) from pg_temp.lines() l));
select * from pg_temp.lines();
commit;
