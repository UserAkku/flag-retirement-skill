import test from "node:test";
import assert from "node:assert/strict";
import {checkoutPage, pricingPage, paymentStatus} from "../checkout.js";
const client = states => ({hasFeature: key => states[key] === true});
test("retained true checkout", () => assert.equal(checkoutPage(client({new_checkout:true})), "Fast checkout"));
test("unrelated targeting remains available", () => { assert.equal(pricingPage(client({targeted_pricing:true})), "Experimental pricing"); assert.equal(pricingPage(client({targeted_pricing:false})), "Standard pricing"); });
test("unrelated kill switch remains available", () => { assert.equal(paymentStatus(client({payments_enabled:true})), "Payments available"); assert.equal(paymentStatus(client({payments_enabled:false})), "Payments temporarily unavailable"); });
