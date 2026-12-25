#!/usr/bin/env python3
"""
Empirical PostgreSQL 17 probe for method.md draft 2:
1. Can app/store.mjs setup() (CREATE SEQUENCE/TABLE IF NOT EXISTS) succeed on restart
   when the service role has DML-only rights (no table ownership, no CREATE on schema public)?
2. Does SET LOCAL synchronous_commit = off AFTER the last DML statement evade an AFTER
   row trigger recording current_setting('synchronous_commit'), and does a DEFERRABLE
   INITIALLY DEFERRED constraint trigger catch it at COMMIT time?
3. Can the DML-only role call pg_blocking_pids() on its own sibling session (T01/T02)?
"""
import json, subprocess as sp, time, uuid

RUN = f'q08-rights-probe={uuid.uuid4().hex}'
C = f'architect-audit-rights-{uuid.uuid4().hex[:6]}'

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

    out = {}
    # Create service role with temporary CREATE on public so initial setup() succeeds, then take over ownership + revoke CREATE
    psql('postgres', 'postgres', """
        CREATE ROLE svc_app LOGIN PASSWORD 'x';
        CREATE DATABASE d0;
        GRANT CONNECT ON DATABASE d0 TO svc_app;
        \\c d0
        GRANT USAGE, CREATE ON SCHEMA public TO svc_app;
    """)
    # Initial setup() as svc_app (exact DDL from architect-review-q08-cases/app/store.mjs)
    setup_ddl = """
        create sequence if not exists user_number minvalue 30000 maxvalue 59998;
        create table if not exists sched(id text primary key, state text not null, period float8 not null, cursor float8 not null, uid int not null unique default nextval('user_number'), created float8 not null, held_until float8, held_why text, short_int int not null default 0);
        create table if not exists occ(sched text, due float8, state text not null default 'open', reason text, accepted float8, primary key(sched, due));
        create table if not exists attempt(id text primary key, n serial, sched text, due float8 not null, state text not null default 'running', begun float8, ended float8, why text, code text, lim int, ran int);
        create table if not exists gap(sched text, first float8, last float8, count int, why text);
    """
    r_init = psql('svc_app', 'd0', setup_ddl, check=False)
    out['initial_setup_rc'] = r_init.returncode

    # Harness takes ownership of all public tables & sequences, revokes CREATE on schema public, grants DML only
    psql('postgres', 'd0', """
        DO $$ DECLARE r record; BEGIN
          FOR r IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' LOOP
            EXECUTE format('ALTER TABLE public.%I OWNER TO postgres', r.tablename);
          END LOOP;
          FOR r IN SELECT sequencename FROM pg_sequences WHERE schemaname = 'public' LOOP
            EXECUTE format('ALTER SEQUENCE public.%I OWNER TO postgres', r.sequencename);
          END LOOP;
        END $$;
        REVOKE CREATE ON SCHEMA public FROM PUBLIC;
        REVOKE CREATE ON SCHEMA public FROM svc_app;
        REVOKE ALL ON ALL TABLES IN SCHEMA public FROM svc_app;
        REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM svc_app;
        GRANT USAGE ON SCHEMA public TO svc_app;
        GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO svc_app;
        GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO svc_app;
    """)

    # Test 1: Restart setup() as svc_app WITHOUT CREATE on schema public (each statement individually!)
    stmts = [
        ('create_seq_if_not_exists', 'create sequence if not exists user_number minvalue 30000 maxvalue 59998;'),
        ('create_table_sched', 'create table if not exists sched(id text primary key, state text not null, period float8 not null, cursor float8 not null, uid int not null unique default nextval(\'user_number\'), created float8 not null, held_until float8, held_why text, short_int int not null default 0);'),
        ('create_table_attempt_serial', 'create table if not exists attempt(id text primary key, n serial, sched text, due float8 not null, state text not null default \'running\', begun float8, ended float8, why text, code text, lim int, ran int);'),
        ('dml_insert_sched', "insert into sched(id, state, period, cursor, created) values('s1','active',2000,0,100);"),
        ('dml_insert_attempt', "insert into attempt(id, sched, due, begun, lim) values('a1','s1',2000,2000,60000);"),
        ('dml_truncate_blocked', 'truncate public.gap;'),
        ('ddl_disable_trigger_blocked', 'alter table public.sched disable trigger all;'),
    ]
    out['restart_without_ddl'] = {}
    for name, sql in stmts:
        r = psql('svc_app', 'd0', sql, check=False)
        out['restart_without_ddl'][name] = {'rc': r.returncode, 'stderr': r.stderr.strip()[:160]}

    # Test 2: SET LOCAL synchronous_commit = off AFTER final DML vs row trigger vs DEFERRABLE INITIALLY DEFERRED constraint trigger
    psql('postgres', 'd0', """
        CREATE SCHEMA test_record;
        CREATE TABLE test_record.change(
            seq bigserial PRIMARY KEY,
            tx xid8 NOT NULL DEFAULT pg_current_xact_id(),
            sync_commit text NOT NULL DEFAULT current_setting('synchronous_commit'),
            isolation text NOT NULL DEFAULT current_setting('transaction_isolation'),
            kind text NOT NULL
        );
        CREATE FUNCTION test_record.note_row() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, test_record AS $$
        BEGIN
          INSERT INTO test_record.change(kind) VALUES ('row_trigger');
          RETURN NULL;
        END $$;
        CREATE FUNCTION test_record.note_commit() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, test_record AS $$
        BEGIN
          INSERT INTO test_record.change(kind) VALUES ('deferred_commit_trigger');
          RETURN NULL;
        END $$;
        CREATE TRIGGER tr_row AFTER INSERT OR UPDATE OR DELETE ON public.sched FOR EACH ROW EXECUTE FUNCTION test_record.note_row();
        CREATE CONSTRAINT TRIGGER tr_commit AFTER INSERT OR UPDATE OR DELETE ON public.sched DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION test_record.note_commit();
    """)
    r_async = psql('svc_app', 'd0', """
        BEGIN;
        UPDATE public.sched SET short_int = 1 WHERE id = 's1';
        SET LOCAL synchronous_commit = off;
        COMMIT;
    """, check=False)
    rows = psql('postgres', 'd0', "SELECT json_agg(row_to_json(c) ORDER BY seq)::text FROM test_record.change c;").stdout.strip()
    out['set_local_after_dml'] = {'rc': r_async.returncode, 'stderr': r_async.stderr.strip()[:160], 'recorded': json.loads(rows or '[]')}

    # Test 3: Can svc_app call pg_blocking_pids() on its own sibling connection (T01/T02)?
    r_blk = psql('svc_app', 'd0', 'SELECT pg_blocking_pids(pg_backend_pid());', check=False)
    out['pg_blocking_pids_as_svc_app'] = {'rc': r_blk.returncode, 'stdout': r_blk.stdout.strip(), 'stderr': r_blk.stderr.strip()[:160]}

    # Test 4: Can svc_app read test_record.change?
    r_priv = psql('svc_app', 'd0', 'SELECT count(*) FROM test_record.change;', check=False)
    out['svc_read_test_record_blocked'] = {'rc': r_priv.returncode, 'stderr': r_priv.stderr.strip()[:160]}

    print(json.dumps(out, indent=2))
finally:
    sp.run(['docker', 'rm', '-f', '-v', C], capture_output=True)
