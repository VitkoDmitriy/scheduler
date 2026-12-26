import type { IncomingMessage } from 'node:http';
import { isIPv4 } from 'node:net';
import { RequestError } from './errors.ts';

/** The last one is the name of the service in Compose. */
const NAMES = ['localhost', 'host.docker.internal', 'scheduler'];

/**
 * Why a request is refused that a website of somebody else can have sent, through a browser on this
 * machine. With DNS rebinding, a name of that website leads to this service. That needs a name, so
 * every IP address is fine (Q11-R1). This is no authentication: other programs send what they like.
 */
export function findForeign(request: IncomingMessage): RequestError | undefined {
  // Several headers of the same name are kept apart only here.
  const { host: hosts = [], origin: origins = [] } = request.headersDistinct;
  const host = hosts.length === 1 ? readHost(hosts[0]) : undefined;
  if (!host) return new RequestError(400, 'invalid_request', 'The Host header cannot be read');
  const { hostname } = host;
  if (!hostname.startsWith('[') && !isIPv4(hostname) && !NAMES.includes(hostname)) {
    const allowed = `an IP address or one of these names: ${NAMES.join(', ')}`;
    return new RequestError(403, 'host_not_allowed', `The Host header must be ${allowed}`);
  }

  if (origins.length === 0) return undefined;
  if (origins.length === 1 && origins[0] === 'null') return originNotAllowed();
  // The rest is read like a Host, so that nothing can follow it.
  const [, scheme, rest] = /^([a-z][a-z\d+.-]*):\/\/(.+)$/i.exec(origins[0] ?? '') ?? [];
  const origin = origins.length === 1 ? readHost(rest) : undefined;
  if (!origin) return new RequestError(400, 'invalid_request', 'The Origin header cannot be read');
  const isSame = scheme?.toLowerCase() === 'http' && origin.host === host.host;
  return isSame ? undefined : originNotAllowed();
}

function originNotAllowed(): RequestError {
  const message = 'The Origin header must be http:// and the Host header of the same request';
  return new RequestError(403, 'origin_not_allowed', message);
}

/** A name or an address, with or without a port, and nothing else. Port 80 is left out. */
function readHost(text = ''): URL | undefined {
  const [, name] = /^(\[[\da-f:.]+\]|[^:[\]]+)(?::\d+)?$/i.exec(text) ?? [];
  const url = name === undefined ? null : URL.parse(`http://${text}`);
  // It also reads a user, a path, and other ways to write an address or a letter.
  const isExact = url?.hostname === name?.toLowerCase() || name?.startsWith('[');
  return url && isExact ? url : undefined;
}
