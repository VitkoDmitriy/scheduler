#!/usr/bin/env python3
"""
Follow-up PostgreSQL 17 probe:
1. If postgres owns all existing public tables/sequences and revokes TRUNCATE,
   while svc_app retains CREATE on schema public, does app/store.mjs setup()
   succeed on restart while ALTER/DROP/TRUNCATE/DISABLE TRIGGER on existing tables fail?
2. Can svc_app run SET CONSTRAINTS ALL IMMEDIATE before SET LOCAL synchronous_commit = off?
"""
import json, subprocess as sp, time, uuid

RUN = f'q08-rights-probe2={uuid.uuid4().hex}'
C = f'architect-audit-rights2-{uuid.uuid4().hex[:6]}'

def sh(*a, check=True, input_text=None):
    r = sp.run(a, input=input_text, capture_output=True, text=True, timeout=30)
    if check and r.returncode:
        raise RuntimeError(f'{a}: rc={r.returncode}\nSTDOUT:{r.stdout}\nSTDERR:{r.stderr}')
    return r

def psql(user, db, sql, check=True):
    return sh('docker', 'exec', '-i', C, 'psql', '-h', '127.0.0.1', '-U', user, '-d', db, '-v', 'ON_ERROR_STOP=1', '-At', check=check, input_text=sql)

try:
    sh('docker', 'run', '-d', '--label', RUN,
       '--memory', '256m', '--memory-swap', '256m', '--pids-limit', '200', '--cpus', '1',
       '--name', C, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine',
       '-c', 'track_commit_timestamp=on')
    while sp.run(['docker', 'exec', C, 'psql', '-h', '127.0.0.1', '-U', 'postgres', '-qc', 'select 1'], capture_output=True).returncode:
        time.sleep(0.2)

    psql('postgres', 'postgres', """
        CREATE ROLE svc_app LOGIN PASSWORD 'x';
        CREATE DATABASE d0;
        GRANT CONNECT ON DATABASE d0 TO svc_app;
        \\c d0
        GRANT USAGE, CREATE ON SCHEMA public TO svc_app;
    """)
    setup_ddl = """
        create sequence if not exists user_number minvalue 30000 maxvalue 59998;
        create table if not exists sched(id text primary key, state text not null, period float8 not null, cursor float8 not null, uid int not null unique default nextval('user_number'), created float8 not null, held_until float8, held_why text, short_int int not null default 0);
        create table if not exists occ(sched text, due float8, state text not null default 'open', reason text, accepted float8, primary key(sched, due));
        create table if not exists attempt(id text primary key, n serial, sched text, due float8 not null, state text not null default 'running', begun float8, ended float8, why text, code text, lim int, ran int);
        create table if not exists gap(sched text, first float8, last float8, count int, why text);
    """
    psql('svc_app', 'd0', setup_ddl)

    # Harness takes ownership of existing tables/sequences, revokes TRUNCATE/REFERENCES/TRIGGER,
    # KEEPS CREATE on schema public so CREATE ... IF NOT EXISTS can notice-and-skip!
    psql('postgres', 'd0', """
        DO $$ DECLARE r record; BEGIN
          FOR r IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' LOOP
            EXECUTE format('ALTER TABLE public.%I OWNER TO postgres', r.tablename);
          END LOOP;
          FOR r IN SELECT sequencename FROM pg_sequences WHERE schemaname = 'public' LOOP
            EXECUTE format('ALTER SEQUENCE public.%I OWNER TO postgres', r.sequencename);
          END LOOP;
        END $$;
        REVOKE ALL ON ALL TABLES IN SCHEMA public FROM svc_app;
        REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM svc_app;
        GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO svc_app;
        GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO svc_app;
    """)

    out = {}
    out['setup_with_schema_create'] = {}
    r_setup = psql('svc_app', 'd0', setup_ddl, check=False)
    out['setup_with_schema_create']['full_setup'] = {'rc': r_setup.returncode, 'stderr': r_setup.stderr.strip()[:240]}
    for name, sql in [
        ('dml_insert_sched', "insert into sched(id, state, period, cursor, created) values('s1','active',2000,0,100);"),
        ('dml_insert_attempt', "insert into attempt(id, sched, due, begun, lim) values('a1','s1',2000,2000,60000);"),
        ('alter_table_blocked', 'alter table public.sched add column evil int;'),
        ('drop_table_blocked', 'drop table public.gap;'),
        ('disable_trigger_blocked', 'alter table public.sched disable trigger all;'),
        ('truncate_blocked', 'truncate public.gap;'),
        ('create_new_table_succeeds', 'create table public.sneaky(x int);'),
    ]:
        r = psql('svc_app', 'd0', sql, check=False)
        out['setup_with_schema_create'][name] = {'rc': r.returncode, 'stderr': r.stderr.strip()[:160]}

    # Also test SET CONSTRAINTS ALL IMMEDIATE before SET LOCAL synchronous_commit = off
    psql('postgres', 'd0', """
        CREATE SCHEMA test_record;
        CREATE TABLE test_record.change(seq bigserial PRIMARY KEY, sync_commit text NOT NULL DEFAULT current_setting('synchronous_commit'), kind text NOT NULL);
        CREATE FUNCTION test_record.note_commit() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, test_record AS $$
        BEGIN
          INSERT INTO test_record.change(kind) VALUES ('deferred');
          RETURN NULL;
        END $$;
        CREATE CONSTRAINT TRIGGER tr_commit AFTER INSERT OR UPDATE OR DELETE ON public.sched DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION test_record.note_commit();
    """)
    r_imm = psql('svc_app', 'd0', """
        BEGIN;
        UPDATE public.sched SET short_int = 2 WHERE id = 's1';
        SET CONSTRAINTS ALL IMMEDIATE;
        SET LOCAL synchronous_commit = off;
        COMMIT;
    """, check=False)
    rows = psql('postgres', 'd0', "SELECT json_agg(row_to_json(c) ORDER BY seq)::text FROM test_record.change c;").stdout.strip()
    out['set_constraints_immediate_bypass'] = {'rc': r_imm.returncode, 'recorded': json.loads(rows or '[]')}

    print(json.dumps(out, indent=2))
finally:
    sp.run(['docker', 'rm', '-f', '-v', C], capture_output=True)
