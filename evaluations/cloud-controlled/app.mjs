// Disposable localhost-only application, not a customer or production service.
import http from 'node:http';
import { pathToFileURL } from 'node:url';

export function checkout() {
  return 'Fast checkout';
}

export async function start({ port, revision }) {
  const server = http.createServer((_req, res) => {
    res.writeHead(200, { 'content-type': 'application/json', 'cache-control': 'no-store' });
    res.end(JSON.stringify({ checkout: checkout(), revision }));
  });
  await new Promise(resolve => server.listen(port, '127.0.0.1', resolve));
  return server;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const server = await start({ port: Number(process.env.PORT),
    revision: process.env.DEPLOYED_REVISION });
  for (const signal of ['SIGTERM', 'SIGINT']) process.once(signal, () => server.close(() => process.exit(0)));
}
