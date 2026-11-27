# Real CLI forward-test: incomplete evidence stops cleanup

**27 November 2026.** A contributor familiar with the skill exercised it against a disposable, self-hosted local Flagsmith instance and an isolated copy of the demo. This is a limited forward-test, not an independent model evaluation, a production-readiness guarantee, or a complete end-to-end retirement.

## Request and scope

Test request: retire `new_checkout` and keep the fast checkout. The application was copied under `/private/tmp` without its dependency directory, then committed to a disposable Git repository (fixture revision `9917e4a`). A temporary diagnostic script was untracked; no application source was changed. CLI credentials stayed in a separate restricted temporary file and are omitted from this record. The test instance and credentials were created independently for the hackathon exercise.

## Observations

- `flagsmith --version` returned `v2.0.0`.
- Using the configured local project/environment, `flagsmith feature get new_checkout --json` and `flagsmith flag get new_checkout --json` succeeded. Both responses reported enabled `true`. The latter reported integer counts of zero for `identity_overrides` and `segment_overrides`. These are observations of the returned response, not proof that all identity rules, dependencies or other environments have been exhaustively enumerated.
- `flagsmith environment list --json` returned one item in the available response. We did not independently establish complete pagination, permissions, or whether the declared critical-environment inventory is complete.
- A scoped exact-key search in the fixture's `checkout.js`, `test/` and `browser.js` found one direct call in the app and two test references. Dependency/generated paths and other repositories were outside that search; the search is not an assertion of global absence.
- `npm test` passed all four existing tests. Those tests use a fake client, so they establish only local fixture behavior, not live configuration or deployment behavior.

## Decision and limitations

**Needs investigation; no edit or archive.** The request gave the desired branch, but the flag's temporary purpose, complete consumer and critical-environment scope, dependency state, experiment state, scheduled/pending changes, and verification of relevant coverage were not established. No plan approval was fabricated. The contributor stopped before editing the application; no PR, merge, deployment or archive was attempted. CLI results were read-only. Credentials and raw responses were not included in this report.

This establishes that a real CLI can read the selected test flag and that this exercise stopped on incomplete evidence. It does **not** show the skill successfully completing cleanup, verify that the returned override counts are complete, prove autonomous agent compliance, or measure tokens. Future work must test the supported happy path and unsafe examples on a real disposable instance with independently gathered, complete evidence, and perform an independent agent run.
