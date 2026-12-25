import { createHash } from 'node:crypto';
import type { Database, Queries } from './db/database.ts';

/** Exactly what is sent, so that a repeat gets the same bytes. */
export interface Answer {
  readonly status: number;
  readonly body: string;
}

export interface RepeatableRequest {
  readonly kind: 'create_schedule' | 'import';
  /** The client's own name for this request. Null: every request is a new one. */
  readonly key: string | null;
  /** The bytes of the body as they arrived. */
  readonly content: Uint8Array;
}

/** The key belongs to an earlier request with another content. */
export class RequestKeyReused extends Error {}

/**
 * Protects a request against being carried out twice. This has nothing to do with the key of an
 * occurrence, which protects the effects of a command.
 */
export class RequestKeys {
  readonly #database: Database;

  constructor(database: Database) {
    this.#database = database;
  }

  /**
   * Claims the key, does the work and saves its answer in one transaction. If the work fails, the
   * key is free again. Of two requests at the same moment, the second one waits for the first.
   */
  answerOnce(
    { kind, key, content }: RepeatableRequest,
    work: (queries: Queries) => Promise<Answer>,
  ): Promise<Answer & { isRepeated: boolean }> {
    return this.#database.transaction(async (queries) => {
      if (key === null) return { ...(await work(queries)), isRepeated: false };
      const fingerprint = createHash('sha256').update(content).digest();
      // The database decides who is first. This comes before any other change.
      const claimed = await queries.query(
        `insert into request_keys (kind, key, fingerprint) values ($1, $2, $3)
         on conflict do nothing returning key`,
        [kind, key, fingerprint],
      );
      if (claimed.length === 0) {
        const [saved] = await queries.query<Answer & { fingerprint: Buffer }>(
          'select fingerprint, status, body from request_keys where kind = $1 and key = $2',
          [kind, key],
        );
        if (!saved) throw new Error('a claimed request key has disappeared');
        if (!fingerprint.equals(saved.fingerprint)) {
          throw new RequestKeyReused('This key was used for a request with another content');
        }
        return { status: saved.status, body: saved.body, isRepeated: true };
      }
      const answer = await work(queries);
      await queries.query(
        'update request_keys set status = $3, body = $4 where kind = $1 and key = $2',
        [kind, key, answer.status, answer.body],
      );
      return { ...answer, isRepeated: false };
    });
  }
}
