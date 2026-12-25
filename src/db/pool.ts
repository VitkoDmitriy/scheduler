import type { FastifyBaseLogger } from 'fastify';
import { Pool } from 'pg';

const CONNECT_LIMIT_MS = 5_000;
/** Ends the waiting for a database that accepts a query but never answers it. */
const ANSWER_LIMIT_MS = 10_000;
const HEALTH_QUERY = { text: 'select 1', query_timeout: 2_000 };

export function createPool(databaseUrl: string, log: FastifyBaseLogger): Pool {
  const pool = new Pool({
    connectionString: databaseUrl,
    connectionTimeoutMillis: CONNECT_LIMIT_MS,
    query_timeout: ANSWER_LIMIT_MS,
    keepAlive: true,
  });
  // An idle connection that breaks is replaced by the pool. Without a listener it would end the process.
  pool.on('error', (error) => log.warn({ err: error }, 'an idle database connection was lost'));
  return pool;
}

export async function isReachable(pool: Pool): Promise<boolean> {
  try {
    await pool.query(HEALTH_QUERY);
    return true;
  } catch {
    return false;
  }
}
