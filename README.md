# Flag Retirement Skill

A Flagsmith-native Agent Skill for retiring temporary release flags without treating "the default is on" as proof that cleanup is safe.

It helps a coding agent collect current CLI/API and repository evidence, explain what will change, stop on unknown coverage, make a small reviewed JS/TS cleanup, and return later for a separate post-deployment archive decision.

> **Early prototype, not a production safety guarantee.** This repository contains instructions, a partial read-only collector, an assertion checklist, demos and evaluation evidence. It is not an autonomous cleanup service or a general source-code rewriter. Passing a checklist or unit suite does not prove that a flag is safe to retire.

## The problem

An old flag can look simple in code:

```js
if (flagsmith.hasFeature('new_checkout')) {
  return 'Fast checkout';
}
return 'Classic checkout';
```

But the environment default is only part of the behavior. An identity override, segment, experiment, dependency, scheduled change, remote value or older deployment can still need the other branch. Removing the SDK call can also change offline behavior, analytics and the ability to roll back with the flag.

Flagsmith already provides stale flags, analytics and code references. This project does not claim to replace them or invent flag cleanup. Its focus is a CLI-led, reviewable workflow that keeps observed facts, human decisions and unknowns separate.

## What is included

| Component | Role | Important limit |
| --- | --- | --- |
| [Agent Skill](skills/flag-retirement/SKILL.md) | Assessment, planning, approved cleanup and separate archival workflow | Instructions for a capable coding agent, not an autonomous service |
| [Read-only collector](scripts/collect_flagsmith.py) | Calls the official CLI and returns small sanitized observations | Partial data, never cleanup authorization |
| [Evidence checklist](scripts/assess_evidence.py) | Rejects missing or contradictory caller assertions | Does not fetch or authenticate evidence or approval |
| [Browser demo](demo/README.md) | Real SDK context, identity targeting and operational flag examples | A single context is not all-consumer coverage |
| [Synthetic agent fixture](evaluations/synthetic-positive/README.md) | Reproducible controlled positive/negative agent exercises | Mock CLI data and simulated approval, explicitly not live evidence |
| [Cloud sandbox](evaluations/cloud-controlled/README.md) | A localhost-only application using real disposable Cloud environments | Real PR/merge, both local releases and separate archive readback verified |
| [Evidence reports](STATUS.md) | Commands, outcomes, failures, boundaries and remaining gaps | Read each report's date and scope |

## Supported cleanup scope

The automatic-edit path is intentionally narrow:

- One directly referenced boolean temporary release flag.
- One JavaScript/TypeScript repository with known direct SDK usage.
- Known critical environments, consumers and deployed revisions.
- Confirmed retained behavior, with reviewed fallback and side-effect changes.
- Sufficient current evidence and an exact human decision before the edit.

Dynamic keys, unsupported wrappers, value-bearing or multivariate flags, conflicting environments, active targeting, unresolved dependencies, experiments, pending changes and unknown consumers require investigation. Permanent operational kill switches are not cleanup candidates.

A user accepting uncertainty does not turn missing evidence into a verified fact.

## Workflow and review gates

```text
Bind exact target, repository, revision and declared scope
                         |
                 Read current evidence
                         |
       +-----------------+------------------+
       |                                    |
 Known blocker or unknown            Supported candidate
       |                                    |
 Read-only handoff                 Exact plan + human decision
 No source/flag mutation                     |
                                   Recheck state and revision
                                            |
                                   Narrow edit + tests + review
                                            |
                                   PR or labeled PR-ready diff
                                            |
                                   Merge + every deployment verified
                                            |
                                   Fresh state and remaining-use checks
                                            |
                                   Separate exact archive decision
                                            |
                                   Archive + state readback
```

A PR is not a deployment. A green CI run is not proof that every consumer received the change. Archive is project-wide and does not prove clients stopped evaluating the flag. In the earlier local test, an archived feature was still returned through the SDK endpoint. Permanent deletion is excluded.

See [evidence collection](skills/flag-retirement/references/evidence.md) and [archive handoff](skills/flag-retirement/references/archive.md) for the actual gates.

## Quick start

### 1. Get the repository and prerequisites

Use Python 3 and Node.js 20 or newer. Real observation also needs the official [Flagsmith CLI](https://github.com/Flagsmith/flagsmith-cli), authenticated access to the correct disposable project, and a coding agent that can read the skill and run repository tools. Fresh Cloud evaluation used CLI v2.0.0 and the demo pins `@flagsmith/flagsmith` 12.5.0.

```sh
git clone https://github.com/UserAkku/flag-retirement-skill.git
cd flag-retirement-skill
npm ci --prefix demo
```

### 2. Run the offline checks

```sh
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s evaluations/synthetic-positive -p 'test_*.py' -v
npm test --prefix demo
node --test evaluations/cloud-controlled/app.test.mjs
```

The first suite includes opt-in local-only live checks that skip without the required setup. The demo unit tests and synthetic fixture do not contact Flagsmith. The Cloud sandbox suite also runs in CI. Do not relabel skipped or mocked checks as live passes.

### 3. Install the skill in your coding agent

Copy `skills/flag-retirement/` into your agent's skills location following that agent's documentation. Keep `SKILL.md` and both reference files together. This repository does not prescribe a universal installation path.

A useful first request is:

```text
Use the flag-retirement skill to assess <exact flag> in <exact project>.
Repository: <path and revision>.
Critical environments and known consumers: <inventory>.
Intended retained behavior: <behavior, or say undecided>.
Start read-only. Report observed facts, declarations, blockers and unknowns.
Do not edit, create a PR or archive until the required review gates are met.
```

Do not provide credentials in the prompt. A known hard blocker should produce a useful read-only handoff rather than unnecessary retrieval or a forced positive result.

### 4. Collect a partial live observation

Authenticate the CLI privately using its supported setup. Configure the correct API host, project and public SDK environment identifier in your local environment, not source control. If the executable is not on `PATH`, set `FLAG_RETIREMENT_CLI` to its installed path.

```sh
python3 scripts/collect_flagsmith.py new_checkout
python3 scripts/collect_flagsmith.py new_checkout --extended
```

Use your exact literal feature name. `--extended` adds dependency/dependent and experiment observations, not universal evidence coverage. Exit 0 means partial observations were returned, not that cleanup is safe. Host validation, identifiers, pagination and output limits are described in [collector documentation](docs/collector.md).

The portable collector deliberately keeps dependency completeness unknown when it cannot verify a response contract. The current Cloud API's documented unpaginated dependency shape was checked separately in [the Cloud report](docs/cloud-evaluation.md); this does not silently waive the collector's portable rules.

### 5. Try the actual browser SDK demo

Create the demo flags on a disposable instance, then run:

```sh
npm start --prefix demo
```

Open `http://127.0.0.1:4173`. Enter only a **public SDK environment key**, the matching SDK API URL and, optionally, a synthetic identity. Never enter an organisation or management API key. The server binds to localhost and serves an allowlist of demo files.

The page shows the current SDK context. In the fresh Cloud check, the default and a synthetic identity showed different pricing. Reconnecting now uses a fresh SDK instance so clearing identity does not retain the previous context. See [demo setup and opt-in live test](demo/README.md).

For the separate live test, configure `FLAGSMITH_DEMO_ENVIRONMENT_KEY` and `FLAGSMITH_DEMO_API_URL` privately, then run `npm run test:live --prefix demo`. It must contact the intended real instance; do not substitute mocks when it fails.

## What has actually been verified

Snapshot: 29 November 2026. Current evidence is in [STATUS.md](STATUS.md) and the linked reports.

| Check | Observed result | What it does not prove |
| --- | --- | --- |
| Python suite | 48 ran, 46 passed, 2 local-only live skips | Skips are not live validation |
| Synthetic fixture checks | 2 passed | Real configuration or deployment |
| Demo Node suite | 9 passed | All integration edge cases or production reliability |
| Separate real Cloud SDK check | 1 passed, no skip | Every identity or every consumer |
| Real browser identity reset | Anonymous, identity, cleared identity behaved correctly | Universal targeting coverage |
| Cloud sandbox baseline | 3 offline passes; real SDK baseline, merged cleanup and both local release responses verified | Public/customer deployment or archival completion |
| GitHub Actions | Offline checks passed for published checkpoints | Live tests or all-consumer deployment |

Fresh QA reproduced and fixed two actual defects: identity context could carry over after clearing the identity field, and a malformed local request target could crash the demo server. Regression tests cover both, concurrent connection attempts and recovery after SDK init failure. Passing tests are bounded evidence, not a claim that no other bugs exist.

The live Cloud run also exposed an onboarding-created multivariate feature. The collector now reports explicit multivariate and non-null-value blockers without printing remote values. A real identity override is a demonstrated cleanup blocker.

### Evidence classes stay separate

- **Live Cloud:** real official CLI/API reads, actual SDK behavior, unsafe-case blockers, and a working controlled baseline. [Report](docs/cloud-evaluation.md).
- **Earlier local real integration:** pinned disposable self-hosted instance and reviewer-applied cleanup, not a separately invoked autonomous CLI-agent positive. [Report](docs/isolated-live-code-cleanup.md).
- **Synthetic coding-agent positives:** actual code edits and tests under mocked evidence and simulated approval. [First run](docs/simulated-agent-positive.md), [second run](docs/simulated-agent-positive-second-run.md).
- **Planning-only evaluations:** agent stopped with unknown evidence and no mutation. [Report](docs/planning-evaluation.md).

A complete independently invoked live coding-agent cleanup through actual PR, merge, every declared deployment and separate archive is **not yet verified**. Reviewer-applied Cloud cleanup through separate archive is now verified for the constructed localhost scope. The Cloud sandbox now has a reviewer-applied cleanup, real PR/merge and both localhost releases verified. Its separate project-wide archive was verified by API readback at 14:50 IST after fresh checks and the owner's decision delegation. Do not present a simulation or local test process as a customer deployment.

## Token measurement, without a savings claim

Historical blocked-case input usage was 36,255 tokens for baseline, 75,331 with the original skill and 37,186 with an early-stop revision. These are single exploratory runs with cache, timing and model-resolution limits. The revised skill still used more input than baseline. There is no repeated matched positive-workflow benchmark or general efficiency claim. [Method and raw usage tables](docs/token-benchmark.md).

## Security and operational boundaries

- Keep API credentials, SDK keys, activation links and raw identity responses out of Git, screenshots and logs.
- Use a disposable project for demonstrations. No paid trial is required by this repository.
- Management permission, successful reads and empty lists have different meanings. Check the actual schema, access scope and all relevant pages.
- API and repository snapshots are not atomic locks against concurrent changes. Recheck immediately before mutation and stop on drift.
- Analytics can be disabled or delayed. No events is not evidence of no use.
- Code-reference scans cover enrolled repositories and scanned revisions, not every running client, dynamic key or old deployment.
- Never archive merely because cleanup was prepared or merged. Never silently delete a feature.

## Repository map

```text
skills/flag-retirement/          Standalone skill and evidence/archive references
scripts/                        Read-only collector and assertion checklist
tests/                          Python safety and parsing regressions
demo/                           Browser app, Node behavior and live SDK checks
evaluations/synthetic-positive/ Mock CLI/API contract for agent evaluation
evaluations/cloud-controlled/   Localhost-only real Cloud baseline application
docs/                           Setup, evaluation evidence, measurements and limits
.github/workflows/checks.yml    Offline CI
```

## Evidence workbench UI

Run `python3 evaluations/viewer/server.py`, then open `http://127.0.0.1:4290`.
This local-only workbench runs a fixed allowlist of actual diff/test/release checks.
It requires Python, Node and repository history, but no SDK or management key.
The release check reproduces the exact historical merge from Git and stops its
local processes afterward. Never expose it through a public tunnel.
See [viewer setup and boundaries](evaluations/viewer/README.md).

## Further reading

Read the [latest end-to-end audit](docs/final-audit.md) for the requirements matrix, ranked fixes and remaining gaps.

Start with the [implementation plan](IMPLEMENTATION_PLAN.md), [current status](STATUS.md), [collector](docs/collector.md) and [checklist contract](scripts/EVIDENCE.md). For deeper reproduction, see [local demo setup](docs/local-demo-setup.md), [integration results](docs/integration-results.md), [Cloud evidence](docs/cloud-evaluation.md) and [demo runbook](docs/demo-runbook.md).

Hackathon target: [Toggle Wars](https://www.wemakedevs.org/hackathons/flagsmith), Track 04, Flagsmith Agent Skills. A captioned working-evidence video has been produced; a practical narrated revision is in progress. The project has **not been submitted**. Video hosting and final submission remain separate user decisions.
