# Partial Flagsmith CLI observation

`scripts/collect_flagsmith.py` is a read-only helper for one literal feature in one configured Flagsmith environment. By default it calls `flagsmith feature get` and `flagsmith flag get` with `--no-input --json`, checks that both responses refer to the selected feature, and prints only the observed default enabled state and any recognized reported segment/identity override counts. Unknown or mismatched feature identity stops collection. Positive counts are blockers. Zero counts are **not** proof of no overrides or complete inspection. Without `--extended`, dependencies and experiments remain uninspected; scheduled changes, other environments, consumer inventory and deployed code remain unknown in either mode. Explicit multivariate configuration, non-empty variant lists and non-null default values add blockers without printing their values. An empty list or standard type never proves complete boolean-only coverage. These positive signals are retained even if the later flag read fails. The output cannot establish cleanup or archive eligibility and cannot be copied wholesale into `assess_evidence.py`.

Configure an authenticated Flagsmith CLI environment before running the helper. It never reads credentials from files itself, prints command output or errors, or persists input. Do not paste credentials in chat or commit them. Supply:

- `FLAGSMITH_API_URL`: explicit HTTPS URL, or HTTP only on `localhost`, `127.0.0.1`, or `::1`; userinfo, query and fragments are disallowed.
- `FLAGSMITH_PROJECT` and `FLAGSMITH_ENVIRONMENT`: your chosen project and environment, as documented for the CLI. The environment identifier is kept out of the generated output.
- A CLI-authenticated credential appropriate for that host with read access; use a disposable instance for demo work.
- Optionally, `FLAG_RETIREMENT_CLI` pointing to the installed CLI executable; defaults to `flagsmith` on `PATH`.

Then run `python3 scripts/collect_flagsmith.py new_checkout`. The argument must be a single literal name containing letters, digits, underscores or hyphens, starting with a letter, digit or underscore. Use the exact feature name in your own environment. CLI calls have 30-second timeouts and errors are sanitized. Exit status 0 means **partial data was returned**, not that the flag is safe; status 1 indicates no usable observation.

For additional reads, run `python3 scripts/collect_flagsmith.py new_checkout --extended`. The collector requests the selected environment's live prerequisites, live dependents, and paginated experiment list. It reports counts only, flags nonzero dependency and unfinished-experiment counts, and keeps pending changes, permissions, scope and cross-environment coverage unknown even when counts are zero. A dependency result is counted as complete only when it has explicit `next: null` and any provided count matches the result length; non-empty lists still produce a blocker if metadata is incomplete. The tested local API returns only `results`, so zero dependency counts remain unknown on that version. Experiment reads request at most 100 sequential pages and check count consistency and unique IDs; invalid, repeated, inaccessible or unexpected pages make the result incomplete. The collector verifies next-link origin and exact endpoint path before reconstructing a local page request; it never passes the returned next URL as a CLI request. The CLI's own HTTP redirect handling is outside this helper's control; configure a trusted API host. Local testing observed successful empty lists; the positive paths and pagination are tested with mock responses and have not been validated against live non-empty data.

The helper does not print the input feature, instance, project or environment, so the operator must separately record those scopes and evidence provenance securely. It explicitly passes API URL, project and environment to the CLI to avoid conflicting local configuration. Consequently the environment identifier can be visible to other local processes in process arguments while the CLI is running. It inherits the caller's environment and Flagsmith CLI configuration, including credentials. Even with URL validation, use the correct account and isolate your own environment. JSON schema/CLI behavior can vary by version; absent or unknown data is reported as unknown. Automated offline tests use a fake executable solely to test parsing and error handling. A real instance run is separately required to validate integration.


## Fresh hosted check, 29 November 2026

The collector was exercised with CLI v2.0.0 against a newly created disposable
Flagsmith Cloud project. A real identity override produced a nonzero count and
blocked cleanup. Onboarding had unexpectedly created `new_checkout` as a
multivariate feature, disabled with a control value and one variant. The new
positive-signal checks report that unsupported shape without exposing values.
The real SDK integration test passed. These are scoped live observations, not
proof of a successful cleanup or archive. See [Cloud evaluation](cloud-evaluation.md).
