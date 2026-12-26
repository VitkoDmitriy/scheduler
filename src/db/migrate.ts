import { readdir, readFile } from 'node:fs/promises';
import { setTimeout as sleep } from 'node:timers/promises';
import type { FastifyBaseLogger } from 'fastify';
import { Client } from 'pg';
import { BEGIN, withLimits } from './connection.ts';
import { describeError, isAnswer, type ChangeGuard } from './database.ts';

const MIGRATIONS = new URL('../../migrations/', import.meta.url);
const RETRY_PAUSE_MS = 500;
const CONNECT_LIMIT_MS = 5_000;
/** For everything but the migrations themselves: waiting for the lock and for each answer. */
const WAIT_LIMIT_MS = 5_000;
/** A migration may rewrite a large table. The database ends it first, then the service gives up. */
const MIGRATION_LIMIT_MS = 10 * 60_000;
/** Also hold if the service is gone: the database itself ends a transaction nobody continues. */
const SERVER_LIMITS = {
  lock_timeout: WAIT_LIMIT_MS,
  idle_in_transaction_session_timeout: WAIT_LIMIT_MS,
  statement_timeout: MIGRATION_LIMIT_MS,
};

interface Migration {
  name: string;
  sql: string;
}

/** The database has refused a migration, or it is not one of ours. Trying again would not help. */
export class MigrationError extends Error {}

/** Waits until the database can be reached, however long that takes, and applies what is missing. */
export async function migrateWhenReachable(
  databaseUrl: string,
  guard: ChangeGuard,
  log: FastifyBaseLogger,
): Promise<void> {
  const migrations = await readMigrations();
  let lastReason = '';
  for (;;) {
    try {
      return await migrate(databaseUrl, migrations, guard, log);
    } catch (error) {
      if (error instanceof MigrationError) throw error;
      const reason = describeError(error);
      if (reason !== lastReason) log.warn({ reason }, 'waiting for the database');
      lastReason = reason;
      await sleep(RETRY_PAUSE_MS);
    }
  }
}

async function readMigrations(): Promise<Migration[]> {
  const names = (await readdir(MIGRATIONS)).filter((name) => name.endsWith('.sql')).sort();
  return Promise.all(
    names.map(async (name) => ({ name, sql: await readFile(new URL(name, MIGRATIONS), 'utf8') })),
  );
}

async function migrate(
  databaseUrl: string,
  migrations: Migration[],
  guard: ChangeGuard,
  log: FastifyBaseLogger,
): Promise<void> {
  const client = new Client({
    ...withLimits(databaseUrl, SERVER_LIMITS),
    connectionTimeoutMillis: CONNECT_LIMIT_MS,
    query_timeout: WAIT_LIMIT_MS,
    keepAlive: true,
  });
  // A connection that breaks also rejects the running query, which is where it is handled.
  client.on('error', () => undefined);
  try {
    await client.connect();
    await refuseUnknown(client, migrations);
    let applied = 0;
    for (const migration of migrations) {
      if (await applyOnce(client, migration, guard)) applied += 1;
    }
    log.info({ applied, total: migrations.length }, 'the database schema is up to date');
  } finally {
    // Nothing depends on the end of the connection, and waiting for it could take forever.
    void client.end().catch(() => undefined);
  }
}

/** Another version has other tables, and working with them could make the history wrong. */
async function refuseUnknown(client: Client, migrations: Migration[]): Promise<void> {
  await beginAlone(client);
  const { rows: tables } = await client.query<{ exists: boolean }>(
    `select to_regclass('schema_migrations') is not null as exists`,
  );
  if (tables[0]?.exists) {
    const { rows } = await client.query<{ name: string }>(
      'select name from schema_migrations where name <> all ($1) order by name',
      [migrations.map(({ name }) => name)],
    );
    if (rows.length > 0) {
      const names = rows.map(({ name }) => name).join(', ');
      throw new MigrationError(
        'the database comes from another version of the scheduler. ' +
          `It contains migrations that this version does not know: ${names}. ` +
          'Nothing was changed. Start the matching version, ' +
          'or use a new, empty volume for the database and keep the old one',
      );
    }
  }
  await client.query('commit');
}

async function beginAlone(client: Client): Promise<void> {
  await client.query(BEGIN);
  // Waits for a transaction that a killed process may have left running in the database.
  await client.query(`select pg_advisory_xact_lock(hashtext('schema_migrations'))`);
}

/** Migration and its record are one transaction, so a crash leaves both or neither. */
async function applyOnce(
  client: Client,
  { name, sql }: Migration,
  guard: ChangeGuard,
): Promise<boolean> {
  try {
    await beginAlone(client);
    // The wait can take long. If it is uncertain now, all of this is discarded and tried again.
    await guard.confirm();
    await client.query(
      `create table if not exists schema_migrations (
         name text primary key,
         applied_at timestamptz not null default now()
       )`,
    );
    const { rowCount } = await client.query('select from schema_migrations where name = $1', [
      name,
    ]);
    if (rowCount === 0) {
      const transaction = await currentTransaction(client);
      const migration = { text: sql, query_timeout: MIGRATION_LIMIT_MS + WAIT_LIMIT_MS };
      await client.query(migration);
      if ((await currentTransaction(client)) !== transaction) {
        throw new MigrationError(`migration ${name} failed: it must not end its own transaction`);
      }
      await client.query('insert into schema_migrations (name) values ($1)', [name]);
    }
    await guard.confirm();
    await client.query('commit');
    return rowCount === 0;
  } catch (error) {
    if (isAnswer(error)) {
      throw new MigrationError(`migration ${name} failed: ${error.message}`, { cause: error });
    }
    throw error;
  }
}

async function currentTransaction(client: Client): Promise<string | undefined> {
  const { rows } = await client.query<{ id: string }>('select pg_current_xact_id()::text as id');
  return rows[0]?.id;
}
