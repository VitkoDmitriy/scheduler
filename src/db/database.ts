import { setTimeout as sleep } from 'node:timers/promises';
import type { FastifyBaseLogger } from 'fastify';
import { DatabaseError, Pool, type PoolClient, type QueryResultRow } from 'pg';
import { BEGIN, withLimits } from './connection.ts';

const CONNECT_LIMIT_MS = 5_000;
/** The database server itself ends a transaction that takes longer. */
const SERVER_LIMITS = {
  lock_timeout: 500,
  transaction_timeout: 5_000,
  // PostgreSQL itself refuses every change outside of `transaction`, where the owner is checked.
  default_transaction_read_only: 'on',
};
/** Ends the waiting for a database that accepts a query but never answers it. */
const ANSWER_LIMIT_MS = 10_000;
/** For health and metrics, which have to say soon that the database does not answer. */
const SOON_MS = 1_000;

/** The lock is taken, or the transaction took too long. */
const ENDED_ALONE = ['55P03', '25P04'];

/** The database gave no usable answer in time. It can be unknown whether a change was saved. */
export class DatabaseUnavailable extends Error {}

/** The database works, but has ended this one transaction at a limit. Others can go on. */
export class EndedAtLimit extends DatabaseUnavailable {}

/** Knows whether this service may change the database at the moment. */
export interface ChangeGuard {
  /** Fails if it is not certain that this service is the only one. Can wait for an answer first. */
  confirm(): Promise<void>;
  /**
   * Fails if another service has taken over. Otherwise, none can before the transaction has ended.
   * The connection of the lock can be lost for some time before this service knows it.
   */
  confirmWithin(queries: Queries): Promise<void>;
}

/** Sends queries, either each on its own or as part of a transaction. */
export interface Queries {
  query<Row extends QueryResultRow>(text: string, values?: unknown[]): Promise<Row[]>;
}

export class Database implements Queries {
  readonly #pool: Pool;
  readonly #guard: ChangeGuard;

  constructor(url: string, guard: ChangeGuard, log: FastifyBaseLogger) {
    this.#guard = guard;
    this.#pool = new Pool({
      ...withLimits(url, SERVER_LIMITS),
      connectionTimeoutMillis: CONNECT_LIMIT_MS,
      query_timeout: ANSWER_LIMIT_MS,
      keepAlive: true,
    });
    // An idle connection that breaks is replaced by the pool. Without a listener it would end the process.
    this.#pool.on('error', (error) => {
      log.warn({ err: error }, 'an idle database connection was lost');
    });
  }

  /** Only reads. */
  query<Row extends QueryResultRow>(text: string, values: unknown[] = []): Promise<Row[]> {
    return send(this.#pool, text, values);
  }

  /**
   * The only way to change something. Runs the work in one short transaction, if it is certain that
   * this service is the only one, and checks that again directly before the COMMIT. After any error
   * the connection is closed and never used again: the server then rolls back, unless it is already
   * carrying out the COMMIT.
   */
  async transaction<T>(work: (queries: Queries) => Promise<T>): Promise<T> {
    await this.#guard.confirm();
    return this.#transact(BEGIN, async (queries) => {
      await this.#guard.confirmWithin(queries);
      await this.#guard.confirm();
      const result = await work(queries);
      await this.#guard.confirm();
      return result;
    });
  }

  /** Several queries that all see the same moment. Changes nothing and waits for no lock. */
  snapshot<T>(work: (queries: Queries) => Promise<T>): Promise<T> {
    return this.#transact('begin isolation level repeatable read read only', work);
  }

  async #transact<T>(begin: string, work: (queries: Queries) => Promise<T>): Promise<T> {
    const client = await this.#connect();
    // A connection that breaks between two queries. The next query reports it.
    const ignore = () => undefined;
    client.on('error', ignore);
    try {
      await send(client, begin);
      const result = await work({ query: (text, values) => send(client, text, values) });
      await send(client, 'commit');
      client.off('error', ignore);
      client.release();
      return result;
    } catch (error) {
      client.release(true);
      throw error;
    }
  }

  async #connect(): Promise<PoolClient> {
    try {
      return await this.#pool.connect();
    } catch (error) {
      throw new DatabaseUnavailable(describeError(error), { cause: error });
    }
  }

  /** Only reads. Fails if there is no answer within a second, with the time to get a connection. */
  querySoon<Row extends QueryResultRow>(text: string, values: unknown[] = []): Promise<Row[]> {
    const tooLate = sleep(SOON_MS).then(() => {
      throw new DatabaseUnavailable(`no answer within ${SOON_MS} ms`);
    });
    return Promise.race([send<Row>(this.#pool, text, values, SOON_MS), tooLate]);
  }

  /** Whether the database answers within a second. */
  isReachable(): Promise<boolean> {
    return this.querySoon('select 1').then(
      () => true,
      () => false,
    );
  }
}

async function send<Row extends QueryResultRow>(
  target: Pool | PoolClient,
  text: string,
  values: unknown[] = [],
  limitMs = ANSWER_LIMIT_MS,
): Promise<Row[]> {
  const query = { text, values, query_timeout: limitMs };
  try {
    return (await target.query<Row>(query)).rows;
  } catch (error) {
    if (isAnswer(error)) throw error;
    const isAlone = error instanceof DatabaseError && ENDED_ALONE.includes(error.code ?? '');
    const Unavailable = isAlone ? EndedAtLimit : DatabaseUnavailable;
    throw new Unavailable(describeError(error), { cause: error });
  }
}

/**
 * The database refused what it was asked for. Not an answer in this sense: it is starting, stopping
 * or overloaded (08, 53, 57P), the lock is taken (55P03) or the transaction took too long (25P03, 25P04).
 */
export function isAnswer(error: unknown): error is DatabaseError {
  return error instanceof DatabaseError && !/^(08|53|57P|55P03|25P0[34])/.test(error.code ?? '');
}

export function describeError(error: unknown): string {
  if (error instanceof AggregateError) return error.errors.map(describeError).join(', ');
  return error instanceof Error ? error.message : String(error);
}
