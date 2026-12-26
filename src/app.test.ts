import assert from 'node:assert/strict';
import { once } from 'node:events';
import { createServer } from 'node:http';
import type { AddressInfo } from 'node:net';
import { test } from 'node:test';
import { handler } from './app.ts';

test('HTTP routes return health, service identity, and not found', async t => {
  const server = createServer(handler);
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  t.after(
    () =>
      new Promise<void>((resolve, reject) =>
        server.close(error => (error ? reject(error) : resolve())),
      ),
  );
  const base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  const health = await fetch(`${base}/healthz`);
  assert.equal(health.status, 200);
  assert.equal(await health.text(), 'ok\n');
  const root = await fetch(base);
  assert.equal(root.status, 200);
  assert.deepEqual(await root.json(), { service: '__APP_NAME__' });
  const missing = await fetch(`${base}/missing`);
  assert.equal(missing.status, 404);
});
