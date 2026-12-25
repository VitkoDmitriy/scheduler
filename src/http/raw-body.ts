import type { FastifyInstance, FastifyRequest } from 'fastify';
import { RequestError } from './errors.ts';

const bodies = new WeakMap<FastifyRequest, Buffer>();

/** Reads JSON like the framework does, but keeps the bytes. */
export function keepRawBodies(app: FastifyInstance): void {
  const parseJson = app.getDefaultJsonParser('error', 'error');
  app.removeContentTypeParser('application/json');
  app.addContentTypeParser<Buffer>(
    'application/json',
    { parseAs: 'buffer' },
    (request, body, done) => {
      bodies.set(request, body);
      let content: string;
      try {
        content = new TextDecoder('utf-8', { fatal: true }).decode(body);
      } catch {
        done(new RequestError(400, 'invalid_request', 'The body is not valid UTF-8'));
        return;
      }
      void parseJson(request, content, done);
    },
  );
}

/** The bytes of the body as they arrived. */
export function rawBody(request: FastifyRequest): Buffer {
  return bodies.get(request) ?? Buffer.alloc(0);
}
