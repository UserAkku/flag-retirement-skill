# Demo fixture

This intentionally small application provides direct boolean Flagsmith calls for an agent to inspect. `new_checkout` is the proposed temporary-release-flag candidate; whether it is actually eligible depends on independently inspected Flagsmith configuration, intended behavior, and consumer coverage. `targeted_pricing` is designed for a separate demo with a segment/identity override; `payments_enabled` represents a long-lived kill switch. The source code alone does not create those flags, overrides, or their purpose on a Flagsmith instance.

Run behavior tests without installing dependencies:

```sh
cd demo
npm test
```

These use a fake client and exercise both branches; they do **not** demonstrate a real Flagsmith connection. The cleanup walkthrough copies the actual demo source to temporary directories and applies two explicit fixture-specific edits, checking the chosen behavior before and after, that the retired flag is no longer evaluated, and that unrelated feature and kill-switch paths still work. These edits are hard-coded test examples, not a general cleanup engine or an agent run. They do not assess flag eligibility, cross-repository coverage, side effects in other code, deployment, or production safety. For the browser demo install dependencies with `npm install`, run `npm start`, open `http://127.0.0.1:4173`, and enter an isolated Flagsmith instance's **public SDK environment key** and API URL. Never enter an organisation or management API key. Create and configure the three demo flags on that test instance first. The default URL assumes the local Docker instance. An optional identity lets you inspect an identity-specific context; use only synthetic demo identifiers. The page evaluates its current SDK context; it does not prove that every identity sees the same values. A live SDK connection, targeting behavior, archive behavior and end-to-end agent cleanup must be tested separately and are not claimed by the unit tests.

Use a disposable copy of this fixture when demonstrating removal, since cleanup intentionally changes the source and its tests. The server listens only on localhost and serves only the listed demo files.

## Opt-in live SDK check

After creating the three flags on an isolated instance, install dependencies and set `FLAGSMITH_DEMO_ENVIRONMENT_KEY` to its **public SDK environment key** and `FLAGSMITH_DEMO_API_URL` to the matching API base URL ending in `/api/v1/`. Run `npm run test:live`. With neither variable set the check explicitly reports skipped; setting only one fails. This uses the SDK's isomorphic entry point and Node's native `fetch` to perform real SDK initialization and check application output against returned enabled states. It does not establish override coverage or verify an agent workflow. Treat a failed connection or missing flag as a failed test, not evidence of cleanup readiness. Keep keys out of source files and commit history.
