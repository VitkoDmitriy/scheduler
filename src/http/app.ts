import Fastify, { type FastifyBaseLogger, type FastifyInstance } from 'fastify';
import {
  answerError,
  errorBody,
  OWNERSHIP_UNCERTAIN,
  registerErrorAnswers,
  RequestError,
  type ErrorCode,
} from './errors.ts';
import type { Counters } from '../counters.ts';
import { renderMetrics } from './metrics.ts';
import { findForeign } from './origin.ts';
import { keepRawBodies } from './raw-body.ts';
import { registerScheduleRoutes, type ScheduleServices } from './schedule-routes.ts';

export interface AppOptions extends ScheduleServices {
  /** What the service waits for before it is ready. Until then nothing else is answered. */
  findStartObstacle: () => { code: ErrorCode; message: string } | undefined;
  isOwnershipCertain: () => boolean;
  /** Then changes are refused, and everything else is still answered. */
  isStopping: () => boolean;
  counters: Counters;
  isDatabaseReachable: () => Promise<boolean>;
  logger?: FastifyBaseLogger;
}

export function createApp(options: AppOptions): FastifyInstance {
  const { findStartObstacle, isOwnershipCertain, isStopping, isDatabaseReachable, logger } =
    options;
  const app: FastifyInstance = Fastify({
    ...(logger && { loggerInstance: logger }),
    // What is refused during a stop is decided here, and answered like every other error.
    return503OnClosing: false,
    // An address that cannot be read never reaches a hook.
    frameworkErrors: (error, request, reply) =>
      void answerError(findForeign(request.raw) ?? findStartRefusal() ?? error, request, reply),
  });
  registerErrorAnswers(app);

  const findStartRefusal = () => {
    const obstacle = findStartObstacle();
    return obstacle && new RequestError(503, obstacle.code, obstacle.message);
  };
  const refuseBeforeStart = () => {
    const refusal = findStartRefusal();
    if (refusal) throw refusal;
  };
  // The first hook, so it comes before everything else, for every path.
  app.addHook('onRequest', async ({ raw, is404 }) => {
    const refusal = findForeign(raw);
    if (refusal) throw refusal;
    if (is404) refuseBeforeStart();
  });

  // Otherwise a client that keeps its connection open would hold up the stop.
  app.addHook('onSend', async (_request, reply) => {
    if (isStopping()) reply.header('connection', 'close');
  });

  app.get('/healthz', async (_request, reply) => {
    if (isStopping()) return reply.code(503).send(errorBody('stopping', STOPPING));
    const obstacle = findStartObstacle();
    if (obstacle) return reply.code(503).send(errorBody(obstacle.code, obstacle.message));
    if (!(await isDatabaseReachable())) {
      return reply
        .code(503)
        .send(errorBody('database_unavailable', 'The database cannot be reached'));
    }
    // The signal can have come while the database was asked.
    if (isStopping()) return reply.code(503).send(errorBody('stopping', STOPPING));
    if (!isOwnershipCertain()) {
      return reply.code(503).send(errorBody('ownership_uncertain', OWNERSHIP_UNCERTAIN));
    }
    return { status: 'ok' };
  });

  app.get('/metrics', async (_request, reply) => {
    refuseBeforeStart();
    const { engine, counters } = options;
    const now = new Date();
    const waiting = await engine.describeWaiting(now);
    const text = renderMetrics({ counters, places: engine.describePlaces(), waiting, now });
    return reply.type('text/plain; version=0.0.4; charset=utf-8').send(text);
  });

  app.register(async (routes) => {
    keepRawBodies(routes);
    routes.addHook('onRequest', async ({ method }) => {
      refuseBeforeStart();
      if (isStopping() && method !== 'GET' && method !== 'HEAD') {
        throw new RequestError(503, 'stopping', STOPPING);
      }
    });
    registerScheduleRoutes(routes, options);
  });

  return app;
}

const STOPPING = 'The service is stopping. Nothing is started or changed any more';
