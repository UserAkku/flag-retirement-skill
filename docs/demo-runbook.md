# Demo recording runbook

This is a proposed recording outline, not a claim that a video has been recorded or a submission made. The public rules require a short working-project video. The authenticated submission form additionally requires a YouTube/Loom link under 3 minutes. Keep the complete cut below that form limit; the public rules alone do not state it.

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


## Current cut review, 29 November

The current 1:34 narrated cut shows the redesigned real browser SDK, skill,
reviewer-applied real Cloud cleanup, merged PR and recreated local releases.
It is an interim section, not the approved final video. Improve the final cut by
adding actual sanitized read-only blocker output, then a concise results/token
closing. Show baseline 36,255, original skill 75,331 and revised skill 37,186
input tokens as historical single blocked-case runs, not savings. Keep these
labels visible: reviewer-applied, localhost test releases, archive pending.
An independent live coding-agent positive remains unverified. The UI is a
supporting demo, not the skill itself. Never let attractive UI replace evidence
of the skill's decisions or CLI use. Archive footage must show a real approved
operation and readback, or the video must say the archive gate remains closed.

The user must review the complete final video before hosting. Submission also
requires a separate explicit go-ahead. Do not infer either from code approval.
