# Controlled Cloud lifecycle sandbox

A disposable localhost-only test application for a reviewer-applied skill run.
Not production, not a separately invoked autonomous coding agent, and not the
synthetic CLI fixture. Actual management and SDK reads use Flagsmith Cloud.

The declared application inventory is two Node HTTP processes running this exact
source, one per Development and Production test environment. Both bind only to
127.0.0.1. A separate temporary verification harness also reads the target during
pre-cleanup verification and must stop before any archive decision. This is a
constructed test scope, not discovery of every client on the internet. The test
trusts its local operator and the free disposable Cloud account. Snapshots are
not atomic and do not lock out future changes.

Target: project 57029, feature 308864 (`checkout_release_demo`). No real customer
flags or data. SDK keys and management credentials stay outside Git. The pinned
SDK is installed with `npm ci --prefix demo` at repository root.

Run offline checks: `node --test evaluations/cloud-controlled/app.test.mjs`.
To run the pre-cleanup app, provide a test SDK key privately in
`SANDBOX_ENVIRONMENT`, a localhost `PORT`, and a verified Git commit in
`DEPLOYED_REVISION`, then run `node evaluations/cloud-controlled/app.mjs`.

Before cleanup, true gives Fast checkout; false, missing flags and SDK init
failure give Classic checkout. Evaluation analytics are explicitly skipped and
SDK analytics/cache/logging are disabled in this narrow application. Retaining
Fast unconditionally would change those fallback paths and remove flag-based
rollback. That choice requires the user's exact Cloud-plan approval. No cleanup
or archive is authorized by this README.

A future merge and immutable local release process can demonstrate a real test
deployment to these two local processes. It must not be described as a public,
customer or production deployment. Archive remains its own later approval step.
