# Local integration results

Run date: 27 November 2026. A disposable local Flagsmith instance was started from the official Docker Compose file. Its `latest` image was used, not a pinned release, so this result is not a reproducible version guarantee. CLI v2.0.0 was downloaded as a release archive and checked against its published SHA-256 checksum. The demo used `@flagsmith/flagsmith` 12.5.0.

## Observed

- Docker health endpoint returned OK; a disposable organisation, project and development environment were created.
- The CLI created and read the demo flags. An identity override was configured for `targeted_pricing`; the read-only live CLI integration test reported the override. This does not prove that all overrides, dependencies or environments are covered for arbitrary installations.
- The SDK live test connected to the local instance and checked that the three flag states and demo application output matched. The test initially failed because the browser SDK entry point expected `XMLHttpRequest` in Node. Switching the test to the isomorphic SDK entry point with Node's fetch resolved that failure.
- A separate disposable feature was archived through the CLI and was still returned by the SDK flags endpoint. Archiving is not evidence of consumer removal.
- The Python evidence and live CLI suite passed 13 tests with integration enabled; demo behavior tests passed 4 and the live SDK test passed 1. The normal CI run omits live tests when configuration is absent.

## Not established

This is not a full skill-driven cleanup, PR, merge, deployment or production archive. Configuration permissions, experiment/dependency coverage, multi-environment semantics, simulated user eligibility, baseline token counts and independent agent reliability remain unverified. The evidence checklist operates on user-supplied assertions, not direct live observations. See [real-cli-evaluation.md](real-cli-evaluation.md) for a contributor-run stop on unknown evidence.

The test instance was created solely for this exercise. Do not copy its temporary credentials into source control or use this setup as a production deployment.
