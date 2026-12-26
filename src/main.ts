import { createServer } from 'node:http';
import { handler } from './app.ts';

const server = createServer(handler);
server.listen(Number(process.env.PORT ?? '8080'), '0.0.0.0');
for (const signal of ['SIGINT', 'SIGTERM'] as const) {
  process.on(signal, () => {
    server.close(error => {
      if (error) {
        console.error(error.message);
        process.exitCode = 1;
      }
    });
  });
}
