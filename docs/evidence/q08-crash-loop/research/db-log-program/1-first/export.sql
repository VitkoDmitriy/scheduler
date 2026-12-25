-- Draft 4 single-snapshot export: metadata, final_tables, change count, SHA-256, and ordered rows.
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
WITH ordered AS (
  SELECT c.seq, row_to_json(x)::text AS line
  FROM test_record.change c
  CROSS JOIN LATERAL (
    SELECT c.seq, c.tx::text AS tx, c.seen::text AS seen, c.tbl, c.op, c.old, c.new,
      extract(epoch from c.at)::float8 * 1000 AS at_ms,
      extract(epoch from pg_xact_commit_timestamp(c.tx::xid))::float8 * 1000 AS commit_ms
  ) x
),
meta AS (
  SELECT jsonb_build_object(
    'at_vm_ms', extract(epoch from clock_timestamp())::float8 * 1000,
    'snapshot', pg_current_snapshot()::text, 'fsync', current_setting('fsync'),
    'tables', COALESCE((SELECT json_agg(json_build_object('name', cl.relname, 'persistence', cl.relpersistence)
      ORDER BY cl.relname) FROM pg_class cl JOIN pg_namespace ns ON ns.oid = cl.relnamespace
      WHERE ns.nspname = 'public' AND cl.relkind IN ('r', 'p')), '[]'::json),
    'triggers', COALESCE((SELECT json_agg(json_build_object('table', cl.relname, 'trigger', tg.tgname,
      'enabled', tg.tgenabled) ORDER BY cl.relname, tg.tgname) FROM pg_trigger tg
      JOIN pg_class cl ON cl.oid = tg.tgrelid JOIN pg_namespace ns ON ns.oid = cl.relnamespace
      WHERE NOT tg.tgisinternal AND ns.nspname = 'public'), '[]'::json),
    'ddl_events', COALESCE((SELECT json_agg(row_to_json(d) ORDER BY d.seq) FROM test_record.ddl_event d), '[]'::json),
    'final_tables', json_build_object(
      'sched', COALESCE((SELECT json_agg(t ORDER BY t.id) FROM public.sched t), '[]'::json),
      'occ', COALESCE((SELECT json_agg(t ORDER BY t.sched, t.due) FROM public.occ t), '[]'::json),
      'attempt', COALESCE((SELECT json_agg(t ORDER BY t.n) FROM public.attempt t), '[]'::json),
      'gap', COALESCE((SELECT json_agg(t ORDER BY t.sched, t.first, t.last, t.count, t.why)
        FROM public.gap t), '[]'::json)),
    'change_count', (SELECT count(*)::int FROM ordered),
    'change_sha256', encode(sha256(convert_to(
      COALESCE((SELECT string_agg(line, E'\n' ORDER BY seq) || E'\n' FROM ordered), ''), 'UTF8')), 'hex')
  )::text AS line
)
SELECT line FROM (
  SELECT 0::bigint AS ord, 0::bigint AS seq, line FROM meta
  UNION ALL
  SELECT 1::bigint, seq, line FROM ordered
) u ORDER BY ord, seq;
COMMIT;
