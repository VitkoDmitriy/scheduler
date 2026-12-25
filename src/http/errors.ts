import type { FastifyError, FastifyInstance, FastifyReply, FastifyRequest } from 'fastify';
import { DatabaseUnavailable } from '../db/database.ts';

/** The format of every error answer. */
export interface ErrorBody {
  error: { code: string; message: string };
}

export function errorBody(code: string, message: string): ErrorBody {
  return { error: { code, message } };
}

/** An error that the caller is told about. */
export class RequestError extends Error {
  readonly statusCode: number;
  readonly code: string;

  constructor(statusCode: number, code: string, message: string) {
    super(message);
    this.statusCode = statusCode;
    this.code = code;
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
    return reply.code(error.statusCode).send(errorBody(error.code, error.message));
  }
  if (error instanceof DatabaseUnavailable) {
    request.log.warn({ err: error }, 'the database did not answer');
    const message =
      'The database did not answer. If this request was a change, it is unknown whether it was saved';
    return reply.code(503).send(errorBody('unavailable', message));
  }
  const status = error.statusCode ?? 500;
  if (status >= 400 && status < 500) {
    return reply.code(status).send(errorBody('invalid_request', error.message));
  }
  // The caller does not see internal details, the log does.
  request.log.error({ err: error }, 'request failed');
  return reply.code(500).send(errorBody('internal_error', 'The request failed unexpectedly'));
}
