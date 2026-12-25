-- Installed and removed by the harness. Notes every change of every table, and every object created later.
create schema test_record;
create table test_record.change(seq bigserial primary key, tx xid8 not null default pg_current_xact_id(),
  seen pg_snapshot not null default pg_current_snapshot(), at timestamptz not null default clock_timestamp(),
  tbl text not null, op text not null, old jsonb, new jsonb);
create table test_record.created(what text, name text);
create function test_record.note() returns trigger language plpgsql security definer
  set search_path = pg_catalog, pg_temp as $$ begin
  insert into test_record.change(tbl, op, old, new) values (tg_table_name, tg_op,
    case when tg_op <> 'INSERT' then to_jsonb(old) end, case when tg_op <> 'DELETE' then to_jsonb(new) end);
  return null; end $$;
create function test_record.note_created() returns event_trigger language plpgsql security definer
  set search_path = pg_catalog, pg_temp as $$ begin
  insert into test_record.created select command_tag, object_identity from pg_event_trigger_ddl_commands(); end $$;
do $$ declare t text; begin
  for t in select tablename from pg_tables where schemaname = 'public' loop
    execute format('create trigger test_record after insert or update or delete on public.%I
      for each row execute function test_record.note()', t);
  end loop; end $$;
create event trigger test_record_created on ddl_command_end execute function test_record.note_created();
