import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from collect_flagsmith import collect, override_count, valid_api_url


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.cli = Path(self.dir.name) / "fake-cli"
        self.cli.write_text("#!" + sys.executable + "\n" +
                            "import os,sys\n" +
                            "kind = sys.argv[-3]\n" +
                            "sys.stderr.write(os.environ.get('FAKE_SECRET',''))\n" +
                            "print(os.environ['FAKE_FEATURE'] if kind == 'feature' else os.environ['FAKE_FLAG'])\n")
        self.cli.chmod(0o700)
        self.env = {"PATH": os.environ.get("PATH", ""), "FLAG_RETIREMENT_CLI": str(self.cli),
                    "FLAGSMITH_API_URL": "http://localhost:8000", "FLAGSMITH_PROJECT": "sample",
                    "FLAGSMITH_ENVIRONMENT": "SDK_KEY_MUST_NOT_LEAK", "FAKE_SECRET": "MUST_NOT_LEAK",
                    "FAKE_FEATURE": json.dumps({"id": 123, "name": "test_flag", "unused": "MUST_NOT_LEAK"}),
                    "FAKE_FLAG": json.dumps({"feature": "test_flag", "enabled": True, "identity_overrides": 2, "segment_overrides": 0,
                                             "unused": "MUST_NOT_LEAK"})}

    def test_positive_count_is_blocker_and_output_is_sanitized(self):
        result = collect("test_flag", self.env)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["observations"]["reported_identity_overrides_count"], 2)
        self.assertTrue(any("nonzero" in b for b in result["blockers"]))
        self.assertIn("inbound and outbound dependencies", result["unknown"])
        self.assertNotIn("MUST_NOT_LEAK", json.dumps(result))
        self.assertNotIn("SDK_KEY", json.dumps(result))
        self.assertNotIn("test_flag", json.dumps(result))

    def test_zero_count_does_not_certify_absence_or_readiness(self):
        self.env["FAKE_FLAG"] = json.dumps({"feature": "test_flag", "enabled": True, "identity_overrides": 0, "segment_overrides": []})
        result = collect("test_flag", self.env)
        self.assertEqual(result["observations"]["reported_identity_overrides_count"], 0)
        self.assertTrue(any("do not establish" in item for item in result["blockers"]))
        self.assertNotIn("eligible", result)

    def test_unknown_and_unsupported_values_are_not_interpreted_as_zero(self):
        self.env["FAKE_FLAG"] = json.dumps({"feature": "test_flag", "enabled": "true", "identity_overrides": {"results": []}})
        result = collect("test_flag", self.env)
        self.assertIn("identity_overrides count", result["unknown"])
        self.assertIn("selected environment default enabled state", result["unknown"])
        self.assertNotIn("reported_identity_overrides_count", result["observations"])
        for value in (None, True, "0", -1, {}, {"count": True}):
            self.assertIsNone(override_count(value))

    def test_mismatch_or_bad_response_stops_without_echo(self):
        self.env["FAKE_FEATURE"] = json.dumps({"name": "OTHER_MUST_NOT_LEAK"})
        result = collect("test_flag", self.env)
        self.assertEqual(result["status"], "unavailable")
        self.assertNotIn("MUST_NOT_LEAK", json.dumps(result))
        self.env["FAKE_FEATURE"] = "not json MUST_NOT_LEAK"
        self.assertEqual(collect("test_flag", self.env)["status"], "unavailable")

    def test_flag_target_must_match_feature_response(self):
        for wrong in ("other", 124, {"name": "other"}, {"name": "test_flag", "id": 124}, None, {}):
            self.env["FAKE_FLAG"] = json.dumps({"feature": wrong, "enabled": True})
            with self.subTest(wrong=wrong):
                self.assertEqual(collect("test_flag", self.env)["status"], "unavailable")
        for correct in ("test_flag", 123, {"name": "test_flag", "id": 123}):
            self.env["FAKE_FLAG"] = json.dumps({"feature": correct, "enabled": True})
            with self.subTest(correct=correct):
                self.assertEqual(collect("test_flag", self.env)["status"], "partial")

    def test_inputs_are_explicit_and_restrict_unsafe_urls(self):
        for value in ("https://host.example", "http://localhost:8000", "http://127.0.0.1:8000"):
            self.assertTrue(valid_api_url(value))
        for value in ("", "http://host.example", "https://x:y@host.example", "https://host.example/?token=foo"):
            self.assertFalse(valid_api_url(value))
        self.assertEqual(collect("--help", self.env)["status"], "unavailable")
        self.env["FLAGSMITH_ENVIRONMENT"] = ""
        self.assertEqual(collect("test_flag", self.env)["status"], "unavailable")

    def test_cli_failure_and_timeout_are_sanitized(self):
        self.cli.write_text("#!" + sys.executable + "\nimport sys\nsys.stderr.write('MUST_NOT_LEAK')\nsys.exit(7)\n")
        result = collect("test_flag", self.env)
        self.assertEqual(result["status"], "unavailable")
        self.assertNotIn("MUST_NOT_LEAK", json.dumps(result))
        self.cli.write_text("#!" + sys.executable + "\nimport time\ntime.sleep(1)\n")
        result = collect("test_flag", self.env, timeout=0.01)
        self.assertEqual(result["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
