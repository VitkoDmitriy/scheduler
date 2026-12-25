import type { FastifyError, FastifyInstance } from 'fastify';

/** The format of every error answer. */
export interface ErrorBody {
  error: { code: string; message: string };
}

export function errorBody(code: string, message: string): ErrorBody {
  return { error: { code, message } };
}

export function registerErrorAnswers(app: FastifyInstance): void {
  app.setNotFoundHandler((request, reply) =>
    reply.code(404).send(errorBody('not_found', `${request.method} ${request.url} does not exist`)),
  );

  app.setErrorHandler<FastifyError>((error, request, reply) => {
    const status = error.statusCode ?? 500;
    if (status >= 400 && status < 500) {
      return reply.code(status).send(errorBody('invalid_request', error.message));
    }
    // The caller does not see internal details, the log does.
    request.log.error({ err: error }, 'request failed');
    return reply.code(500).send(errorBody('internal_error', 'The request failed unexpectedly'));
  });
}
