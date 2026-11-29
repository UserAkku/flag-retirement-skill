import test from 'node:test';
import assert from 'node:assert/strict';
import { checkout, start } from './app.mjs';

test('enabled direct flag retains Fast checkout and disables evaluation analytics', () => {
  let calls = 0;
  assert.equal(checkout({ hasFeature(name, opts) {
    calls++; assert.equal(name, 'checkout_release_demo');
    assert.equal(opts.skipAnalytics, true); return true;
  } }), 'Fast checkout');
  assert.equal(calls, 1);
});
test('disabled or missing flag has Classic fallback before cleanup', () => {
  assert.equal(checkout({ hasFeature: () => false }), 'Classic checkout');
});
test('initialization failure gives Classic fallback, local HTTP process stays available', async () => {
  const server = await start({ environment: 'fake-unit-test-only', port: 0, revision: 'unit-test',
    sdkFactory: () => ({ init: async () => { throw new Error('offline'); } }) });
  try {
    const response = await fetch(`http://127.0.0.1:${server.address().port}/`);
    assert.deepEqual(await response.json(), { checkout: 'Classic checkout', initialized: false, revision: 'unit-test' });
  } finally { await new Promise(resolve => server.close(resolve)); }
});
