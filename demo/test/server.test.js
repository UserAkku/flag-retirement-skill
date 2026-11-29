import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createServer, createConnection } from 'node:net';
import { once } from 'node:events';
test('malformed request does not crash server or expose non-allowlisted files', async () => {
  const probe = createServer(); probe.listen(0, '127.0.0.1'); await once(probe, 'listening'); const port = probe.address().port; await new Promise(r => probe.close(r));
  const child = spawn(process.execPath, ['server.js'], { cwd: new URL('../', import.meta.url), env: { ...process.env, PORT: String(port) }, stdio: ['ignore', 'pipe', 'pipe'] });
  try {
    await Promise.race([once(child.stdout, 'data'), once(child, 'exit').then(() => { throw Error('server exited before ready'); })]);
    const response = await new Promise((resolve, reject) => { const socket = createConnection({ port, host: '127.0.0.1' }); let body = ''; socket.on('connect', () => socket.write('GET //[invalid HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n')); socket.on('data', d => { body += d; }); socket.on('end', () => resolve(body)); socket.on('error', reject); });
    assert.match(response, /^HTTP\/1.1 400/);
    assert.equal((await fetch(`http://127.0.0.1:${port}/`)).status, 200);
    assert.equal((await fetch(`http://127.0.0.1:${port}/package.json`)).status, 404);
    assert.equal(child.exitCode, null);
  } finally { child.kill(); await once(child, 'exit'); }
});
