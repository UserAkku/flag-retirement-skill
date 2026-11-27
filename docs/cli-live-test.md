# Optional live Flagsmith CLI smoke test

`tests/test_live_flagsmith_cli.py` is an opt-in, **read-only** smoke test against an isolated local Flagsmith instance. It checks `feature get` names and `flag get` defaults for the fixed demo flags `new_checkout` and `targeted_pricing`; the latter must expose a nonzero `identity_overrides` count. It also runs the read-only collector against each flag, checks that evidence is partial and dependencies remain unknown, and checks that the targeted flag produces a positive-override blocker. It accepts a nonnegative integer, an array, or an object with a nonnegative integer `count`; unsupported shapes fail, never silently pass. This is not a complete override enumeration or evidence that cleanup is safe.

Requirements: a running disposable local instance; the two preconfigured demo flags (both default enabled and at least one identity override on `targeted_pricing`); a supported Flagsmith CLI; a non-production credential with appropriate read access loaded **outside the repository**; and CLI context variables for that instance. Never put credentials into the repository, commands, logs or chat. The test itself neither creates the demo flags nor mutates them.

Set the following externally before invoking the test:

- `FLAG_RETIREMENT_LIVE_CLI=1` (otherwise the live test is skipped).
- `FLAG_RETIREMENT_CLI` to the executable's path if it is not available as `flagsmith` on `PATH`.
- `FLAGSMITH_API_URL` to a local-only `http` or `https` URL with no userinfo, query or fragment; accepted hosts are `localhost`, `127.0.0.1`, and `::1`.
- `FLAGSMITH_PROJECT` and `FLAGSMITH_ENVIRONMENT` to the disposable project and environment context understood by the CLI.
- An appropriate host-scoped CLI credential, supplied through the documented CLI authentication mechanism or environment. The test does not read a credential file or print CLI output.

Run `python3 -m unittest discover -s tests -p 'test_live_flagsmith_cli.py' -v`. With explicit opt-in, missing configuration, missing CLI, command failure, unexpected response shape, and an absent override fail the test. Without opt-in, the live test is skipped while the offline parsing tests still run.

The CLI subprocess inherits its environment and local CLI configuration. Set its variables deliberately and use only a disposable test account; the local-host check is a guard, not a guarantee that every inherited CLI setting or network path is safe. This test does not check or modify application code, run the cleanup skill, verify deployment, or approve/archive flags.
