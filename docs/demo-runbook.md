# Demo recording runbook

This is a proposed recording outline, not a claim that a video has been recorded or a submission made. The hackathon requires a short video showing the working project; the public rules do not specify a duration. Prioritize a clear uninterrupted demonstration over a target runtime.

## Before recording

1. Use a disposable Flagsmith instance and a test-only project. [Local setup](local-demo-setup.md) describes the tested image and CLI, loopback binding, and fixture creation. Confirm that CLI authentication and the relevant project/environment context work without displaying or recording any credentials. The live CLI smoke-test prerequisites and limitations are in [cli-live-test.md](cli-live-test.md).
2. Configure a boolean `targeted_pricing` demo flag with at least one identity override and verify the collector reports it. See [collector.md](collector.md). If the data or CLI is unavailable, state that explicitly; do not substitute synthetic output while calling it live.
3. Prepare the [synthetic positive fixture](../evaluations/synthetic-positive/README.md) in a fresh temporary directory. It uses a mock CLI, mock data and simulated approval. It does not modify your real app or Flagsmith. Inspect its generated prompt and use an isolated agent execution environment.
4. Run the offline test commands in the [README](../README.md). Prepare the actual test output and [token measurement report](token-benchmark.md); do not fabricate timing, token, test, PR or deployment results.

## Suggested sequence

| Section | Show | Say / establish |
| --- | --- | --- |
| Problem | A flag-guarded branch in the demo | Temporary flags can leave extra branches after rollout; removing the wrong branch or retiring too early can change behavior. |
| Real Flagsmith unsafe case | Read-only collector output for the configured `targeted_pricing` override | The collector is connected to a real disposable Flagsmith environment. A nonzero reported override is a blocker; zero counts and uninspected categories are not a proof of safety. |
| Skill and human decision | [SKILL.md](../skills/flag-retirement/SKILL.md) and its approval/recheck steps | The skill coordinates a coding agent and the Flagsmith CLI. It exposes intended behavior, risks, evidence and unknowns before an edit. A flag archive requires a separate post-deployment decision. |
| Positive workflow | Agent trace, diff and test results from the synthetic fixture | Label the CLI, data and owner approval **simulated**. Show the agent retaining the selected branch and tests, and disclose that this is not evidence of a live cleanup. |
| Measurement and boundaries | [token-benchmark.md](token-benchmark.md) and [STATUS.md](../STATUS.md) | Show the actual measured token counts and disclose that each condition was a single blocked-case run. Live full cleanup and deploy/archive proof remain open until actually verified. |

The collector command in the live unsafe case is `python3 scripts/collect_flagsmith.py targeted_pricing --extended` after configuring its environment as described in [collector.md](collector.md). Output depends on your own test instance. Do not paste API keys into a shell command, recording, repository, chat or issue. The helper output is a partial observation, never authorization to change or archive the flag.

## Final checks before submitting

- The [public rules](https://www.wemakedevs.org/hackathons/flagsmith/rules) require a public repository, a README explaining setup and Flagsmith use, and a short video of the working project. They also require each team member to register; each team submits one project, with multiple tracks permitted.
- Ensure the public repository points to the actual evaluated commit, instructions are reproducible, and the video agrees with the current code and evidence. Hide secrets and synthetic identities where appropriate.
- Track 04 judges the complete workflow, token efficiency, CLI use and safety. The recorded synthetic cleanup and live blocked assessment do **not** by themselves prove a complete real Flagsmith cleanup or post-deployment archive. Explain the actual state instead of presenting staged or simulated steps as live.
- The schedule lists the deadline as **29 November 2026, 8:00 PM IST**. Recheck the event page and actual submission interface before submitting. Do not assume a PR, video upload or submission has happened until its destination confirms it.
