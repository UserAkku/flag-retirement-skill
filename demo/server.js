import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';

// Bind only to localhost. The demo server never receives a management token.
const files = new Map([
  ['/', ['index.html', 'text/html; charset=utf-8']],
  ['/browser.js', ['browser.js', 'text/javascript; charset=utf-8']],
  ['/checkout.js', ['checkout.js', 'text/javascript; charset=utf-8']],
  ['/flagsmith.js', ['node_modules/@flagsmith/flagsmith/index.js', 'text/javascript; charset=utf-8']],
]);

const port = Number(process.env.PORT || 4173);
if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('Invalid PORT');

createServer(async (request, response) => {
  let pathname;
  try {
    pathname = new URL(request.url, 'http://localhost').pathname;
  } catch {
    response.writeHead(400).end('Bad request');
    return;
  }
  const entry = files.get(pathname);
  if (!entry) {
    response.writeHead(404).end('Not found');
    return;
  }
  try {
    const bytes = await readFile(new URL(entry[0], import.meta.url));
    response.writeHead(200, { 'content-type': entry[1], 'cache-control': 'no-store' }).end(bytes);
  } catch (error) {
    response.writeHead(500).end('File unavailable. Run npm install in demo first.');
  }
}).listen(port, '127.0.0.1', () => console.log(`Demo: http://127.0.0.1:${port}`));
