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
        "flag": {"purpose": "temporary_release", "purpose_confirmed": True,
                 "intended_value": True, "intended_value_confirmed": True,
                 "exists": True, "not_archived": True, "boolean_only": True,
                 "no_variants_or_remote_config": True, "no_permanent_or_operational_purpose": True},
        "scope": {"critical_environments_complete": True, "consumers_complete": True,
                  "provenance_recorded": True, "snapshot_current": True,
                  "environments": [{"name": "production", "read_complete": True, "enabled": True,
                                    "no_segment_overrides": True, "no_identity_overrides": True,
                                    "no_dependencies": True, "no_active_experiment": True,
                                    "no_pending_changes": True}]},
        "repository": {"scan_complete": True, "supported_direct_boolean_only": True,
                       "no_dynamic_or_unresolved_references": True,
                       "revision": "abc123", "scanned_revision": "abc123"},
        "archive": {"pr_merged": True, "all_consumers_deployed": True,
                    "post_deploy_reference_scan_complete": True, "no_remaining_references": True,
                    "usage_coverage_complete": True, "no_remaining_usage": True,
                    "fresh_state_rechecked": True, "explicit_archive_approval": True,
                    "planned_fingerprint": "sha256:123", "current_fingerprint": "sha256:123"}}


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
        env.update(name="staging", enabled=False)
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

    def test_changed_revision_and_unknown_purpose_block(self):
        data = valid()
        data["repository"]["scanned_revision"] = "old"
        self.assertFalse(assess(data)["edit"]["eligible"])
        data = valid()
        data["flag"]["purpose"] = "kill_switch"
        self.assertFalse(assess(data)["edit"]["eligible"])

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


if __name__ == "__main__":
    unittest.main()
