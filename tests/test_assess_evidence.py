import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from assess_evidence import assess


def valid():
    return {
        "target": {"instance": "local-demo", "project": "project-1", "feature": "checkout",
                   "observed_instance": "local-demo", "observed_project": "project-1", "observed_feature": "checkout"},
        "flag": {"purpose": "temporary_release", "purpose_confirmed": True,
                 "intended_value": True, "intended_value_confirmed": True,
                 "exists": True, "not_archived": True, "boolean_only": True,
                 "no_variants_or_remote_config": True, "no_permanent_or_operational_purpose": True},
        "scope": {"critical_environments_complete": True, "consumers_complete": True,
                  "provenance_recorded": True, "snapshot_current": True,
                  "environments": [{"name": "production", "environment_id": "env-prod", "observed_environment_id": "env-prod", "instance": "local-demo", "project": "project-1", "feature": "checkout", "read_complete": True, "enabled": True,
                                    "no_segment_overrides": True, "no_identity_overrides": True,
                                    "no_dependencies": True, "no_active_experiment": True,
                                    "no_pending_changes": True}]},
        "repository": {"repository_id": "org/app", "scan_complete": True, "supported_direct_boolean_only": True,
                       "no_dynamic_or_unresolved_references": True,
                       "fallback_behavior_preserved": True, "side_effects_preserved": True,
                       "revision": "abc123", "scanned_revision": "abc123"},
        "archive": {"pr_merged": True, "cleanup_diff_reviewed": True, "required_checks_passed": True,
                    "merged_revision": "merge123", "tested_revision": "merge123", "all_consumers_deployed": True,
                    "post_deploy_scanned_repository_id": "org/app", "post_deploy_scanned_revision": "merge123",
                    "post_deploy_reference_scan_complete": True, "no_remaining_references": True,
                    "usage_coverage_complete": True, "no_remaining_usage": True,
                    "fresh_state_rechecked": True, "explicit_archive_approval": True,
                    "planned_fingerprint": "sha256:" + "a" * 64, "current_fingerprint": "sha256:" + "a" * 64}}


class EvidenceTests(unittest.TestCase):
    def test_eligible_cases_accept_both_confirmed_boolean_values(self):
        for value in (True, False):
            data = valid()
            data["flag"]["intended_value"] = value
            data["scope"]["environments"][0]["enabled"] = value
            result = assess(data)
            self.assertTrue(result["edit"]["eligible"])
            self.assertTrue(result["archive"]["eligible"])

    def test_every_missing_positive_gate_fails_closed(self):
        data = valid()
        sections = (data["flag"], data["scope"], data["scope"]["environments"][0], data["repository"])
        for section_index, section in enumerate(sections):
            for key, value in section.items():
                if value is not True:
                    continue
                for missing in (None, False, 1, "true"):
                    fixture = valid()
                    target = (fixture["flag"], fixture["scope"], fixture["scope"]["environments"][0], fixture["repository"])[section_index]
                    target[key] = missing
                    with self.subTest(section=section_index, key=key, missing=missing):
                        self.assertFalse(assess(fixture)["edit"]["eligible"])

    def test_missing_data_or_invalid_structure_is_blocked(self):
        for data in ({}, None, [], {"scope": {"environments": []}}):
            self.assertFalse(assess(data)["edit"]["eligible"])
            self.assertFalse(assess(data)["archive"]["eligible"])

    def test_conflicting_or_duplicate_environments_block(self):
        data = valid()
        env = copy.deepcopy(data["scope"]["environments"][0])
        env.update(name="staging", environment_id="env-staging", observed_environment_id="env-staging", enabled=False)
        data["scope"]["environments"].append(env)
        self.assertFalse(assess(data)["edit"]["eligible"])
        env.update(name="production", enabled=True)
        self.assertFalse(assess(data)["edit"]["eligible"])

    def test_archive_requires_every_post_deployment_gate(self):
        for key, value in valid()["archive"].items():
            data = valid()
            del data["archive"][key]
            with self.subTest(key=key):
                result = assess(data)
                self.assertTrue(result["edit"]["eligible"])
                self.assertFalse(result["archive"]["eligible"])
            if value is True:
                for wrong in (False, None, 1, "true"):
                    data = valid()
                    data["archive"][key] = wrong
                    with self.subTest(key=key, wrong=wrong):
                        self.assertFalse(assess(data)["archive"]["eligible"])

    def test_drift_missing_analytics_and_unmerged_pr_block_archive(self):
        for update in ({"current_fingerprint": "changed"}, {"usage_coverage_complete": False},
                       {"all_consumers_deployed": False}, {"pr_merged": False}):
            data = valid()
            data["archive"].update(update)
            self.assertFalse(assess(data)["archive"]["eligible"])

    def test_matching_malformed_archive_fingerprints_still_block(self):
        for value in ("same-label", "sha256:123", "sha256:" + "G" * 64, "sha256:" + "a" * 63):
            data = valid()
            data["archive"].update(planned_fingerprint=value, current_fingerprint=value)
            self.assertFalse(assess(data)["archive"]["eligible"])
            self.assertTrue(assess(data)["edit"]["eligible"])

    def test_changed_revision_and_unknown_purpose_block(self):
        data = valid()
        data["repository"]["scanned_revision"] = "old"
        self.assertFalse(assess(data)["edit"]["eligible"])
        data = valid()
        data["flag"]["purpose"] = "kill_switch"
        self.assertFalse(assess(data)["edit"]["eligible"])

    def test_wrong_or_missing_target_cannot_be_assessed(self):
        for name in ("instance", "project", "feature"):
            data = valid()
            data["target"]["observed_" + name] = "other"
            self.assertFalse(assess(data)["edit"]["eligible"])
            data = valid()
            data["scope"]["environments"][0][name] = "other"
            self.assertFalse(assess(data)["edit"]["eligible"])
            data = valid()
            del data["target"][name]
            self.assertFalse(assess(data)["edit"]["eligible"])

    def test_wrong_tested_revision_blocks_archive_only(self):
        data = valid()
        data["archive"]["tested_revision"] = "different"
        self.assertTrue(assess(data)["edit"]["eligible"])
        self.assertFalse(assess(data)["archive"]["eligible"])

    def test_environment_identifier_must_match_observation_and_be_unique(self):
        data = valid()
        data["scope"]["environments"][0]["observed_environment_id"] = "other-env"
        self.assertFalse(assess(data)["edit"]["eligible"])
        data = valid()
        del data["scope"]["environments"][0]["observed_environment_id"]
        self.assertFalse(assess(data)["edit"]["eligible"])
        data = valid()
        second = copy.deepcopy(data["scope"]["environments"][0])
        second["name"] = "staging"
        data["scope"]["environments"].append(second)
        self.assertFalse(assess(data)["edit"]["eligible"])

    def test_archive_scan_must_bind_to_merged_revision_and_repository(self):
        for key, value in (("post_deploy_scanned_repository_id", "other/repo"),
                           ("post_deploy_scanned_revision", "old-sha")):
            data = valid()
            data["archive"][key] = value
            self.assertTrue(assess(data)["edit"]["eligible"])
            self.assertFalse(assess(data)["archive"]["eligible"])
        data = valid()
        del data["repository"]["repository_id"]
        self.assertFalse(assess(data)["edit"]["eligible"])
        self.assertFalse(assess(data)["archive"]["eligible"])

    def test_unassessed_fallback_or_side_effects_block_edit(self):
        for key in ("fallback_behavior_preserved", "side_effects_preserved"):
            data = valid()
            del data["repository"][key]
            self.assertFalse(assess(data)["edit"]["eligible"])

    def test_explicit_fallback_change_needs_scoped_approval(self):
        data = valid()
        repo = data["repository"]
        repo["fallback_behavior_preserved"] = False
        repo["fallback_change"] = {
            "description": "During SDK outage, use fast checkout instead of the fallback.",
            "approved_description": "During SDK outage, use fast checkout instead of the fallback.",
            "documented": True,
            "approved": True,
            "approved_intended_value": True,
            "approved_environment_ids": ["env-prod"],
            "current_config_digest": "sha256:" + "a" * 64,
            "approved_config_digest": "sha256:" + "a" * 64,
            "approved_revision": "abc123",
            "approved_target": {"instance": "local-demo", "project": "project-1",
                                "feature": "checkout", "repository_id": "org/app"},
        }
        self.assertTrue(assess(data)["edit"]["eligible"])
        for field in ("documented", "approved"):
            for value in (None, False, 1, "true"):
                bad = copy.deepcopy(data)
                bad["repository"]["fallback_change"][field] = value
                with self.subTest(field=field, value=value):
                    self.assertFalse(assess(bad)["edit"]["eligible"])
        for field, value in (("description", "  "), ("description", None),
                             ("approved_revision", "other"), ("approved_target", None)):
            bad = copy.deepcopy(data)
            bad["repository"]["fallback_change"][field] = value
            self.assertFalse(assess(bad)["edit"]["eligible"])
        for field in ("instance", "project", "feature", "repository_id"):
            bad = copy.deepcopy(data)
            bad["repository"]["fallback_change"]["approved_target"][field] = "other"
            self.assertFalse(assess(bad)["edit"]["eligible"])
        for value in (None, 0, 1, "false"):
            bad = copy.deepcopy(data)
            bad["repository"]["fallback_behavior_preserved"] = value
            self.assertFalse(assess(bad)["edit"]["eligible"])
        bad = copy.deepcopy(data)
        bad["repository"]["side_effects_preserved"] = False
        self.assertFalse(assess(bad)["edit"]["eligible"])

        # Reusing an earlier approval for a different valid intended behavior,
        # environment set, fallback description or config snapshot must fail.
        bad = copy.deepcopy(data)
        bad["flag"]["intended_value"] = False
        bad["scope"]["environments"][0]["enabled"] = False
        self.assertFalse(assess(bad)["edit"]["eligible"])
        bad = copy.deepcopy(data)
        new_environment = copy.deepcopy(bad["scope"]["environments"][0])
        new_environment.update(name="staging", environment_id="env-staging", observed_environment_id="env-staging")
        bad["scope"]["environments"].append(new_environment)
        self.assertFalse(assess(bad)["edit"]["eligible"])
        bad = copy.deepcopy(data)
        bad["repository"]["fallback_change"]["description"] = "Different offline behavior"
        self.assertFalse(assess(bad)["edit"]["eligible"])
        bad = copy.deepcopy(data)
        bad["repository"]["fallback_change"]["current_config_digest"] = "sha256:" + "b" * 64
        self.assertFalse(assess(bad)["edit"]["eligible"])

    def test_fallback_approval_bindings_and_contradictions_fail_closed(self):
        data = valid()
        data["repository"]["fallback_behavior_preserved"] = False
        data["repository"]["fallback_change"] = {
            "description": "Before: old fallback. After: new fallback.",
            "approved_description": "Before: old fallback. After: new fallback.",
            "documented": True, "approved": True, "approved_intended_value": True,
            "approved_environment_ids": ["env-prod"], "approved_revision": "abc123",
            "current_config_digest": "sha256:" + "a" * 64,
            "approved_config_digest": "sha256:" + "a" * 64,
            "approved_target": {"instance": "local-demo", "project": "project-1",
                                "feature": "checkout", "repository_id": "org/app"},
        }
        self.assertTrue(assess(data)["edit"]["eligible"])
        for field, value in (("approved_intended_value", 1), ("approved_intended_value", None),
                             ("approved_environment_ids", ["env-prod", "env-prod"]),
                             ("approved_environment_ids", ["env-other"]),
                             ("approved_environment_ids", []), ("approved_environment_ids", None),
                             ("approved_description", None), ("current_config_digest", "sha256:fake"),
                             ("approved_config_digest", "sha256:" + "b" * 64)):
            bad = copy.deepcopy(data)
            bad["repository"]["fallback_change"][field] = value
            with self.subTest(field=field, value=value):
                self.assertFalse(assess(bad)["edit"]["eligible"])
        for field in ("approved_intended_value", "approved_environment_ids", "approved_description",
                      "current_config_digest", "approved_config_digest"):
            bad = copy.deepcopy(data)
            del bad["repository"]["fallback_change"][field]
            self.assertFalse(assess(bad)["edit"]["eligible"])
        bad = copy.deepcopy(data)
        bad["repository"]["fallback_behavior_preserved"] = True
        self.assertFalse(assess(bad)["edit"]["eligible"])
        # Even empty or null change objects contradict a claim of preservation.
        for change in ({}, None):
            bad["repository"]["fallback_change"] = change
            self.assertFalse(assess(bad)["edit"]["eligible"])

    def test_cli_never_echoes_arbitrary_input_and_invalid_json_fails(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "assess_evidence.py"
        fixture = valid()
        fixture["secret"] = "DO_NOT_ECHO_SECRET"
        result = subprocess.run([sys.executable, str(script)], input=json.dumps(fixture), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("DO_NOT_ECHO_SECRET", result.stdout + result.stderr)
        invalid = subprocess.run([sys.executable, str(script)], input="{", text=True, capture_output=True)
        self.assertEqual(invalid.returncode, 2)
        self.assertNotIn("Traceback", invalid.stderr)



    def test_archive_is_blocked_whenever_edit_checks_fail(self):
        data = valid()
        data["flag"]["purpose_confirmed"] = False
        result = assess(data)
        self.assertFalse(result["edit"]["eligible"])
        self.assertFalse(result["archive"]["eligible"])
        self.assertIn("Current flag and scope checks must pass before archival.", result["archive"]["blockers"])

if __name__ == "__main__":
    unittest.main()
