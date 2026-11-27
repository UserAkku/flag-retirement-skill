import test from 'node:test';
import assert from 'node:assert/strict';
import { checkoutPage, pricingPage, paymentStatus } from '../checkout.js';

// Unit tests use a small test double, not a live Flagsmith instance.
function client(values) {
  return {
    hasFeature(name) {
      assert.ok(Object.hasOwn(values, name), `unexpected flag: ${name}`);
      return values[name];
    },
  };
}

test('checkout renders the enabled experience', () => {
  assert.equal(checkoutPage(client({ new_checkout: true })), 'Fast checkout');
});

test('checkout renders the disabled experience', () => {
  assert.equal(checkoutPage(client({ new_checkout: false })), 'Classic checkout');
});

test('targeted pricing can differ between users', () => {
  assert.equal(pricingPage(client({ targeted_pricing: true })), 'Experimental pricing');
  assert.equal(pricingPage(client({ targeted_pricing: false })), 'Standard pricing');
});

test('payments kill switch must retain both operational states', () => {
  assert.equal(paymentStatus(client({ payments_enabled: true })), 'Payments available');
  assert.equal(paymentStatus(client({ payments_enabled: false })), 'Payments temporarily unavailable');
});
