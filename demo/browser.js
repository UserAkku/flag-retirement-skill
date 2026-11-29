import { checkoutPage, paymentStatus, pricingPage } from './checkout.js';

const form = document.querySelector('#settings');
const status = document.querySelector('#status');
const result = document.querySelector('#result');
const connect = form.querySelector('button');
let connecting = false;

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (connecting) return;
  connecting = true;
  connect.disabled = true;
  result.replaceChildren();
  status.textContent = 'Connecting...';
  if (!window.index?.createFlagsmithInstance) {
    status.textContent = 'The SDK did not load; install demo dependencies and reload.';
    connecting = false;
    connect.disabled = false;
    return;
  }
  const data = new FormData(form);
  try {
    const identity = String(data.get('identity')).trim();
    // A fresh instance prevents a prior identity/environment leaking into the
    // next connection. Omitting identity on the singleton does not log out.
    const flagsmith = window.index.createFlagsmithInstance();
    await flagsmith.init({
      environmentID: String(data.get('environment')),
      api: String(data.get('api')),
      ...(identity ? { identity } : {}),
    });
    // A missing flag is not evidence that cleanup is safe. This page is only
    // a behavioral demo; the skill must inspect management configuration.
    for (const text of [checkoutPage(flagsmith), pricingPage(flagsmith), paymentStatus(flagsmith)]) {
      const item = document.createElement('li');
      item.textContent = text;
      result.append(item);
    }
    status.textContent = 'SDK initialized. Values reflect the SDK context, not every user or environment.';
  } catch (error) {
    status.textContent = 'Could not initialize Flagsmith. Check the test instance, key, and URL.';
  } finally {
    connecting = false;
    connect.disabled = false;
  }
});
