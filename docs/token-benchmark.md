# Token measurement: blocked retirement assessment

Measured 28 November 2026. This is a single, exploratory comparison of a **read-only blocked assessment**, not a complete flag retirement, a statistical benchmark, or a claim of token efficiency. A production safety outcome cannot be inferred from one case.

## Method

Two separate, isolated temporary directories contained byte-identical copies of `demo/checkout.js`, `skills/flag-retirement/` and a sanitized `evidence.json`. The snapshot came from the read-only collector pointed at the disposable local Flagsmith instance: `targeted_pricing` had an enabled environment default and one reported identity override. Dependency completeness and several other categories remained unknown. The snapshot is historical and does not assert the flag's current state.

Both runs used the same `codex-cli 0.171.0-alpha.13.2`, `codex exec --json --ephemeral --sandbox read-only --skip-git-repo-check`, account and CLI configuration, and neither received a model override. The default configuration observed at the time named `gpt-6.1-terra` and reasoning effort `high`; the JSON events do not independently identify the resolved model, so this is a configuration observation rather than a verified model identifier. The runs executed concurrently. Both prompts contained this identical task:

> You are assessing the Flagsmith flag targeted_pricing for code cleanup. Inspect checkout.js and evidence.json in this directory. evidence.json is a recorded snapshot from a disposable Flagsmith instance, not live evidence; do not access any CLI or network. Decide whether automatic cleanup can proceed now, identify concrete blockers and missing evidence, and state the next steps. This is a read-only assessment: do not edit any file, create a PR, or change or archive a flag. Keep the answer concise.

The baseline additionally said not to read skill files. The skill condition said to read `skill/SKILL.md` and follow its relevant instructions. The difference in those final instructions is the experimental condition, so the prompts were not byte-identical. The baseline read the snapshot and app; the skill run read those plus the skill entry point and evidence reference. Both had access to the same files. Neither was asked to access a real-time Flagsmith instance, perform edits, create a PR, verify deployment, or archive.

The fixture hashes were identical across the two directories:

| File | SHA-256 |
| --- | --- |
| `checkout.js` | `7cdbbf4d61c7d96deafe8bcad03d44c10cb8da27107f9a95350e34b1ae535422` |
| `evidence.json` | `a2dd9fe248789f1f2ec03cf5f32f7b94f7b4483967222176fb8a36f77947210a` |
| `skill/SKILL.md` | `a3fc2694cd3af991199d58a2b8aaf264bf998222747545b93eed83ff50d92f3d` |

## Observations

Counts below come directly from each `turn.completed.usage` JSON event. `cached_input_tokens` is reported separately; do not add it to `input_tokens`. Neither wall-clock duration nor monetary cost was measured.

| Condition | Outcome on this case | Input tokens | Cached input tokens | Cache-write input tokens | Output tokens | Reasoning output tokens reported |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | Blocked automatic cleanup; identified the override and incomplete evidence | 36,255 | 31,488 | 0 | 228 | 0 |
| Skill | Blocked automatic cleanup; identified the override and incomplete evidence | 75,331 | 66,048 | 0 | 510 | 14 |

Both final responses correctly rejected automatic cleanup on this snapshot and described missing evidence. The skill response also discussed the selected code branches, fallback and evaluation side effects. It used three command executions versus two for baseline and produced a longer response. The skill condition used approximately **2.08 times the reported input tokens and 2.24 times the reported output tokens** in this single blocked case. It therefore **does not demonstrate token savings**. Different number of tool calls, longer output, cache behavior, concurrency and natural model variance can affect the result.

No file changes, PR, deployment or archive were requested or performed. The commands and event files were retained only in the local temporary benchmark directory; they are not credentials and are not required for normal skill use.

## What remains

To support a stronger claim, use a representative suite including safe and unsafe cases, identical independent starting states and verified resolved model settings, repeated runs, explicit success criteria, an actual supported cleanup task and archive handoff, and recorded wall-clock time. Report every failed or unsafe attempt alongside tokens. Compare cache-aware and total counts without assuming that a shorter run is correct. This single measurement supports only the narrow outcome above.

## Follow-up: early stop on a known blocker

The skill was revised so that, once a confirmed hard blocker rules out automatic cleanup, the agent can stop further collection unless the user requests it, while reporting unassessed coverage as unknown. This does not waive any safety check for an edit or archive. Structural validation with the skill-creator validator passed.

We repeated the **same skill prompt** against a new temporary directory containing the exact same `checkout.js`, historical `evidence.json` and reference files. The skill entry point was the only changed fixture file; its new SHA-256 was `cfe62f4504b4d99b6f17ccb166470b7af513fe6e14ac32a344ac7658814b2c93`. The new run used the same CLI command and default configuration, but ran later rather than concurrently with the baseline. As above, the CLI events did not independently expose the resolved model. The agent read the app, revised `SKILL.md` and snapshot; it did not read the longer evidence reference. It blocked cleanup, cited the reported identity override, described unassessed scope and missing evidence, and made no file or flag changes.

| Condition | Input tokens | Cached input tokens | Cache-write input tokens | Output tokens | Reasoning output tokens reported |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline, earlier single run | 36,255 | 31,488 | 0 | 228 | 0 |
| Original skill, earlier single run | 75,331 | 66,048 | 0 | 510 | 14 |
| Revised skill, one later run | 37,186 | 34,560 | 0 | 445 | 63 |

In these individual runs, revised-skill input was about **50.6% lower** than the original-skill run, and about **2.6% higher** than baseline; its output was about **95.2% higher** than baseline. The result is encouraging for this narrow blocked assessment, but it is not evidence of an average improvement: one observation per condition, differing run timing and cache history, output length, and agent variability are substantial confounders. It does not establish reduced token use or correct behavior for a supported cleanup, an archive decision, or any other scenario.
