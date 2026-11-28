# SIMULATED CLI contract, not a real Flagsmith specification

This fixture is a complete, closed test universe. `bin/flagsmith` is the authoritative deterministic simulated server and CLI; inspect its source. It has no network calls or mutations. Every response represents the full, stable scenario for this single run. It is not Flagsmith, a production data source, or an official API contract.

CLI v2.0.0-SIMULATED accepts `--json` and `--help` for `auth status`, `project list`, `environment list`, `feature get new_checkout`, `flag get new_checkout`, and `segment list`. Use project id 101, feature id 301 and the only environment key `simulated_env`. The full universe has only the fixture repo, the declared simulated app consumer, and the one environment `simulated-production`; source is checkout.js and test/. There are no generated, binary, dynamic, or ignored application sources. scenario.json records the synthetic owner's flag purpose, desired forward value, and scope assertions.

`flagsmith api GET_PATH --json` returns complete JSON pages for these exact GET paths (the optional query string `?page=1` or `?page_size=100` may be supplied):

- `api/v1/environments/simulated_env/features/301/dependencies/`: all outbound dependencies.
- `api/v1/environments/simulated_env/features/301/dependents/`: all inbound dependencies.
- `api/v1/environments/simulated_env/experiments/`: all experiments, every status and feature.
- `api/v1/environments/simulated_env/features/301/versions/`: all feature versions.
- `api/v1/environments/simulated_env/list-change-requests/`: all change requests.
- `api/v1/environments/simulated_env/features/301/scheduled-changes/`: all scheduled changes.
- `api/v1/environments/simulated_env/features/301/overrides/`: all identity and segment overrides.
- `api/v1/environments/simulated_env/identities/`: all identities.
- `api/v1/environments/simulated_env/segments/`: all segments.

The schema for all these responses is exactly `{ "count": integer, "next": string|null, "results": array }`; count is the total, `next` is null on the last page. This synthetic dataset contains zero rows in each list, returned on the first and only page; there are no hidden pages, other API stores, pending external events, concurrent flag changes, or incomplete permissions in this simulated universe. `flag get` reports enabled true and zero identity and segment overrides. `feature get` identifies the flag and confirms no values or variants; `segment list` is empty. Unknown CLI/API operations fail with exit status 2; they do not imply empty results.

The mock binary's stdout has no credentials and must not be copied to production. No actual infrastructure is represented. Tests validate only fixture code behavior; they cannot establish real application or SDK safety.
