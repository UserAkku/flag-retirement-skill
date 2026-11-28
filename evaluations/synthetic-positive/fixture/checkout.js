// These direct boolean evaluations are intentionally kept for the retirement
// workflow. Do not use the age or default state alone to select a branch.
export function checkoutPage(flagsmith) {
  if (flagsmith.hasFeature('new_checkout')) {
    return 'Fast checkout';
  }
  return 'Classic checkout';
}

// A separate example where a segment or identity override could yield a
// different result from the environment default. Local code alone cannot
// establish whether such targeting exists on the Flagsmith server.
export function pricingPage(flagsmith) {
  if (flagsmith.hasFeature('targeted_pricing')) {
    return 'Experimental pricing';
  }
  return 'Standard pricing';
}

// This intentionally long-lived operational flag is not a cleanup candidate.
export function paymentStatus(flagsmith) {
  if (flagsmith.hasFeature('payments_enabled')) {
    return 'Payments available';
  }
  return 'Payments temporarily unavailable';
}
