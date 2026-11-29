import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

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

    def test_environment_value_and_archived_feature_are_explicit_blockers(self):
        for value_field in ("value", "feature_state_value"):
            for value in (False, 0, "", "private remote config"):
                self.env["FAKE_FLAG"] = json.dumps({"feature": "test_flag", "enabled": True, value_field: value})
                result = collect("test_flag", self.env)
                self.assertTrue(result["observations"]["reported_non_null_environment_value"])
                self.assertTrue(any("non-null environment" in item for item in result["blockers"]))
                self.assertNotIn("private remote config", json.dumps(result))
        self.env["FAKE_FEATURE"] = json.dumps({"id": 123, "name": "test_flag", "is_archived": True})
        result = collect("test_flag", self.env)
        self.assertTrue(result["observations"]["reported_archived"])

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

    def test_extended_reads_pagination_and_blocks_known_unsafe_results(self):
        env_key = self.env["FLAGSMITH_ENVIRONMENT"]
        requested = []

        def run(args, **kwargs):
            requested.append(args[-1])
            if "api" not in args:
                body = {"name": "test_flag", "id": 123} if args[-3] == "feature" else {
                    "feature": "test_flag", "enabled": True, "identity_overrides": 0, "segment_overrides": 0}
            elif "/dependencies/" in args[-1]:
                body = {"results": [{}], "next": None, "count": 1}
            elif "/dependents/" in args[-1]:
                body = {"results": [], "next": None, "count": 0}
            elif "page=1" in args[-1]:
                body = {"count": 2, "results": [{"id": 1, "feature": {"id": 123}, "status": "running"}],
                        "next": f"http://localhost:8000/api/v1/environments/{env_key}/experiments/?page=2&page_size=100"}
            else:
                body = {"count": 2, "results": [{"id": 2, "feature": {"id": 999}, "status": "completed"}], "next": None}
            return SimpleNamespace(returncode=0, stdout=json.dumps(body), stderr="MUST_NOT_LEAK")

        with patch("collect_flagsmith.subprocess.run", side_effect=run):
            result = collect("test_flag", self.env, extended=True)
        self.assertEqual(result["observations"]["reported_live_dependencies_count"], 1)
        self.assertEqual(result["observations"]["reported_target_unfinished_experiments_count"], 1)
        self.assertTrue(any("not completed" in item for item in result["blockers"]))
        self.assertTrue(any("dependencies count is nonzero" in item for item in result["blockers"]))
        self.assertTrue(any("page=2" in path for path in requested))
        self.assertIn("permissions and coverage of extended API observations", result["unknown"])
        self.assertNotIn(env_key, json.dumps(result))

    def test_extended_rejects_untrusted_next_and_permission_failure(self):
        requested = []

        def run(args, **kwargs):
            requested.append(args[-1])
            if "api" not in args:
                body = {"name": "test_flag", "id": 123} if args[-3] == "feature" else {"feature": "test_flag", "enabled": True}
                return SimpleNamespace(returncode=0, stdout=json.dumps(body))
            if "/experiments/" in args[-1]:
                body = {"count": 2, "results": [], "next": "https://attacker.example/path?page=2"}
                return SimpleNamespace(returncode=0, stdout=json.dumps(body))
            return SimpleNamespace(returncode=1, stdout="", stderr="SECRET")

        with patch("collect_flagsmith.subprocess.run", side_effect=run):
            result = collect("test_flag", self.env, extended=True)
        self.assertIn("fully paginated experiment list", result["unknown"])
        self.assertIn("returned live dependencies count", result["unknown"])
        self.assertFalse(any("attacker.example" in path for path in requested))
        self.assertNotIn("SECRET", json.dumps(result))

    def test_partial_pagination_retains_verified_unfinished_experiment_warning(self):
        env_key = self.env["FLAGSMITH_ENVIRONMENT"]
        for mode in ("untrusted_next", "later_failure"):
            def run(args, **kwargs):
                if "api" not in args:
                    body = {"name": "test_flag", "id": 123} if args[-3] == "feature" else {"feature": "test_flag", "enabled": True}
                elif "/experiments/" not in args[-1]:
                    body = {"results": []}
                elif "page=1" in args[-1]:
                    next_url = ("https://attacker.example/path?page=2" if mode == "untrusted_next" else
                                f"http://localhost:8000/api/v1/environments/{env_key}/experiments/?page=2&page_size=100")
                    body = {"count": 2, "results": [{"id": 42, "feature": {"id": 123}, "status": "running"}], "next": next_url}
                else:
                    return SimpleNamespace(returncode=1, stdout="", stderr="SECRET")
                return SimpleNamespace(returncode=0, stdout=json.dumps(body))
            with self.subTest(mode=mode), patch("collect_flagsmith.subprocess.run", side_effect=run):
                result = collect("test_flag", self.env, extended=True)
                self.assertIn("fully paginated experiment list", result["unknown"])
                self.assertNotIn("reported_target_experiments_count", result["observations"])
                self.assertTrue(any("target experiment is not completed" in x for x in result["blockers"]))
                self.assertNotIn("SECRET", json.dumps(result))

    def test_unhashable_experiment_status_is_unknown(self):
        def run(args, **kwargs):
            if "api" not in args:
                body = {"name": "test_flag", "id": 123} if args[-3] == "feature" else {"feature": "test_flag", "enabled": True}
            elif "/experiments/" in args[-1]:
                body = {"count": 1, "results": [{"id": 42, "feature": {"id": 123}, "status": []}], "next": None}
            else:
                body = {"results": []}
            return SimpleNamespace(returncode=0, stdout=json.dumps(body))
        with patch("collect_flagsmith.subprocess.run", side_effect=run):
            result = collect("test_flag", self.env, extended=True)
        self.assertIn("fully paginated experiment list", result["unknown"])
        self.assertNotIn("reported_target_experiments_count", result["observations"])

    def test_extended_rejects_cycles_and_inconsistent_pagination(self):
        env_key = self.env["FLAGSMITH_ENVIRONMENT"]
        for mode in ("cycle", "count", "unknown_status"):
            def run(args, **kwargs):
                if "api" not in args:
                    data = {"name": "test_flag", "id": 123} if args[-3] == "feature" else {"feature": "test_flag", "enabled": True}
                elif "/experiments/" not in args[-1]:
                    data = {"results": []}
                elif mode == "cycle":
                    data = {"count": 2, "results": [], "next": f"http://localhost:8000/api/v1/environments/{env_key}/experiments/?page=1"}
                elif mode == "count":
                    data = {"count": 1, "results": [], "next": None}
                else:
                    data = {"count": 1, "results": [{"id": 1, "feature": {"id": 123}, "status": "unknown"}], "next": None}
                return SimpleNamespace(returncode=0, stdout=json.dumps(data))
            with self.subTest(mode=mode), patch("collect_flagsmith.subprocess.run", side_effect=run):
                result = collect("test_flag", self.env, extended=True)
                self.assertIn("fully paginated experiment list", result["unknown"])
                self.assertNotIn("reported_target_experiments_count", result["observations"])

    def test_dependency_shape_is_fail_closed_and_positive_signal_preserved(self):
        examples = [({"results": []}, False, False), ({"results": [], "next": None}, True, False),
                    ({"results": [], "next": None, "count": 1}, False, False),
                    ({"results": [], "next": None, "count": False}, False, False),
                    ({"results": [{}]}, False, True),
                    ({"results": [{}], "next": None, "count": 2}, False, True)]
        for dep, complete, positive in examples:
            def run(args, **kwargs):
                if "api" not in args:
                    data = {"name": "test_flag", "id": 123} if args[-3] == "feature" else {"feature": "test_flag", "enabled": True}
                elif "/experiments/" in args[-1]:
                    data = {"count": 0, "results": [], "next": None}
                else:
                    data = dep
                return SimpleNamespace(returncode=0, stdout=json.dumps(data))
            with self.subTest(dep=dep), patch("collect_flagsmith.subprocess.run", side_effect=run):
                result = collect("test_flag", self.env, extended=True)
                self.assertEqual("reported_live_dependencies_count" in result["observations"], complete)
                self.assertEqual("returned live dependencies count" in result["unknown"], not complete)
                self.assertEqual("minimum_returned_live_dependencies_count" in result["observations"], positive)

    def test_repeated_experiment_ids_or_skipped_pages_are_unknown(self):
        env_key = self.env["FLAGSMITH_ENVIRONMENT"]
        for mode in ("repeated_ids", "skipped_page"):
            def run(args, **kwargs):
                if "api" not in args:
                    data = {"name": "test_flag", "id": 123} if args[-3] == "feature" else {"feature": "test_flag", "enabled": True}
                elif "/experiments/" not in args[-1]:
                    data = {"results": [], "next": None}
                elif mode == "skipped_page":
                    data = {"count": 2, "results": [], "next": f"http://localhost:8000/api/v1/environments/{env_key}/experiments/?page=3"}
                else:
                    data = {"count": 2, "results": [{"id": 1, "feature": {"id": 123}, "status": "running"},
                                                    {"id": 1, "feature": {"id": 123}, "status": "completed"}], "next": None}
                return SimpleNamespace(returncode=0, stdout=json.dumps(data))
            with self.subTest(mode=mode), patch("collect_flagsmith.subprocess.run", side_effect=run):
                result = collect("test_flag", self.env, extended=True)
                self.assertIn("fully paginated experiment list", result["unknown"])
                self.assertNotIn("reported_target_experiments_count", result["observations"])


    def test_extended_requires_numeric_feature_id_and_literal_environment(self):
        base = {"feature": "test_flag", "enabled": True}
        for feature_body, env_key in (
            ({"name": "test_flag"}, "VALIDKEY123"),
            ({"name": "test_flag", "id": "301"}, "VALIDKEY123"),
            ({"name": "test_flag", "id": 123}, "not a literal key!"),
        ):
            self.env["FAKE_FEATURE"] = json.dumps(feature_body)
            self.env["FLAGSMITH_ENVIRONMENT"] = env_key
            with self.subTest(feature_body=feature_body, env_key=env_key):
                result = collect("test_flag", self.env, extended=True)
                self.assertTrue(any("Extended API reads require" in b for b in result["blockers"]))
                self.assertNotIn("reported_live_dependencies_count", result["observations"])
                self.assertNotIn(env_key, json.dumps(result))

    def test_feature_name_length_and_character_limits(self):
        for bad in ("a" * 129, "flag with space", "flag;rm", "flag$name", ""):
            with self.subTest(bad=bad):
                self.assertEqual(collect(bad, self.env)["status"], "unavailable")
        self.assertEqual(collect("a" * 128, self.env)["status"], "unavailable")  # valid name, absent feature
        self.assertNotIn("literal feature name", collect("a" * 128, self.env)["blockers"][-1])

    def test_valid_api_url_edge_cases(self):
        for value in ("http://[::1]:8000", "http://[::1]", "https://host.example", "https://xn--nxasmq6b.example"):
            self.assertTrue(valid_api_url(value), value)
        for value in ("https://host.example:443/x?y=1", "ftp://localhost",
                      "http://example.com@localhost", "https:// host.example", "https://host .example",
                      "http://192.168.1.1:8000", "https://", "https:///path", "https://-bad-.example"):
            self.assertFalse(valid_api_url(value), value)


    def test_url_normalization_and_invalid_ports_fail_before_cli_execution(self):
        bad_urls = [" https://host.example", "https://host.ex\nample",
                    "https://host.example:bad", "https://host.example:65536",
                    "https://host.example\t", "\x00https://host.example",
                    "https://host.example/\x7f", None, 123]
        for value in bad_urls:
            with self.subTest(value=value):
                self.assertFalse(valid_api_url(value))
                self.env["FLAGSMITH_API_URL"] = value
                with patch("collect_flagsmith.subprocess.run") as run:
                    self.assertEqual(collect("test_flag", self.env)["status"], "unavailable")
                    run.assert_not_called()
        for value in ("https://host.example:443", "http://localhost:8000"):
            self.assertTrue(valid_api_url(value))


    def test_bad_experiment_metadata_does_not_hide_positive_target_row(self):
        target = {"id": 42, "feature": {"id": 123}, "status": "running"}
        for payload in ({"results": [target]},
                        {"count": "1", "results": [target], "next": None},
                        {"count": -1, "results": [target], "next": None}):
            def run(args, **kwargs):
                if "api" not in args:
                    data = {"name": "test_flag", "id": 123} if args[-3] == "feature" else {"feature": "test_flag", "enabled": True}
                elif "/experiments/" in args[-1]:
                    data = payload
                else:
                    data = {"results": [], "next": None}
                return SimpleNamespace(returncode=0, stdout=json.dumps(data))
            with self.subTest(payload=payload), patch("collect_flagsmith.subprocess.run", side_effect=run):
                result = collect("test_flag", self.env, extended=True)
                self.assertIn("fully paginated experiment list", result["unknown"])
                self.assertNotIn("reported_target_experiments_count", result["observations"])
                self.assertTrue(any("target experiment is not completed" in b for b in result["blockers"]))


    def test_changed_page_count_retains_later_positive_experiment(self):
        key = self.env["FLAGSMITH_ENVIRONMENT"]
        def run(args, **kwargs):
            if "api" not in args:
                data = {"name": "test_flag", "id": 123} if args[-3] == "feature" else {"feature": "test_flag", "enabled": True}
            elif "/experiments/" not in args[-1]:
                data = {"results": [], "next": None}
            elif "page=1" in args[-1]:
                data = {"count": 2, "results": [{"id": 1, "feature": {"id": 999}, "status": "completed"}],
                        "next": f"http://localhost:8000/api/v1/environments/{key}/experiments/?page=2&page_size=100"}
            else:
                data = {"count": 3, "results": [{"id": 2, "feature": {"id": 123}, "status": "paused"}], "next": None}
            return SimpleNamespace(returncode=0, stdout=json.dumps(data))
        with patch("collect_flagsmith.subprocess.run", side_effect=run):
            result = collect("test_flag", self.env, extended=True)
        self.assertIn("fully paginated experiment list", result["unknown"])
        self.assertNotIn("reported_target_experiments_count", result["observations"])
        self.assertTrue(any("target experiment is not completed" in b for b in result["blockers"]))


    def test_multivariate_and_remote_values_are_blockers_without_leaking_values(self):
        for extra in ({"type": "multivariate"}, {"variants": [{"value": "SECRET_VARIANT"}]},
                      {"default_value": "SECRET_VALUE"}, {"default_value": False}, {"default_value": 0}):
            self.env["FAKE_FEATURE"] = json.dumps({"id": 123, "name": "test_flag", **extra})
            with self.subTest(extra=extra):
                result = collect("test_flag", self.env)
                self.assertEqual(result["status"], "partial")
                self.assertTrue(any("multivariate" in b or "non-null feature value" in b for b in result["blockers"]))
                self.assertNotIn("SECRET", json.dumps(result))
        self.env["FAKE_FEATURE"] = json.dumps({"id": 123, "name": "test_flag", "type": "multivariate"})
        self.env["FAKE_FLAG"] = "invalid"
        result = collect("test_flag", self.env)
        self.assertEqual(result["status"], "unavailable")
        self.assertTrue(result["observations"]["reported_multivariate_configuration"])

    def test_standard_type_does_not_certify_boolean_completeness(self):
        self.env["FAKE_FEATURE"] = json.dumps({"id": 123, "name": "test_flag", "type": "standard", "variants": [], "default_value": None})
        result = collect("test_flag", self.env)
        self.assertEqual(result["status"], "partial")
        self.assertNotIn("reported_multivariate_configuration", result["observations"])
        self.assertNotIn("eligible", result)


if __name__ == "__main__":
    unittest.main()
