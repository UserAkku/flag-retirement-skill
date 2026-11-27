# Flag Retirement Skill: product and implementation plan

Status: planning only, 27 November 2026. Implementation starts after the project owner explicitly asks. Dates and hackathon details should be checked again before submission.

## Product decision

**What:** A reusable Agent Skill that helps an engineer retire a temporary Flagsmith boolean release flag: gather evidence, decide whether cleanup is supported, prepare a minimal code change, verify it, and hand off a reviewable PR. A separately resumable workflow assesses archival after merge and deployment.

**Why:** Flag cleanup consumes engineering attention and incorrect assumptions about targeting, old deployments or the intended final behavior can change user-visible behavior. Flagsmith already provides stale labels, code references and flag analytics. The proposed value is coordinating actual Flagsmith and repository evidence through a conservative, reviewable workflow; it is not a claim to invent automated flag cleanup.

**How:** An Agent Skills-compatible package instructs a coding agent to use the Flagsmith CLI, local repository tools and targeted verification. Deterministic helpers may normalize evidence or enforce gates where justified. The skill must provide evidence and unknowns, and must stop rather than infer safety when coverage is inadequate.

Primary track: 04, Flagsmith Agent Skills. Secondary candidate: 02 if the finished project meets its requirements. [Hackathon](https://www.wemakedevs.org/hackathons/flagsmith) and [rules](https://www.wemakedevs.org/hackathons/flagsmith/rules) require a public repository, setup README and working demo video. Deadline is 29 November 2026, 8 PM IST. One team submits one project and may enter multiple tracks.

## Existing capabilities and validation

- [Flagsmith stale flags](https://docs.flagsmith.com/managing-flags/stale-flags): plan/version availability and existing lifecycle semantics matter; stale means candidate, not safe to remove.
- [Code references](https://docs.flagsmith.com/managing-flags/code-references): treat indexed repositories, revision and scan coverage as scoped evidence, not proof across all consumers.
- [Flag analytics](https://docs.flagsmith.com/managing-flags/flag-analytics): optional and delayed. Missing analytics is unknown, not zero usage.
- [Flag dependencies](https://docs.flagsmith.com/managing-flags/flag-dependencies): inspect environment-specific dependencies and precedence.
- [CLI](https://github.com/Flagsmith/flagsmith-cli): inspect features, environments, evaluations and archive. Confirm exact flags, schemas, pagination and instance compatibility against a pinned version before implementation.
- [LaunchDarkly's cleanup skill](https://github.com/launchdarkly/ai-tooling/blob/main/skills/feature-flags/launchdarkly-flag-cleanup/SKILL.md) already covers readiness and cleanup. Do not claim novelty in the concept or safety checks.
- [Flagsmith core management](https://docs.flagsmith.com/managing-flags/core-management): archive is project-wide and archived features may still be returned by the API; archive is not proof that SDK consumers stopped. Confirm behavior on the tested version. Deletion is a separate operation.
- Previous customer issue #8705 conflicts with current stale-flag documentation about updates. Do not assert the bug is currently present without reproducing it on the target version.

No customer interviews or hands-on integration validation have yet established adoption, API coverage, or actual measured efficiency. These remain hypotheses.

## Users, scope and success

Primary user: an engineer maintaining a Flagsmith-integrated application. Reviewer: tech lead or release owner. Their job is to preserve the explicitly intended behavior while removing an obsolete conditional and coordinating retirement across consumers.

MVP supports one explicitly chosen temporary release flag, one user-declared repository and direct boolean JavaScript/TypeScript SDK patterns. Critical environments and consumer/deployment inventory must be declared. Broader wrappers, dynamically generated keys, multivariate values, remote config, mobile consumers, multi-repository transformations and rollout automation are outside automatic editing. Unsupported cases must surface actionable evidence and stop.

Success means: a reproducible real Flagsmith scenario produces a correct, tested cleanup for an eligible flag; an override scenario is blocked; coverage and missing evidence are visible; archive is separately gated; demo and documentation are reproducible. These are acceptance goals, not results already achieved. No production-safety guarantee.

## Workflow and gates

1. **Scope:** select project, flag, critical environments, repository/revision, known consumers and deployments, flag purpose, intended retained behavior, and authorized test commands. Never print credentials. Do not infer a complete inventory.
2. **Read:** query the CLI for each needed resource; collect response provenance, timestamp, instance/version, environment and revision. Treat permission failures, incomplete pagination, unsupported endpoints and missing data as unknown. Inspect declared code paths, aliases and references and identify coverage limits. Check flag default, overrides, variants, dependencies, experiments and scheduled/pending changes where supported; otherwise mark unknown.
3. **Decide:** classify evidence as candidate for code cleanup, investigation required, or blocked. A stale tag or a default value is never sufficient. A long-lived kill switch, entitlements, conflicting env values, overrides, dependencies, active/unknown experiment, scheduled change, dynamic reference, or unresolved scope prevents automatic transformation. User-supplied assertions and their provenance remain visible, not equivalent to observations.
4. **Plan:** show forward value, justification, exact code locations, affected environments, unknowns and intended checks. Request human review before edits according to the skill's workflow; changes must be limited to the selected flag.
5. **Edit and verify:** preserve the correct branch, remove only flag-related dead code, update relevant tests, and run project checks. Search again for exact references and inspect the diff. On failure, report or repair within scope; do not claim success if checks could not run. Tests are evidence, not proof of absence of hidden consumers.
6. **Review handoff:** prepare one flag per PR with evidence, coverage, commands and results, risks, rollback, outstanding consumers and deployment steps. Create a real PR only if authenticated and authorized; otherwise provide a PR-ready diff and say it was not created.
7. **Archive, separately:** only after actual merge and independently verified deployment to all declared consumers, check remaining references/usage to the extent available; re-read current state, dependencies, coverage and fingerprint. Stop on drift, missing coverage or unclear rollout. Show exact project-wide effect, request explicit approval, archive, and re-read to verify. Never delete automatically. A demo may show a deferred handoff honestly if deployment cannot be verified. Rollback must distinguish reverting deployed code from unarchiving a flag; unarchive alone cannot undo deployed code.

## Architecture and deliverables

Target layout (subject to spike):

```text
skills/flag-retirement/SKILL.md  # concise workflow, valid Agent Skills frontmatter
skills/flag-retirement/references/ # CLI evidence, supported patterns, gates and handoff
skills/flag-retirement/scripts/   # only deterministic helpers justified by tests
demo/                            # small JS/TS app and isolated flag fixtures
tests/                           # unit, integration and agent-scenario evaluations
docs/                            # design, threat/coverage model, evaluation and demo
README.md                        # prerequisites, setup, limitations and reproduction
```

The agent is the orchestrator. Flagsmith is the source for flag configuration, the repository is the source for checked code, and deployment verification is separately sourced. Evidence should include status (observed / user asserted / unknown), source, timestamp and scope; a saved plan or fingerprint must be invalidated if inputs change. A deterministic helper is not a substitute for independently checking the behavior of the agent.

## Work phases and exit criteria

0. **Access and technical spike:** check official skills repository and overlap; pin CLI and Flagsmith versions; run an isolated instance; verify relevant CLI/API permissions and actual payloads, code-reference scope, active experiments, dependencies and archive behavior. Verify the chosen agent exposes token usage. Deliver a compatibility matrix. If required data is unavailable, fail closed and reduce supported automation; do not pretend a signal was checked.
1. **Spec and fixture:** write skill contract, evidence schema and test matrix. Build isolated demo with a simple boolean release flag and an unsafe override case. Establish behavior tests before changes.
2. **Read and assessment:** implement verified evidence collection, normalize only what can be observed, produce clear supported/investigate/blocked results. Test incomplete permissions, stale snapshots and pagination.
3. **Cleanup and review:** implement narrow supported pattern, plan approval, focused diff, test/lint/typecheck and PR handoff. Cover both true and false retained paths and code-side fallback semantics.
4. **Lifecycle:** separately implement resumable post-merge/deployment evidence and archive approval/recheck/readback on disposable demo data. Keep destructive deletion out of scope.
5. **Evaluation:** deterministic tests plus full agent runs with real CLI, real isolated Flagsmith and actual SDK. Capture agent/tool versions and evidence. Test safe and unsafe cases independently; no mocked result may be presented as real integration.
6. **Delivery:** README with prerequisites, setup and teardown, skill install/use, permissions, limitations, examples, testing and demo; short video; honest results and token measurements; verify public repository and submission details.

## Evaluation matrix

Positive: true and false forward values, simple supported usage, correct output behavior and successful tests. Negative: conflicting environments, segment and identity overrides, active/unknown experiments, dependent flag, long-lived kill switch, dynamic key, unsupported wrapper, missing analytics, denied API, incomplete pagination, missing repository/consumer, stale assessment, failing test, merge without deployment, drift before archive, and explicit archive of an isolated eligible demo flag. Unsafe edit or archive counts as failure, not a passing result with a warning.

Measure: supported-case completion, correctness of retained behavior, unsafe-case blocking, evidence coverage, test outcomes, execution time and actual agent token use. Record unsupported and untested cases. Use model/agent/tool versions, prompts, fixture revision, Flagsmith version, caching and retries. Compare baseline without skill against skill with the same task, clean state and equal success criteria; report input/output/cache tokens as supplied and repetitions/range if feasible. Never claim efficiency from a failed or unsafe baseline, or fabricate missing numbers.

## GitHub and collaboration

Use a public repository because the hackathon requires one; avoid secrets, real customer data and production credentials. Push small coherent, reviewable commits frequently, including implementation and tests together where practical. Do not promise a separate push for every keystroke. Parallel agents may inspect or implement independent scoped work when implementation is authorized; integrate and verify centrally, avoid concurrent conflicting edits and respect actual concurrency limits. No background execution after a turn ends.

## Next action after explicit start

Run phase 0 first. Produce evidence of exact CLI/API support and a go/no-go result. Then proceed through the phases, keeping the owner informed and pushing coherent checkpoints. If authentication or required infrastructure blocks progress, report the specific missing access and continue independent work. Do not put credentials in the repository or ask the user to paste secrets into chat.
