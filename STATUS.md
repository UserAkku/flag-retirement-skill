# Project status

Updated 29 November 2026. [Implementation plan](IMPLEMENTATION_PLAN.md) is the scope and acceptance checklist; this is a factual snapshot, not a release declaration.

## Completed

- Agent Skill, supporting evidence and archive guidance; skill-creator structural validation passed.
- Isolated JavaScript demo; unit and fixture-specific cleanup tests. The latter use hand-authored changes, not an autonomous agent.
- Conservative evidence checklist with adversarial unit tests; caller-supplied assertions are not independently verified.
- Read-only CLI collector that reports partial observations and unknowns. Local real-instance runs returned one identity override for `targeted_pricing` and zero reported overrides for `new_checkout`; both remained incomplete assessments.
- Real local Flagsmith CLI/SDK integration, recorded in [integration results](docs/integration-results.md). A disposable archive operation demonstrated that an archived flag can still be returned by the SDK endpoint.
- A [controlled real-Flagsmith cleanup](docs/isolated-live-code-cleanup.md) was performed manually by a reviewer subagent following the skill: the approved demo branch was retained and before/after tests and SDK checks passed. The remaining SDK test harness still used the flag, so archive was blocked. This was not a separately invoked autonomous agent run, merge or deployment.
- A [separate reviewer agent](docs/real-agent-run.md) assessed a disposable live flag and stopped before editing because required evidence was missing. This validates the observed blocked path only.
- The planning-only workflow was independently exercised with [synthetic evidence](docs/planning-evaluation.md) and with [sanitized observations from a real local instance](docs/live-readonly-handoff.md). Both agent runs stopped without an edit when coverage was incomplete.
- A [blocked-case token comparison](docs/token-benchmark.md) recorded actual usage and a later early-stop run. These single runs do not establish general efficiency and are not a full-workflow benchmark.
- In a [synthetic agent evaluation](docs/simulated-agent-positive.md), a real coding agent first stopped for incomplete simulated evidence, then completed a fixture-only code cleanup with a complete synthetic contract. No live deployment or archive was involved. The [synthetic fixture](evaluations/synthetic-positive/README.md) can be reproduced separately.
- GitHub Actions runs offline tests. Live integration is opt-in and is not run by CI.

## Open before submission

- Verify a separately invoked coding agent can perform a complete skill-guided cleanup against a real disposable Flagsmith configuration, including the retained behavior, tests and an actual or explicitly PR-ready handoff. The controlled live cleanup above was reviewer-applied; the separate coding-agent positive run used synthetic evidence.
- Validate evidence coverage for experiments, dependencies, pending and scheduled changes, plus all required environments, consumers and deployed revisions. Missing evidence must remain unknown and block automation.
- Verify post-merge and post-deployment archive flow end-to-end in a disposable setup, or describe it as an untested handoff. Archiving an isolated test flag alone is not proof of the workflow.
- Expand token measurements to repeated comparable baseline and skill runs, including a supported complete cleanup. Record resolved model, cache and outcome; do not invent unavailable measurements or claim savings from the current blocked-case result.
- Prepare and review a short demo video, check hackathon submission form and submit before deadline. None of those actions has been completed.

Do not treat these tests or this prototype as a production safety guarantee. The [research record](docs/real-cli-evaluation.md) states precisely which API results were observed and what remains unverified.
