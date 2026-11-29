import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFile } from 'node:fs/promises';
import { checkoutPage, pricingPage, paymentStatus } from '../checkout.js';
const source = (await readFile(new URL('../browser.js', import.meta.url), 'utf8')).replace(/^import .*;\n/, '');
function harness(factory) {
  let submit;
  const button = { disabled: false };
  const fields = { identity: '', environment: 'test-key', api: 'https://example.invalid/' };
  const form = { addEventListener: (_, fn) => { submit = fn; }, querySelector: () => button };
  const status = { textContent: '' };
  const result = { children: [], replaceChildren() { this.children = []; }, append(x) { this.children.push(x); } };
  const document = { querySelector: x => ({ '#settings': form, '#status': status, '#result': result })[x], createElement: () => ({ textContent: '' }) };
  vm.runInNewContext(source, { document, window: { index: { createFlagsmithInstance: factory } }, FormData: class { get(k) { return fields[k]; } }, checkoutPage, pricingPage, paymentStatus });
  return { fields, button, status, result, submit: () => submit({ preventDefault() {} }) };
}
test('browser connections isolate anonymous, identity and changed environment contexts', async () => {
  const clients = [];
  const h = harness(() => { const c = { async init(o) { this.options = o; }, hasFeature(k) { return k === 'payments_enabled' || (k === 'targeted_pricing' && !this.options.identity); } }; clients.push(c); return c; });
  await h.submit(); assert.equal(h.result.children[1].textContent, 'Experimental pricing');
  h.fields.identity = 'synthetic-user'; await h.submit(); assert.equal(h.result.children[1].textContent, 'Standard pricing');
  h.fields.identity = ''; h.fields.environment = 'other-key'; await h.submit();
  assert.equal(h.result.children[1].textContent, 'Experimental pricing');
  assert.equal(clients.length, 3); assert.notEqual(clients[0], clients[1]);
  assert.equal(clients[2].options.environmentID, 'other-key'); assert.equal('identity' in clients[2].options, false);
  assert.equal(h.button.disabled, false);
});
test('browser rejects overlapping submissions and recovers from failed initialization', async () => {
  let reject, calls = 0;
  const h = harness(() => ({ init() { calls++; return new Promise((_, r) => { reject = r; }); } }));
  const first = h.submit(); assert.equal(h.button.disabled, true); await h.submit(); assert.equal(calls, 1);
  reject(new Error('private remote error')); await first;
  assert.match(h.status.textContent, /^Could not initialize/); assert.equal(h.button.disabled, false); assert.deepEqual(h.result.children, []);
  assert.doesNotMatch(h.status.textContent, /private remote/);
});
