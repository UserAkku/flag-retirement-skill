#!/usr/bin/env python3
"""Conservative evidence checklist, not a Flagsmith client or safety guarantee.

The caller must gather and independently verify each claim. Read JSON from stdin;
print only fixed diagnostic messages, never the input (which may contain secrets).
See scripts/EVIDENCE.md for the required fields and their meaning.
"""
import json
import re
import sys


def assess(data):
    """Return independent edit and archival checklists; absent facts fail closed."""
    if not isinstance(data, dict):
        return {"edit": {"eligible": False, "blockers": ["Evidence must be a JSON object."]},
                "archive": {"eligible": False, "blockers": ["Evidence must be a JSON object."]}}

    edit = []
    def require(obj, field, expected, label, out=edit):
        # Identity, not truthiness/equality: 0 and 1 must not pass boolean gates.
        if not isinstance(obj, dict) or obj.get(field) is not expected:
            out.append(label)

    flag = data.get("flag")
    target = data.get("target")
    scope = data.get("scope")
    repo = data.get("repository")
    if not isinstance(flag, dict):
        flag = {}
    if not isinstance(target, dict):
        target = {}
    if not isinstance(scope, dict):
        scope = {}
    if not isinstance(repo, dict):
        repo = {}

    for field in ("instance", "project", "feature"):
        expected = target.get(field)
        observed = target.get("observed_" + field)
        if (not isinstance(expected, str) or not expected.strip() or
                not isinstance(observed, str) or expected != observed):
            edit.append("Requested and observed instance, project and feature identifiers must match.")
            break

    if flag.get("purpose") != "temporary_release":
        edit.append("Flag must be confirmed as a temporary release flag.")
    require(flag, "purpose_confirmed", True, "Flag purpose must be explicitly confirmed.")
    intended = flag.get("intended_value")
    if type(intended) is not bool:
        edit.append("Intended retained behavior must be an explicit boolean.")
    require(flag, "intended_value_confirmed", True, "Intended retained behavior must be explicitly confirmed.")
    for field, label in (
        ("exists", "Flag existence must be verified."),
        ("not_archived", "Flag must be confirmed not archived."),
        ("boolean_only", "Flag must be confirmed boolean-only."),
        ("no_variants_or_remote_config", "Variants and remote configuration must be ruled out."),
        ("no_permanent_or_operational_purpose", "Permanent and operational purposes must be ruled out."),
    ):
        require(flag, field, True, label)

    require(scope, "critical_environments_complete", True, "Critical environment inventory must be confirmed complete.")
    require(scope, "consumers_complete", True, "Consumer inventory must be confirmed complete.")
    require(scope, "provenance_recorded", True, "Evidence sources, scope and timestamps must be recorded.")
    require(scope, "snapshot_current", True, "Evidence freshness must be confirmed.")
    environments = scope.get("environments")
    if (not isinstance(environments, list) or not environments or
            any(not isinstance(x, dict) for x in environments)):
        edit.append("At least one fully inspected critical environment is required.")
        environments = []
    names = [e.get("name") for e in environments]
    if environments and (any(not isinstance(n, str) or not n.strip() for n in names) or len(set(n for n in names if isinstance(n, str))) != len(names)):
        edit.append("Environment names must be present and unique.")
    environment_ids = [e.get("environment_id") for e in environments]
    if environments and (any(not isinstance(n, str) or not n.strip() for n in environment_ids) or len(set(n for n in environment_ids if isinstance(n, str))) != len(environment_ids)):
        edit.append("Requested environment identifiers must be present and unique.")
    for env in environments:
        # Never include arbitrary environment names in output.
        if any(not isinstance(env.get(field), str) or not env[field].strip() or env[field] != target.get(field)
               for field in ("instance", "project", "feature")):
            edit.append("Every environment observation must be bound to the requested instance, project and feature.")
        env_id = env.get("environment_id")
        if (not isinstance(env_id, str) or not env_id.strip() or
                not isinstance(env.get("observed_environment_id"), str) or env_id != env.get("observed_environment_id")):
            edit.append("Requested and observed environment identifiers must match.")
        for field, label in (
            ("read_complete", "Environment inspection must be complete and paginated."),
            ("no_segment_overrides", "Segment overrides must be ruled out."),
            ("no_identity_overrides", "Identity overrides must be ruled out."),
            ("no_dependencies", "Inbound and outbound dependencies must be ruled out."),
            ("no_active_experiment", "Active experiments must be ruled out."),
            ("no_pending_changes", "Scheduled and pending changes must be ruled out."),
        ):
            require(env, field, True, label)
        if type(intended) is not bool or type(env.get("enabled")) is not bool or env["enabled"] is not intended:
            edit.append("Every critical environment must serve the confirmed boolean behavior.")

    require(repo, "scan_complete", True, "Repository scan coverage must be complete.")
    require(repo, "supported_direct_boolean_only", True, "Only supported direct boolean usage may be automatically changed.")
    require(repo, "no_dynamic_or_unresolved_references", True, "Dynamic and unresolved references must be ruled out.")
    fallback_preserved = repo.get("fallback_behavior_preserved")
    if fallback_preserved is True and "fallback_change" in repo:
        edit.append("A preserved fallback cannot also carry a fallback-change approval; resolve the contradictory evidence.")
    if fallback_preserved is not True:
        # Accept a changed fallback only as an explicit, narrowly bound human
        # decision. These fields are assertions; they do not authenticate approval.
        change = repo.get("fallback_change")
        approved_target = change.get("approved_target") if isinstance(change, dict) else None
        approved_revision = change.get("approved_revision") if isinstance(change, dict) else None
        revision = repo.get("revision")
        scoped = (isinstance(approved_target, dict) and
                  all(isinstance(target.get(field), str) and target[field].strip() and
                      approved_target.get(field) == target[field]
                      for field in ("instance", "project", "feature")) and
                  isinstance(repo.get("repository_id"), str) and repo["repository_id"].strip() and
                  approved_target.get("repository_id") == repo["repository_id"] and
                  isinstance(revision, str) and revision.strip() and approved_revision == revision)
        description = change.get("description") if isinstance(change, dict) else None
        approved_envs = change.get("approved_environment_ids") if isinstance(change, dict) else None
        current_digest = change.get("current_config_digest") if isinstance(change, dict) else None
        approved_digest = change.get("approved_config_digest") if isinstance(change, dict) else None
        exact_envs = (isinstance(approved_envs, list) and bool(approved_envs) and
                      all(isinstance(item, str) and item.strip() for item in approved_envs) and
                      len(set(approved_envs)) == len(approved_envs) and
                      len(approved_envs) == len(environment_ids) and
                      all(isinstance(item, str) and item.strip() for item in environment_ids) and
                      set(approved_envs) == set(environment_ids))
        config_bound = (isinstance(current_digest, str) and
                        re.fullmatch(r"sha256:[0-9a-f]{64}", current_digest) is not None and
                        approved_digest == current_digest)
        if not (fallback_preserved is False and isinstance(change, dict) and
                change.get("documented") is True and change.get("approved") is True and
                isinstance(description, str) and description.strip() and
                change.get("approved_description") == description and
                type(intended) is bool and change.get("approved_intended_value") is intended and
                exact_envs and config_bound and scoped):
            edit.append("SDK fallback must be preserved or a documented approval bound to the exact change, behavior, environments, config, target and revision must be supplied.")
    require(repo, "side_effects_preserved", True, "Relevant evaluation and branch side effects must be assessed and preserved.")
    repository_id = repo.get("repository_id")
    if not isinstance(repository_id, str) or not repository_id.strip():
        edit.append("Repository identity must be specified.")
    revision = repo.get("revision")
    if not isinstance(revision, str) or not revision.strip() or revision != repo.get("scanned_revision"):
        edit.append("Scanned repository revision must match the intended revision.")

    archive = []
    state = data.get("archive") if isinstance(data.get("archive"), dict) else {}
    # Eligibility for archival is stricter and includes all current edit checks.
    if edit:
        archive.append("Current flag and scope checks must pass before archival.")
    for field, label in (
        ("pr_merged", "Cleanup PR merge must be verified."),
        ("cleanup_diff_reviewed", "Cleanup diff review must be verified."),
        ("required_checks_passed", "Required cleanup checks must have passed."),
        ("all_consumers_deployed", "Deployment to all declared consumers must be verified."),
        ("post_deploy_reference_scan_complete", "Post-deployment reference coverage must be complete."),
        ("no_remaining_references", "No remaining references must be verified within declared scope."),
        ("usage_coverage_complete", "Usage evidence coverage must be verified; missing analytics is unknown."),
        ("no_remaining_usage", "No remaining usage must be established from covered evidence."),
        ("fresh_state_rechecked", "Current flag state must be freshly rechecked."),
        ("explicit_archive_approval", "Explicit archive approval is required."),
    ):
        require(state, field, True, label, archive)
    old_fp, new_fp = state.get("planned_fingerprint"), state.get("current_fingerprint")
    if not isinstance(old_fp, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", old_fp) is None or old_fp != new_fp:
        archive.append("Flag state fingerprint is missing or changed; reassess.")
    merged, tested = state.get("merged_revision"), state.get("tested_revision")
    if not isinstance(merged, str) or not merged.strip() or merged != tested:
        archive.append("Verified test revision must match the merged cleanup revision.")
    if (not isinstance(repository_id, str) or not repository_id.strip() or
            state.get("post_deploy_scanned_repository_id") != repository_id):
        archive.append("Post-deployment scan must target the same repository.")
    if not isinstance(merged, str) or not merged.strip() or state.get("post_deploy_scanned_revision") != merged:
        archive.append("Post-deployment scan must match the verified merged revision.")

    # Repeated environment failures are a single useful diagnostic, not a leak of names.
    edit = list(dict.fromkeys(edit))
    archive = list(dict.fromkeys(archive))
    return {"edit": {"eligible": not edit, "blockers": edit},
            "archive": {"eligible": not archive, "blockers": archive},
            "notice": "Conditional checklist only: the caller must verify the truth, scope, freshness and provenance of every input; this tool does not contact Flagsmith or prove safety."}


def main():
    try:
        data = json.load(sys.stdin)
    except (ValueError, UnicodeError):
        print(json.dumps({"error": "Invalid JSON input."}))
        return 2
    result = assess(data)
    print(json.dumps(result, indent=2))
    return 0 if result["edit"]["eligible"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
