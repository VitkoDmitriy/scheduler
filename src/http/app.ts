import Fastify, { type FastifyBaseLogger, type FastifyInstance } from 'fastify';
import { answerError, errorBody, registerErrorAnswers, RequestError } from './errors.ts';
import { keepRawBodies } from './raw-body.ts';
import { registerScheduleRoutes, type ScheduleServices } from './schedule-routes.ts';

export interface AppOptions extends ScheduleServices {
  /** False until the service has prepared its database. Nothing is answered from it before. */
  isReady: () => boolean;
  isDatabaseReachable: () => Promise<boolean>;
  logger?: FastifyBaseLogger;
}

export function createApp(options: AppOptions): FastifyInstance {
  const { isReady, isDatabaseReachable, logger } = options;
  const app: FastifyInstance = Fastify({
    ...(logger && { loggerInstance: logger }),
    frameworkErrors: (error, request, reply) => void answerError(error, request, reply),
  });
  registerErrorAnswers(app);

  app.get('/healthz', async (_request, reply) => {
    if (!(await isDatabaseReachable())) {
      return reply
        .code(503)
        .send(errorBody('database_unavailable', 'The database cannot be reached'));
    }
    if (!isReady()) return reply.code(503).send(errorBody('starting', NOT_READY));
    return { status: 'ok' };
  });

  app.register(async (routes) => {
    keepRawBodies(routes);
    routes.addHook('onRequest', async () => {
      if (!isReady()) throw new RequestError(503, 'starting', NOT_READY);
    });
    registerScheduleRoutes(routes, options);
  });

  return app;
}

const NOT_READY = 'The service is still starting';
