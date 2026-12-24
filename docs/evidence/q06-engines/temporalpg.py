# A Temporal server that keeps its state in PostgreSQL, as in cost.sh, instead of the development server with SQLite. One database container, one database and one server for each name.
import subprocess as sp, threading, time
def start(P, names, sh, owned):
    pg = f'{P}-tpg'; q = lambda *a: sp.run(['docker', 'exec', pg, 'psql', '-h', '127.0.0.1', '-U', 'postgres', *a], capture_output=True, text=True)
    sh('docker', 'network', 'create', P + '-inner')      # server and database keep talking when the scenarios cut the service off from the server
    sh('docker', 'run', '-d', '--name', pg, '--network', P, '-e', 'POSTGRES_PASSWORD=x', 'postgres:17-alpine', '-c', 'max_connections=600', '-c', 'synchronous_standby_names=nobody', '-c', 'synchronous_commit=local'); owned.append(pg); sh('docker', 'network', 'connect', '--alias', 'inner-db', P + '-inner', pg)
    while q('-qc', 'select 1').returncode: time.sleep(.2)
    tool = 'for d in temporal visibility; do n=temporal${d#temporal}; temporal-sql-tool --db $n create && temporal-sql-tool --db $n setup-schema -v 0.0 && temporal-sql-tool --db $n update-schema -d /etc/temporal/schema/postgresql/v12/$d/versioned || exit 1; done'
    sh('docker', 'run', '--rm', '--network', P, *sum((['-e', x] for x in ('SQL_PLUGIN=postgres12', f'SQL_HOST={pg}', 'SQL_PORT=5432', 'SQL_USER=postgres', 'SQL_PASSWORD=x')), []), '--entrypoint', 'sh', 'temporalio/admin-tools:1.32.4', '-c', tool, t=120)
    for n in range(len(names)):
        for new, old in ((f't{n}', 'temporal'), (f'v{n}', 'temporalvisibility')):
            assert q('-qc', f'create database {new} template {old}').returncode == 0 and q('-d', new, '-qc', f"update schema_version set db_name = '{new}'").returncode == 0      # the version is stored under the name of the database
    ready = []
    def one(n, name):
        env = ('DB=postgres12', 'DB_PORT=5432', 'POSTGRES_USER=postgres', 'POSTGRES_PWD=x', 'POSTGRES_SEEDS=inner-db', f'DBNAME=t{n}', f'VISIBILITY_DBNAME=v{n}', 'BIND_ON_IP=0.0.0.0', 'TEMPORAL_BROADCAST_ADDRESS=127.0.0.1', 'DYNAMIC_CONFIG_FILE_PATH=/tmp/dynamic.yaml')
        sh('docker', 'create', '--name', name, '--network', P + '-inner', *sum((['-e', x] for x in env), []), 'temporalio/server:1.32.4'); owned.append(name); sh('docker', 'network', 'connect', P, name)
        sp.run(['docker', 'cp', '-', f'{name}:/tmp'], input=tar, check=True, capture_output=True); sh('docker', 'start', name)
        for _ in range(40):
            if sp.run(['docker', 'run', '--rm', '--network', P, '--entrypoint', 'temporal', 'temporalio/admin-tools:1.32.4', 'operator', 'namespace', 'create', '-n', 'default', '--address', f'{name}:7233'], capture_output=True).returncode == 0: ready.append(name); return
            time.sleep(.5)
    import io, tarfile
    b = io.BytesIO(); f = tarfile.open(fileobj=b, mode='w'); i = tarfile.TarInfo('dynamic.yaml'); i.size = 3; i.mode = 0o644; f.addfile(i, io.BytesIO(b'{}\n')); f.close(); tar = b.getvalue()
    T = [threading.Thread(target=one, args=x) for x in enumerate(names)]; [t.start() for t in T]; [t.join() for t in T]
    if len(ready) < len(names): raise RuntimeError(f'only {ready} are ready')
    time.sleep(5)      # the server needs some seconds to see a new namespace
