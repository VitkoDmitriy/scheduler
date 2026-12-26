import type { FastifyError, FastifyInstance, FastifyReply, FastifyRequest } from 'fastify';
import { DatabaseUnavailable } from '../db/database.ts';
import { NotOwner } from '../db/ownership.ts';

/** Every code that an error answer can have. */
export type ErrorCode =
  | 'invalid_request'
  /** Nothing was done: a website of somebody else can have sent the request. */
  | 'host_not_allowed'
  | 'origin_not_allowed'
  | 'not_found'
  | 'schedule_deleted'
  | 'request_key_reused'
  | 'no_user_number_left'
  /** Nothing was done yet. */
  | 'starting'
  /** Nothing was done: another service holds the database, or it is uncertain whether one does. */
  | 'another_owner'
  | 'ownership_uncertain'
  /** Nothing was done: the service is about to end. */
  | 'stopping'
  /** It is unknown whether a change was saved. */
  | 'database_unavailable'
  | 'internal_error';

/** The format of every error answer. */
export interface ErrorBody {
  /** The field is only there if exactly one is wrong. */
  error: { code: ErrorCode; message: string; field?: string };
}

export function errorBody(code: ErrorCode, message: string, field?: string): ErrorBody {
  return { error: { code, message, ...(field !== undefined && { field }) } };
}

export const OWNERSHIP_UNCERTAIN =
  'The service lost its lock in the database and does not know yet whether it is still the only ' +
  'one. Until then nothing is started or changed';

/** An error that the caller is told about. */
export class RequestError extends Error {
  readonly statusCode: number;
  readonly code: ErrorCode;
  readonly field: string | undefined;

  constructor(statusCode: number, code: ErrorCode, message: string, field?: string) {
    super(message);
    this.statusCode = statusCode;
    this.code = code;
    this.field = field;
  }
}

export function registerErrorAnswers(app: FastifyInstance): void {
  app.setNotFoundHandler((request, reply) =>
    reply.code(404).send(errorBody('not_found', `${request.method} ${request.url} does not exist`)),
  );

  app.setErrorHandler<FastifyError>(answerError);
}

/** Also used for requests that Fastify refuses before it looks for a route. */
export function answerError(
  error: FastifyError,
  request: FastifyRequest,
  reply: FastifyReply,
): FastifyReply {
  if (error instanceof RequestError) {
    return reply.code(error.statusCode).send(errorBody(error.code, error.message, error.field));
  }
  if (error instanceof NotOwner) {
    return reply.code(503).send(errorBody('ownership_uncertain', OWNERSHIP_UNCERTAIN));
  }
  if (error instanceof DatabaseUnavailable) {
    request.log.warn({ err: error }, 'the database did not answer');
    const message =
      'The database did not answer. If this request was a change, it is unknown whether it was saved';
    return reply.code(503).send(errorBody('database_unavailable', message));
  }
  const status = error.statusCode ?? 500;
  if (status >= 400 && status < 500) {
    return reply.code(status).send(errorBody('invalid_request', error.message));
  }
  // The caller does not see internal details, the log does.
  request.log.error({ err: error }, 'request failed');
  return reply.code(500).send(errorBody('internal_error', 'The request failed unexpectedly'));
}
