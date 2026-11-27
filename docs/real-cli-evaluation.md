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

## Follow-up: read-only API investigation

The local API explorer at `/api/v1/docs/` points to its own `/api/v1/swagger.json`. Using the same CLI and scoped local credentials, these documented GET endpoints responded successfully for the one configured environment and selected flag:

| Schema path | Observed response | What it can and cannot establish |
| --- | --- | --- |
| `/api/v1/environments/{environment_api_key}/features/{feature_id}/dependencies/` | `results: []` | The schema describes **live** dependency edges and includes both `feature` and `prerequisite` fields. The empty result is specific to this flag and environment; the test did not create a known dependency to validate inbound/outbound coverage. Pending dependency changes remain unknown. |
| `/api/v1/environments/{environment_api_key}/experiments/` | `count: 0`, empty results, `next: null` | The API schema defines a paginated list, including feature IDs and statuses; inspect **all pages and statuses** for the target. This environment returned no experiments. Completeness still depends on actual permissions, environment coverage and feature state. |
| `/api/v1/environments/{environment_pk}/features/{feature_pk}/versions/` | `count: 0`, empty results, `next: null` | The schema exposes `published`, `live_from` and `is_live` on versions, but this environment reports feature versioning disabled. An empty list is **not** proof that all scheduled or pending changes are absent; coverage across versions, editions and other change mechanisms has not been validated. |

The CLI `api` command made GET requests using its existing authentication; no keys or raw response payloads were printed here. The API explorer is version-specific, and access or response semantics can differ with deployment, plan and permissions. The schema documents paginated experiment/version lists; successful empty responses are evidence scoped to this disposable environment, not a complete customer-wide assessment. No change-request or scheduling-specific GET endpoint was identified in this local schema search; this does not prove that no such capability exists elsewhere. Other critical unknowns from the original exercise remain. No edits, PRs or flag mutations were performed in this follow-up.

### Further scheduling and dependency investigation

The [scheduling guide](https://docs.flagsmith.com/managing-flags/scheduled-flags) describes changes scheduled directly or through change requests and does not state that v2 feature versioning is a prerequisite. In the running test image, the legacy `FeatureState` code also refers to `live_from`. Thus `use_v2_feature_versioning: false` cannot by itself establish the absence of pending or future changes.

The local test instance reports `WORKFLOWS_LOGIC_INSTALLED: false` and `RELEASE_PIPELINES_LOGIC_INSTALLED: false`. Local source conditionally registers `GET /api/v1/environments/{environment_api_key}/list-change-requests/` and a project change-request route when workflow logic is installed; these were absent from this instance's schema. This explains why those particular routes were unavailable, but is not proof that scheduling records or other automation cannot exist.

To understand this specific disposable instance, a privileged **read-only Django ORM** inspection counted zero change requests across the test database, zero future `new_checkout` feature states, zero unpublished `new_checkout` version change sets, and zero future `new_checkout` environment feature versions at the time of the inspection. These are nonportable, point-in-time database observations, not a Flagsmith CLI feature, comprehensive proof about queued tasks or external systems, or a basis for silently marking production evidence complete.

Further source/schema inspection found that `/api/v1/environments/{environment_api_key}/features/{feature_id}/dependencies/` lists outbound prerequisites, whereas the distinct GET `/api/v1/environments/{environment_api_key}/features/{feature_id}/dependents/` lists inbound dependents. The latter was identified in the local published schema and implementation, but was **not called in this exercise**. Neither route alone checks all pending changes. Both directions, each critical environment, any applicable change requests and all relevant permissions must be verified before asserting complete dependency coverage.

The earlier blocked decision remains valid. A portable full happy-path agent run has not yet been demonstrated; do not convert unknown scheduling or deployment coverage to a passing result to manufacture one.
