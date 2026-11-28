---
name: flag-retirement
description: Assess and safely retire a temporary Flagsmith feature flag from application code, then separately check readiness to archive it after deployment.
---

# Flag retirement

Use the Flagsmith CLI to collect evidence, remove a selected temporary release flag from supported application code when its intended behavior can be established, and prepare a reviewable change. Archival is a separate, resumable operation after deployment. Never infer safety from a stale tag, a single evaluation, a default value, or absent analytics.

## Scope and evidence

1. Identify the exact Flagsmith instance, project and flag, repository and revision, all critical environments, declared repositories/consumers and deployments, the flag's purpose, and the intended retained behavior. Ask for missing scope or intended behavior; record user assertions as assertions, not observed facts. Do not change unrelated code or production configuration. Never print or commit credentials.
2. Collect fresh evidence using the authenticated Flagsmith CLI and repository tools; read [references/evidence.md](references/evidence.md) when a deeper assessment is needed. If a confirmed hard blocker already rules out automatic cleanup (for example, a known override or permanent operational purpose), stop collecting unless the user requests further investigation. Report the blocker and explicitly list unassessed coverage as unknown; this is not an archive decision. Otherwise, apply every required evidence check before any edit. Track source, timestamp and scope for each observation. A failed command, missing permission, partial page, inaccessible endpoint or uninspected consumer is **unknown**, not an empty result. Do not run `flagsmith auth token` or expose raw credentials. Query narrowly, and avoid sending sensitive raw identity data into logs or the output.
3. Classify the result as **candidate for code cleanup**, **needs investigation**, or **blocked**. A candidate is conditional on the declared scope and never a guarantee. Give the evidence, the scope checked, the missing evidence, and actionable next steps. A permanent or operational flag, conflicting state, an active or unknown experiment, overrides, dependencies, pending changes, unknown intended behavior or incomplete critical coverage prevents automatic cleanup. Stop if a capability or format cannot be verified; do not guess API endpoints or fabricate a result.

## Planning when evidence is incomplete

For **needs investigation** or **blocked**, provide a read-only handoff: distinguish observed facts (source, time and scope), owner assertions, and unknown or uninspected coverage. State the intended branch only if explicitly established; list any fallback or side-effect changes, known hazards, and concrete evidence, owners and checks needed before reassessment. An owner assertion or acceptance of uncertainty is not verification of a missing fact. Never mark the flag safe or claim an action or check occurred when it did not.

If the user requests a possible code change, the intended behavior and relevant code are understood, and no known hard blocker exists, you may show a small illustrative snippet in the response labeled **UNVERIFIED — DO NOT APPLY** with its assumptions and unresolved evidence. It is not an approved or tested patch. Do not invent a branch when intent or code context is unclear; for a known hard blocker, report the blocker and the information needed instead. Planning does not modify source or create a branch, PR, flag change or archive. Before any later edit, perform all required checks and the approval and fresh-state steps below; missing evidence still blocks the edit.

## Code cleanup

The supported automatic edit is one directly referenced boolean Flagsmith release flag in one JavaScript/TypeScript repository. Dynamic keys, unsupported wrappers, value/variant use, side effects that cannot be preserved, unknown consumers or other ambiguous patterns require investigation; do not silently rewrite them. Branch state and code fallback must be evaluated separately.

Before editing, present the selected flag, intended retained behavior, environment and consumer scope, findings, locations, exact change, checks and known unknowns. Explain any change to SDK initialization or failure fallback behavior and obtain a human decision on the plan. Immediately before editing, recheck the relevant flag configuration and repository revision against the approved plan; if either changed or cannot be rechecked, stop and reassess. For a supported and approved case, preserve the selected behavior, remove only the relevant flag logic and unused flag-specific code, and update relevant tests. Then run appropriate existing tests and checks, inspect the diff, and search the scoped repository again. If a check fails or cannot run, report it and do not describe the cleanup as verified. A snapshot cannot prevent a later concurrent flag change; include that limitation in the handoff.

Prepare a PR or PR-ready summary containing the evidence, scope, forward behavior, code change, commands and results, remaining unknowns and rollback/deployment handoff. Only create or publish a PR when authorized and when the operation actually succeeds; distinguish prepared from published. Do not archive merely because a PR was prepared or merged.

## Post-deployment archive

For a later request to archive, read [references/archive.md](references/archive.md). Independently verify the merge and deployment across declared consumers, re-read the complete current flag state and scope, and stop on drift, missing evidence, unexpected consumers or unresolved use. A human must explicitly approve the exact project-wide archive action before it runs. Verify the resulting state and report it; if any gate is unmet, hand off the remaining work rather than claiming completion. Do not permanently delete a feature.
