// Disposable localhost-only application, not a customer or production service.
import http from 'node:http';
import { pathToFileURL } from 'node:url';

export function checkout(client) {
  if (client.hasFeature('checkout_release_demo', { skipAnalytics: true })) {
    return 'Fast checkout';
  }
  return 'Classic checkout';
}

export async function start({ environment, port, revision, sdkFactory }) {
  const sdk = sdkFactory();
  let initialized = false;
  try {
    await sdk.init({ environmentID: environment,
      api: 'https://edge.api.flagsmith.com/api/v1/', fetch: globalThis.fetch,
      enableAnalytics: false, cacheFlags: false, enableLogs: false });
    initialized = true;
  } catch { /* Deliberate pre-cleanup fallback: Classic checkout. */ }
  const client = initialized ? sdk : { hasFeature: () => false };
  const server = http.createServer((_req, res) => {
    res.writeHead(200, { 'content-type': 'application/json', 'cache-control': 'no-store' });
    res.end(JSON.stringify({ checkout: checkout(client), initialized, revision }));
  });
  await new Promise(resolve => server.listen(port, '127.0.0.1', resolve));
  return server;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const { createFlagsmithInstance } = await import('../../demo/node_modules/@flagsmith/flagsmith/isomorphic.mjs');
  const server = await start({ environment: process.env.SANDBOX_ENVIRONMENT,
    port: Number(process.env.PORT), revision: process.env.DEPLOYED_REVISION,
    sdkFactory: createFlagsmithInstance });
  for (const signal of ['SIGTERM', 'SIGINT']) process.once(signal, () => server.close(() => process.exit(0)));
}
