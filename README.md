# Flag Retirement Skill

An Agent Skill for reviewing and retiring a temporary Flagsmith release flag. It guides a coding agent through evidence collection, a narrowly scoped code cleanup, verification, and a separate post-deployment archival decision.

**Status: early prototype.** The skill is an instruction workflow, not a verified autonomous cleanup service. The evidence checklist accepts assertions supplied by its caller; it does not connect to Flagsmith or establish that assertions are true. Unknown coverage must block automated changes. Do not use this project as a guarantee of production safety.

## Use

Install or copy [skills/flag-retirement](skills/flag-retirement) into your agent's skills directory according to that agent's documentation. Give the agent the exact flag, the repository and intended retained behavior. The skill requires the official [Flagsmith CLI](https://github.com/Flagsmith/flagsmith-cli), access to the relevant Flagsmith environment and repository, and information about critical environments and consumers. It asks for a review of the proposed plan before editing.

The current automatic-edit scope is a direct boolean release flag in a single JavaScript/TypeScript repository. Unsupported patterns, missing evidence, active targeting or conflicting environments require investigation. Archival is a separate step after verified deployment and explicit approval. Archiving is project-wide and does not itself establish that clients stopped using a flag.

## Run checks

Requires Python 3 and Node.js 20 or newer:

```sh
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s evaluations/synthetic-positive -p 'test_*.py' -v
cd demo
npm ci
npm test
```

The demo's unit tests use a fake client. The optional live SDK test requires a disposable Flagsmith environment and its public SDK key; see [demo/README.md](demo/README.md). No management credentials belong in the repository. [scripts/EVIDENCE.md](scripts/EVIDENCE.md) describes the checklist's input and limitations. Exit status 0 only means the supplied edit checklist passed; it does not authorize or verify an archive. The optional [read-only CLI collector](docs/collector.md) reports partial observations and known unknowns; it cannot determine retirement readiness.

## Current evidence and limitations

The [implementation plan](IMPLEMENTATION_PLAN.md) documents product reasoning, scope, safety gates and remaining work. [Integration results](docs/integration-results.md), the [reviewer-applied live cleanup](docs/isolated-live-code-cleanup.md), [agent evaluation](docs/simulated-agent-positive.md) and the [reproducible synthetic fixture](evaluations/synthetic-positive/README.md) describe what was actually exercised. These are not a complete real-world end-to-end retirement. Real-world consumer coverage, behavior across SDKs and agent reliability are not established. Report actual commands, versions and outcomes rather than substituting mocks for live verification.

Hackathon target: [Toggle Wars](https://www.wemakedevs.org/hackathons/flagsmith), Track 04, with Track 02 as a possible secondary entry. [Demo recording runbook](docs/demo-runbook.md) separates the live blocked case from the simulated positive case and records remaining submission checks. No submission or demo video has been completed yet.

## 29 November review checkpoint

Fresh local checks: **37 Python tests run, 35 passed, 2 live tests skipped**;
**2 synthetic fixture checks passed**; **6 demo Node tests passed**.
The collector rejects malformed API hostnames. New regression checks cover extended
read identifier constraints, feature-name limits and the edit/archive boundary.

A [second simulated cleanup exercise](docs/simulated-agent-positive-second-run.md)
retained Fast checkout and left unrelated flag behavior intact. It used mock CLI
responses and simulated approval, not a live Flagsmith instance.

A silent, captioned evidence walkthrough has been prepared. It is an edited
presentation of source, actual local diff/test output and clearly attributed
historical evidence, **not a live screen recording**. A fresh real Flagsmith demo
and an actual submission remain unverified. See [STATUS.md](STATUS.md).


### Fresh hosted evaluation

[Disposable Cloud evaluation](docs/cloud-evaluation.md) records real CLI reads,
a real identity-override blocker, detection of an unexpected multivariate flag
and a passing real SDK check on 29 November. It also records missing coverage
and the resulting read-only stop. No full live cleanup or archive is claimed.
