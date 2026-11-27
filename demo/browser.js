import { checkoutPage, paymentStatus, pricingPage } from './checkout.js';

const form = document.querySelector('#settings');
const status = document.querySelector('#status');
const result = document.querySelector('#result');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  result.replaceChildren();
  status.textContent = 'Connecting...';
  if (!window.flagsmith) {
    status.textContent = 'The SDK did not load; install demo dependencies and reload.';
    return;
  }
  const data = new FormData(form);
  try {
    const identity = String(data.get('identity')).trim();
    await window.flagsmith.init({
      environmentID: String(data.get('environment')),
      api: String(data.get('api')),
      ...(identity ? { identity } : {}),
    });
    // A missing flag is not evidence that cleanup is safe. This page is only
    // a behavioral demo; the skill must inspect management configuration.
    for (const text of [checkoutPage(window.flagsmith), pricingPage(window.flagsmith), paymentStatus(window.flagsmith)]) {
      const item = document.createElement('li');
      item.textContent = text;
      result.append(item);
    }
    status.textContent = 'SDK initialized. Values reflect the SDK context, not every user or environment.';
  } catch (error) {
    status.textContent = 'Could not initialize Flagsmith. Check the test instance, key, and URL.';
  }
});
