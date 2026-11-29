import test from 'node:test';
import assert from 'node:assert/strict';
import { checkout, start } from './app.mjs';

test('retired checkout returns Fast without evaluating the old flag', () => {
  const unusableSdk = new Proxy({}, { get() { throw new Error('SDK must not be consulted'); } });
  assert.equal(checkout(unusableSdk), 'Fast checkout');
  assert.equal(checkout(), 'Fast checkout');
});
test('disabled or missing old flag cannot restore Classic after approved cleanup', () => {
  assert.equal(checkout({ hasFeature: () => false }), 'Fast checkout');
});
test('HTTP app starts without SDK, credentials or network initialization', async () => {
  const server = await start({ port: 0, revision: 'unit-test',
    sdkFactory: () => { throw new Error('SDK must not be initialized'); } });
  try {
    const response = await fetch(`http://127.0.0.1:${server.address().port}/`);
    assert.deepEqual(await response.json(), { checkout: 'Fast checkout', revision: 'unit-test' });
  } finally { await new Promise(resolve => server.close(resolve)); }
});
