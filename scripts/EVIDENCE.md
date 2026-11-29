# Evidence checklist contract

`python3 scripts/assess_evidence.py < evidence.json` reads a single JSON object from stdin and emits a fixed-message JSON checklist. Exit code is 0 if the **edit** checklist has no blockers, 1 if it does, and 2 for invalid JSON. Archive eligibility must be read separately from `archive.eligible`; edit success does not imply archive eligibility.

**This tool does not call Flagsmith, inspect code, validate timestamps, check PRs, calculate fingerprints, verify any claim, or guarantee safe removal.** Its results are conditional on accurate inputs independently collected from a trusted CLI/API, repository and deployment system. Evidence can change between collection and action. A coding agent must retain source, timestamp, scope, revision, raw results (securely) and the reasoning behind every claim. Never store secrets in evidence files, prompts or logs.

Every gate requires JSON `true` exactly; absent, `null`, `false`, `1`, or a string fails closed. Input schema:

```json
{
  "target": {
    "instance": "local-demo",
    "project": "project-1",
    "feature": "checkout",
    "observed_instance": "local-demo",
    "observed_project": "project-1",
    "observed_feature": "checkout"
  },
  "flag": {
    "purpose": "temporary_release",
    "purpose_confirmed": true,
    "intended_value": true,
    "intended_value_confirmed": true,
    "exists": true,
    "not_archived": true,
    "boolean_only": true,
    "no_variants_or_remote_config": true,
    "no_permanent_or_operational_purpose": true
  },
  "scope": {
    "critical_environments_complete": true,
    "consumers_complete": true,
    "provenance_recorded": true,
    "snapshot_current": true,
    "environments": [{
      "name": "production",
      "environment_id": "env-prod",
      "observed_environment_id": "env-prod",
      "instance": "local-demo",
      "project": "project-1",
      "feature": "checkout",
      "read_complete": true,
      "enabled": true,
      "no_segment_overrides": true,
      "no_identity_overrides": true,
      "no_dependencies": true,
      "no_active_experiment": true,
      "no_pending_changes": true
    }]
  },
  "repository": {
    "repository_id": "example-org/example-app",
    "scan_complete": true,
    "supported_direct_boolean_only": true,
    "no_dynamic_or_unresolved_references": true,
    "fallback_behavior_preserved": true,
    "side_effects_preserved": true,
    "revision": "example-commit",
    "scanned_revision": "example-commit"
  },
  "archive": {
    "pr_merged": true,
    "cleanup_diff_reviewed": true,
    "required_checks_passed": true,
    "merged_revision": "example-merge-commit",
    "tested_revision": "example-merge-commit",
    "all_consumers_deployed": true,
    "post_deploy_scanned_repository_id": "example-org/example-app",
    "post_deploy_scanned_revision": "example-merge-commit",
    "post_deploy_reference_scan_complete": true,
    "no_remaining_references": true,
    "usage_coverage_complete": true,
    "no_remaining_usage": true,
    "fresh_state_rechecked": true,
    "explicit_archive_approval": true,
    "planned_fingerprint": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "current_fingerprint": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  }
}
```

This is an illustrative shape only, not real evidence. In particular:

- `purpose` and `intended_value` are human-confirmed declarations, not inferences from a stale label. `enabled` is the observed `hasFeature` result only after all targeting and other behavioral complications are ruled out. All declared critical environments must agree with the intended boolean.
- `target` binds requested and observed instance/project/feature strings. Each environment observation repeats these identifiers and binds `environment_id` to `observed_environment_id`; requested environment IDs must be unique. This catches mismatched input fields only; it does not verify actual API provenance or make strings authoritative.
- `critical_environments_complete`, `consumers_complete`, `scan_complete` and `read_complete` assert actual coverage, including permissions, pagination, all relevant environments, branches, repositories and deployments as appropriate. Missing access is unknown. The helper cannot verify inventories or an undeclared environment.
- `provenance_recorded` and `snapshot_current` assert the caller recorded and checked actual sources, timestamps and scope. The helper does not inspect or validate those records. Do not set these merely because a local file exists.
- `no_dependencies` covers both inbound and outbound dependencies. Flagsmith-specific checks require verified CLI/API compatibility; unavailable checks are unknown. `no_pending_changes` includes scheduled and pending changes. An empty list must not be inferred from failed or incomplete queries.
- `supported_direct_boolean_only` and `no_dynamic_or_unresolved_references` are assertions based on inspection, not a claim that text search catches every usage. Inspect SDK fallback/offline paths and evaluation/branch side effects; unknowns block the edit. `side_effects_preserved` must be true. `fallback_behavior_preserved` must either be true, or be explicitly false with the separately documented and approved change described below. The helper cannot verify any of those claims. The pre-edit revision must equal the actual scanned code snapshot.
- `usage_coverage_complete` and `no_remaining_usage` require positive evidence with adequate telemetry coverage and a suitable observation window. Disabled, delayed or absent analytics cannot establish zero usage. There may be no way to establish these for some teams; archive must then remain blocked.
- Fingerprints must come from a canonical digest of all relevant freshly re-read flag settings and scope, not an arbitrary matching label. The helper requires the sha256: prefix and 64 lowercase hexadecimal digits, then compares strings. It cannot confirm fingerprint quality or freshness.
- Archive authorization must follow actual merge and verified deployments, a fresh state check and a separate explicit human decision. This checklist never performs archival. Flagsmith archive is project-wide and does not prove applications stopped receiving/using the flag.
- `cleanup_diff_reviewed` and `required_checks_passed` require independently verified reviewer/check results for the merged cleanup revision. This conservative helper requires `tested_revision` to match `merged_revision` exactly. If CI only tested a pre-merge SHA, or equivalence cannot be demonstrated by testing the merge commit, report the checks as unavailable and stop instead of inventing an identity match.
- The post-deployment scan must bind `post_deploy_scanned_repository_id` to the selected repository and `post_deploy_scanned_revision` to the verified merge revision. This intentionally conservative rule blocks newer descendant commits unless they are separately verified and the workflow adapted; matching strings are not proof that the scan actually ran or that all deployed consumers match. The pre-edit scan revision can differ from the merged cleanup revision.

For a pre-cleanup assessment omit `archive` or leave its fields unknown; archival remains blocked. Rebuild fresh evidence after deployment before considering archival. Verify the helper and skill using `python3 -m unittest discover -s tests -v`.

## Explicitly accepted fallback change

If cleanup intentionally changes the offline/SDK fallback behavior, present the exact old and new behavior and impact to a human and obtain an explicit decision for this feature, repository and code revision. Record that decision outside this checklist. Then, and only then, set `fallback_behavior_preserved` to **false** and add this illustrative object inside `repository`:

```json
"fallback_change": {
  "description": "Describe exactly how the outage fallback changes and who is affected.",
  "approved_description": "Describe exactly how the outage fallback changes and who is affected.",
  "documented": true,
  "approved": true,
  "approved_intended_value": true,
  "approved_environment_ids": ["env-prod"],
  "current_config_digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "approved_config_digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "approved_revision": "example-commit",
  "approved_target": {
    "instance": "local-demo",
    "project": "project-1",
    "feature": "checkout",
    "repository_id": "example-org/example-app"
  }
}
```

The helper requires exact matches for the non-empty approved description, intended boolean, complete set of unique critical environment IDs, configuration snapshot digest, target, repository and revision. Both config digest strings must have the `sha256:` prefix and 64 lowercase hexadecimal digits. Build the current digest from a canonical, freshly retrieved representation of **all** flag configuration and targeting for every declared critical environment, including overrides, dependencies, scheduled changes and experiments; the approved digest must be the same snapshot the human reviewed. The repeated `a` characters above are only a schema illustration and must never be used as real evidence.

If fallback is preserved, omit `fallback_change` entirely; including it is contradictory and blocks the edit. A missing, malformed, mismatched or changed binding blocks the edit. The helper only checks the shape and comparisons: it cannot calculate or verify configuration digests, authenticate the approver, validate the description, confirm consent, or verify the actual code behavior. Do not infer approval from a broad request or set these fields merely to bypass the gate. Any changed target, revision, intended behavior, environment set, fallback description or configuration snapshot requires a fresh assessment and appropriate renewed approval.
