# Controlled Cloud lifecycle sandbox

A disposable localhost-only test application for a reviewer-applied skill run.
Actual management/SDK baseline reads used Flagsmith Cloud, not a fake CLI.
It is not a separately invoked autonomous coding agent or production service.

## Current state

The approved cleanup is merged in [PR 1](https://github.com/UserAkku/flag-retirement-skill/pull/1),
merge revision 9cfb1b0249c545549a28749acfac2ca2ae4e1bbf. Checkout now always
returns Fast. The flag evaluation and unused SDK initialization are gone.
Disabled/missing/offline cases no longer return Classic, and flag-based rollback
is intentionally removed under the owner's delegated disposable-demo decision.
Archive remains a separate pending decision. No permanent delete.

The declared consumer inventory is two Node HTTP processes running this exact
source, labeled Development and Production for the two test environments. Both
bind only to 127.0.0.1. Before cleanup they initialized the real SDK; after cleanup
they require no credentials or SDK/network access. A temporary verifier queries
local HTTP only and is not another Flagsmith consumer. Both processes were
verified on the exact merge revision, then stopped. This is a real local test
release, not public hosting or a customer deployment.

## Reproduce current code

Run `node --test evaluations/cloud-controlled/app.test.mjs` from repository root.
All three checks use offline test doubles only; they do not substitute for the
separately observed real baseline and release checks.

Set a localhost PORT and the actually checked-out Git commit in
DEPLOYED_REVISION, then run `node evaluations/cloud-controlled/app.mjs`.
The HTTP JSON includes the release revision. A label alone is not proof: our
release check also verified the clean Git checkout and source hash.

To inspect the real SDK baseline, check out 1fa1950dcd8f87af5b814b6241ff838a4a0459ea
separately, run `npm ci --prefix demo`, and follow that revision's instructions
with disposable credentials outside Git. Do not restart the retired consumer
while assessing archive readiness.

## Boundary

Target: disposable project 57029, feature 308864, checkout_release_demo.
This constructed test trusts its operator and Cloud service. Source/configuration
snapshots are not atomic locks. No API was claimed to discover every internet
consumer. No absent analytics was interpreted as no usage. Detailed observations,
failures, review gates and limitations are in [Cloud evaluation](../../docs/cloud-evaluation.md).


Separate project-wide archive was completed and API-readback verified at
14:50 IST on 29 November after fresh gates and the owner's decision delegation.
No permanent deletion. This remains a reviewer-applied controlled Cloud run,
not an independently invoked autonomous live-agent positive or production
rollout. See the latest section of ../../docs/cloud-evaluation.md.
