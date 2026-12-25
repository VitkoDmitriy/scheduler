"""Question: whose connection does the harness count at the handover, although it revoked CONNECT and closed all sessions?
Repeats the three statements of harness.py (383-388) with the unchanged service and rights.sql, and lists the sessions of the
service before and after each. Second database: the same, but CONNECT is also revoked from PUBLIC.
Usage: probe.py CHECKER_DIR APP_DIR"""
import json, subprocess as sp, sys, time
CH, APP = sys.argv[1:3]
P = 'architect-q08-handover'; L = f'{P}=1'
def sh(*a, inp=None, check=True):
    r = sp.run(a, input=inp, capture_output=True, text=True, timeout=90)
    if check and r.returncode: raise SystemExit(f'{a[:4]} {r.stderr[-500:]}')
    return r.stdout.strip()
def q(db, sql): return sh('docker','exec','-i',f'{P}-db','psql','-h','127.0.0.1','-U','postgres','-d',db,'-v','ON_ERROR_STOP=1','-qAt',inp=sql)
SESS = """select coalesce(json_agg(json_build_object('pid',pid,'started_ms',round(extract(epoch from backend_start)*1000)::bigint,'state',state,
 'app',application_name,'query',left(query,40)) order by backend_start),'[]') from pg_stat_activity where datname=current_database() and usename='svc_app'"""
RIGHTS = open(f'{CH}/rights.sql').read(); RECORD = open(f'{CH}/record.sql').read()
try:
    sh('docker','network','create','--label',L,P)
    sh('docker','run','-d','--label',L,'--memory','256m','--memory-swap','256m','--pids-limit','200','--cpus','1','--name',f'{P}-db','--network',P,'-e','POSTGRES_PASSWORD=x','postgres:17-alpine','-c','track_commit_timestamp=on','-c','max_connections=200')
    while sp.run(['docker','exec',f'{P}-db','psql','-h','127.0.0.1','-U','postgres','-qc','select 1'],capture_output=True).returncode: time.sleep(.2)
    print(q('postgres','select version()')[:40]); q('postgres',"CREATE ROLE svc_app LOGIN PASSWORD 'x'")
    for n in range(6):
        db=f'd{n}'; public = n % 2
        q('postgres',f'CREATE DATABASE {db}'); q('postgres',f'GRANT CONNECT ON DATABASE {db} TO svc_app'); q(db,'GRANT USAGE, CREATE ON SCHEMA public TO svc_app')
        A=(int(time.time())+30)*1000
        sh('docker','run','-d','--init','--label',L,'--cap-drop','ALL','--cap-add','SETUID','--cap-add','SETGID','--security-opt','no-new-privileges','--memory','144m','--memory-swap','144m','--pids-limit','1000','--cpus','1','--name',f'{P}-{n}','--network',P,'-v',f'{APP}:/app:ro','--tmpfs','/ledger',
           '-e',f'FIRST_USER={30000+30*n}','-e',f'ANCHOR={A}','-e','SLOTS=8','-e','LIMIT=3600000','-e','PROCESSES=100','-e','MODE=unprotected','-e',f'DB=postgres://svc_app:x@{P}-db/{db}','-e','PERIODS={"fast":2000}','-e','COMMANDS={"fast":"sleep 0.2"}','-e','TIMETABLES={}','node:24-bookworm-slim','node','/app/service.mjs')
        t=time.time()
        while time.time()-t<15 and q(db,"select count(*) from pg_tables where schemaname='public'")!='4': time.sleep(.1)
        time.sleep(1)
        before=json.loads(q(db,SESS))
        q('postgres',f'REVOKE CONNECT ON DATABASE {db} FROM svc_app' + (', PUBLIC' if public else ''))
        may=q('postgres',f"select has_database_privilege('svc_app','{db}','CONNECT')")
        revoked=float(q(db,'select extract(epoch from clock_timestamp())*1000'))
        closed=q(db,RIGHTS).splitlines()
        q(db,RECORD)
        proof=json.loads(q(db,SESS)); now=float(q(db,'select extract(epoch from clock_timestamp())*1000'))
        later=[]
        for _ in range(8): later.append(len(json.loads(q(db,SESS)))); time.sleep(.1)
        q('postgres',f'GRANT CONNECT ON DATABASE {db} TO svc_app' + (', PUBLIC' if public else '')); time.sleep(2.5)
        back=json.loads(q(db,SESS)); alive=sh('docker','inspect','-f','{{.State.Running}}',f'{P}-{n}')
        old={x['pid'] for x in before}
        print(json.dumps({'db':db,'revoked from':'svc_app and PUBLIC' if public else 'svc_app only (as in the harness)','may still connect':may,
          'before':[(x['pid'],round(x['started_ms']-revoked),x['state']) for x in before],'closed':len(closed),
          'at the proof':[(x['pid'],'old session' if x['pid'] in old else 'new session',f"started {round(x['started_ms']-revoked)} ms after the revoke",x['state'],x['query']) for x in proof],
          'next 8 readings':later,'after the grant':len(back),'service runs':alive}))
        sh('docker','rm','-f',f'{P}-{n}')
finally:
    ids=sh('docker','ps','-aq','--filter',f'label={L}').split()
    if ids: sh('docker','rm','-f','-v',*ids)
    sh('docker','network','rm',P,check=False)
