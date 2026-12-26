import type { IncomingMessage, ServerResponse } from 'node:http';

export function handler(
  request: IncomingMessage,
  response: ServerResponse,
): void {
  if (request.method === 'GET' && request.url === '/healthz') {
    response.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8' });
    response.end('ok\n');
  } else if (request.method === 'GET' && request.url === '/') {
    response.writeHead(200, { 'Content-Type': 'application/json' });
    response.end(JSON.stringify({ service: '__APP_NAME__' }) + '\n');
  } else {
    response.writeHead(404);
    response.end('not found\n');
  }
}
