import test from 'node:test';
import assert from 'node:assert/strict';
import { checkoutPage, pricingPage, paymentStatus } from '../checkout.js';

// Explicit opt-in: never substitute a fake response for a live integration.
// Use only an isolated test environment and its public SDK key. No admin keys.
const environment = process.env.FLAGSMITH_DEMO_ENVIRONMENT_KEY;
const api = process.env.FLAGSMITH_DEMO_API_URL;
const configured = Boolean(environment && api);

test('live SDK demo integration', { skip: !environment && !api ? 'Set both live demo environment variables' : false }, async () => {
  assert.ok(configured, 'Set both FLAGSMITH_DEMO_ENVIRONMENT_KEY and FLAGSMITH_DEMO_API_URL');
  let address;
  try {
    address = new URL(api);
  } catch {
    assert.fail('FLAGSMITH_DEMO_API_URL must be a valid URL');
  }
  assert.ok(['http:', 'https:'].includes(address.protocol), 'API URL must use HTTP or HTTPS');
  assert.ok(!address.username && !address.password && !address.search && !address.hash, 'API URL must not contain credentials, query parameters, or fragments');

  // The default web bundle uses XMLHttpRequest; Node needs the SDK's
  // isomorphic entry point with Node's native fetch implementation.
  const { createFlagsmithInstance } = await import('@flagsmith/flagsmith/isomorphic');
  const flagsmith = createFlagsmithInstance();
  try {
    await flagsmith.init({ environmentID: environment, api, fetch: globalThis.fetch });
  } catch {
    assert.fail('SDK initialization failed; check the isolated instance and SDK key');
  }
  const all = flagsmith.getAllFlags();
  for (const name of ['new_checkout', 'targeted_pricing', 'payments_enabled']) {
    assert.ok(Object.hasOwn(all ?? {}, name), `SDK response missing expected demo flag ${name}`);
    assert.equal(typeof all[name]?.enabled, 'boolean', `SDK response for ${name} has no boolean enabled state`);
    assert.equal(flagsmith.hasFeature(name), all[name].enabled, `${name} did not match the SDK response`);
  }
  assert.equal(checkoutPage(flagsmith), all.new_checkout.enabled ? 'Fast checkout' : 'Classic checkout');
  assert.equal(pricingPage(flagsmith), all.targeted_pricing.enabled ? 'Experimental pricing' : 'Standard pricing');
  assert.equal(paymentStatus(flagsmith), all.payments_enabled.enabled ? 'Payments available' : 'Payments temporarily unavailable');
});
