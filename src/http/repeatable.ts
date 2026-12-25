import type { FastifyReply, FastifyRequest } from 'fastify';
import type { Queries } from '../db/database.ts';
import {
  RequestKeyReused,
  type Answer,
  type RepeatableRequest,
  type RequestKeys,
} from '../request-keys.ts';
import { NoUserNumberLeft } from '../schedules.ts';
import { RequestError } from './errors.ts';
import { rawBody } from './raw-body.ts';

/** Creates and answers once per key of the client. A repeat gets the same bytes again. */
export async function answerOnce(
  requestKeys: RequestKeys,
  kind: RepeatableRequest['kind'],
  { request, reply }: { request: FastifyRequest; reply: FastifyReply },
  work: (queries: Queries) => Promise<Answer>,
): Promise<FastifyReply> {
  const key = readRequestKey(request);
  const { status, body, isRepeated } = await requestKeys
    .answerOnce({ kind, key, content: rawBody(request) }, work)
    .catch(refuseKnownProblems);
  if (isRepeated) reply.header('idempotency-replayed', 'true');
  return reply.code(status).type('application/json; charset=utf-8').send(body);
}

/** Something that is no key, or more than one, must not look like protection. */
function readRequestKey(request: FastifyRequest): string | null {
  const keys = request.raw.headersDistinct['idempotency-key'];
  if (keys === undefined) return null;
  const [key] = keys;
  if (keys.length === 1 && key !== undefined && /^[\x21-\x7e]{1,255}$/.test(key)) return key;
  const message = 'Idempotency-Key must be one value of 1 to 255 visible ASCII characters';
  throw new RequestError(400, 'invalid_request', message, 'Idempotency-Key');
}

function refuseKnownProblems(error: unknown): never {
  if (error instanceof NoUserNumberLeft) {
    throw new RequestError(409, 'no_user_number_left', error.message);
  }
  if (error instanceof RequestKeyReused) {
    throw new RequestError(409, 'request_key_reused', error.message, 'Idempotency-Key');
  }
  throw error;
}
