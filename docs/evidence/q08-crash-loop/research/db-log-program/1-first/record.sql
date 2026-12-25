-- Draft 4 database record: row trigger on every public table + DDL creation event trigger.
CREATE SCHEMA test_record;
REVOKE ALL ON SCHEMA test_record FROM PUBLIC;
CREATE TABLE test_record.change (
  seq bigserial PRIMARY KEY,
  tx xid8 NOT NULL DEFAULT pg_current_xact_id(),
  seen pg_snapshot NOT NULL DEFAULT pg_current_snapshot(),
  at timestamptz NOT NULL DEFAULT clock_timestamp(),
  tbl text NOT NULL, op text NOT NULL, old jsonb, new jsonb
);
CREATE TABLE test_record.ddl_event (
  seq bigserial PRIMARY KEY,
  at timestamptz NOT NULL DEFAULT clock_timestamp(),
  tag text NOT NULL, obj text
);
CREATE FUNCTION test_record.note() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER
  SET search_path = pg_catalog, test_record AS $$
BEGIN
  INSERT INTO test_record.change(tbl, op, old, new)
  VALUES (tg_table_name, tg_op,
    CASE WHEN tg_op <> 'INSERT' THEN to_jsonb(OLD) END,
    CASE WHEN tg_op <> 'DELETE' THEN to_jsonb(NEW) END);
  RETURN NULL;
END $$;
CREATE FUNCTION test_record.note_ddl() RETURNS event_trigger LANGUAGE plpgsql SECURITY DEFINER
  SET search_path = pg_catalog, test_record AS $$
BEGIN
  INSERT INTO test_record.ddl_event(tag, obj)
  SELECT command_tag, object_identity FROM pg_event_trigger_ddl_commands();
END $$;
DO $$
DECLARE t text;
BEGIN
  FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' LOOP
    EXECUTE format('CREATE TRIGGER test_record AFTER INSERT OR UPDATE OR DELETE ON public.%I '
      'FOR EACH ROW EXECUTE FUNCTION test_record.note()', t);
  END LOOP;
END $$;
CREATE EVENT TRIGGER test_record_ddl ON ddl_command_end EXECUTE FUNCTION test_record.note_ddl();
