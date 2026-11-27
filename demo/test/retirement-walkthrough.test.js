import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFile, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

// This is an explicit, fixture-specific demonstration of a developer's edit,
// not a general codemod and not evidence that an agent performed the work.
const originalBranch = `  if (flagsmith.hasFeature('new_checkout')) {
    return 'Fast checkout';
  }
  return 'Classic checkout';`;

function client(values, seen) {
  return {
    hasFeature(key) {
      seen.push(key);
      assert.ok(Object.hasOwn(values, key), `Unexpected evaluation of ${key}`);
      return values[key];
    },
  };
}

for (const scenario of [
  { name: 'enabled', input: true, output: 'Fast checkout', replacement: "  return 'Fast checkout';" },
  { name: 'disabled', input: false, output: 'Classic checkout', replacement: "  return 'Classic checkout';" },
]) {
  test(`fixture cleanup preserves the selected ${scenario.name} behavior`, async () => {
    const dir = await mkdtemp(join(tmpdir(), 'flag-retirement-'));
    try {
      const source = join(dir, 'checkout.mjs');
      await copyFile(new URL('../checkout.js', import.meta.url), source);
      const before = await import(pathToFileURL(source).href);
      const inputFlags = { new_checkout: scenario.input, targeted_pricing: false, payments_enabled: true };
      const beforeCalls = [];
      assert.deepEqual([
        before.checkoutPage(client(inputFlags, beforeCalls)),
        before.pricingPage(client(inputFlags, beforeCalls)),
        before.paymentStatus(client(inputFlags, beforeCalls)),
      ], [scenario.output, 'Standard pricing', 'Payments available']);
      assert.deepEqual(beforeCalls, ['new_checkout', 'targeted_pricing', 'payments_enabled']);

      const text = await readFile(source, 'utf8');
      assert.equal(text.split(originalBranch).length, 2, 'fixture must have exactly one known direct branch');
      const edited = text.replace(originalBranch, scenario.replacement);
      await writeFile(source, edited);
      const after = await import(`${pathToFileURL(source).href}?edited`);
      const afterCalls = [];
      assert.deepEqual([
        after.checkoutPage(client(inputFlags, afterCalls)),
        after.pricingPage(client(inputFlags, afterCalls)),
        after.paymentStatus(client(inputFlags, afterCalls)),
      ], [scenario.output, 'Standard pricing', 'Payments available']);
      assert.deepEqual(afterCalls, ['targeted_pricing', 'payments_enabled']);

      // Unrelated paths remain functional in their opposite states too.
      const alternate = client({ targeted_pricing: true, payments_enabled: false }, []);
      assert.equal(after.pricingPage(alternate), 'Experimental pricing');
      assert.equal(after.paymentStatus(alternate), 'Payments temporarily unavailable');
    } finally {
      await rm(dir, { recursive: true, force: true });
    }
  });
}
