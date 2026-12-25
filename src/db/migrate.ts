import { readdir, readFile } from 'node:fs/promises';
import { setTimeout as sleep } from 'node:timers/promises';
import type { FastifyBaseLogger } from 'fastify';
import { Client, DatabaseError } from 'pg';

const MIGRATIONS = new URL('../../migrations/', import.meta.url);
const RETRY_PAUSE_MS = 500;
const CONNECT_LIMIT_MS = 5_000;

interface Migration {
  name: string;
  sql: string;
}

/** A migration that the database has refused. Trying it again would not help. */
export class MigrationError extends Error {}

/** Waits until the database can be reached, however long that takes, and applies what is missing. */
export async function migrateWhenReachable(
  databaseUrl: string,
  log: FastifyBaseLogger,
): Promise<void> {
  const migrations = await readMigrations();
  let lastReason = '';
  for (;;) {
    try {
      return await migrate(databaseUrl, migrations, log);
    } catch (error) {
      if (error instanceof MigrationError) throw error;
      const reason = describe(error);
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
  log: FastifyBaseLogger,
): Promise<void> {
  const client = new Client({
    connectionString: databaseUrl,
    connectionTimeoutMillis: CONNECT_LIMIT_MS,
    keepAlive: true,
  });
  // A connection that breaks also rejects the running query, which is where it is handled.
  client.on('error', () => undefined);
  try {
    await client.connect();
    let applied = 0;
    for (const migration of migrations) if (await applyOnce(client, migration)) applied += 1;
    log.info({ applied, total: migrations.length }, 'the database schema is up to date');
  } finally {
    await client.end().catch(() => undefined);
  }
}

/** Migration and its record are one transaction, so a crash leaves both or neither. */
async function applyOnce(client: Client, { name, sql }: Migration): Promise<boolean> {
  try {
    await client.query('begin');
    // Waits for a transaction that a killed process may have left running in the database.
    await client.query(`select pg_advisory_xact_lock(hashtext('schema_migrations'))`);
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
      await client.query(sql);
      await client.query('insert into schema_migrations (name) values ($1)', [name]);
    }
    await client.query('commit');
    return rowCount === 0;
  } catch (error) {
    if (isRefusal(error)) {
      throw new MigrationError(`migration ${name} failed: ${error.message}`, { cause: error });
    }
    throw error;
  }
}

/** The database answered with an error, and not because it is starting, stopping or overloaded. */
function isRefusal(error: unknown): error is DatabaseError {
  return error instanceof DatabaseError && !/^(08|53|57P)/.test(error.code ?? '');
}

function describe(error: unknown): string {
  if (error instanceof AggregateError) return error.errors.map(describe).join(', ');
  return error instanceof Error ? error.message : String(error);
}
