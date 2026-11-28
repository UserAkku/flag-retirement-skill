"""Opt-in, read-only smoke test against an isolated local Flagsmith instance."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import urlsplit


def override_count(value):
    """Only accept documented count-like shapes; never infer from arbitrary JSON."""
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, list):
        return len(value)
    if isinstance(value, dict) and type(value.get("count")) is int and value["count"] >= 0:
        return value["count"]
    raise ValueError("Unsupported identity_overrides shape")


def local_api(value):
    try:
        url = urlsplit(value)
        return (url.scheme in ("http", "https") and url.hostname in ("localhost", "127.0.0.1", "::1")
                and not url.username and not url.password and not url.query and not url.fragment)
    except ValueError:
        return False


class OverrideCountTests(unittest.TestCase):
    def test_explicit_count_shapes(self):
        self.assertEqual(override_count(2), 2)
        self.assertEqual(override_count([{}, {}]), 2)
        self.assertEqual(override_count({"count": 2}), 2)
        for value in (None, False, True, -1, "2", {}, {"count": "2"}, {"value": 5}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                override_count(value)

    def test_local_endpoint_validation(self):
        for url in ("http://localhost:8000", "http://127.0.0.1:8000", "http://[::1]:8000"):
            self.assertTrue(local_api(url))
        for url in ("", "https://example.com", "http://user:secret@localhost", "http://localhost/?secret=1", "file:///tmp/file"):
            self.assertFalse(local_api(url))


@unittest.skipUnless(os.environ.get("FLAG_RETIREMENT_LIVE_CLI") == "1", "Live CLI test requires explicit opt-in")
class LiveFlagsmithCLITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        url = os.environ.get("FLAGSMITH_API_URL", "")
        if not local_api(url):
            raise AssertionError("Live CLI test requires a local-only FLAGSMITH_API_URL without credentials or query parameters")
        if not os.environ.get("FLAGSMITH_PROJECT") or not os.environ.get("FLAGSMITH_ENVIRONMENT"):
            raise AssertionError("Set FLAGSMITH_PROJECT and FLAGSMITH_ENVIRONMENT for the disposable demo")
        cli = os.environ.get("FLAG_RETIREMENT_CLI", "flagsmith")
        cls.cli = shutil.which(cli)
        if not cls.cli:
            raise AssertionError("Flagsmith CLI not found; configure FLAG_RETIREMENT_CLI")

    def get(self, kind, name):
        # Do not print command output, exception details, environment or credentials.
        # --no-input prevents browser/auth prompts. These are read-only operations.
        try:
            result = subprocess.run([self.cli, "--no-input", "--json", "--api-url", os.environ["FLAGSMITH_API_URL"],
                                     "--project", os.environ["FLAGSMITH_PROJECT"], "--environment", os.environ["FLAGSMITH_ENVIRONMENT"],
                                     kind, "get", name],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    text=True, timeout=30, check=False)
        except (OSError, subprocess.TimeoutExpired):
            self.fail("Flagsmith CLI could not complete the read-only request")
        self.assertTrue(result.returncode == 0, "Flagsmith CLI request failed; check local configuration and permissions")
        try:
            data = json.loads(result.stdout)
        except (TypeError, json.JSONDecodeError):
            self.fail("Flagsmith CLI returned invalid JSON")
        self.assertTrue(isinstance(data, dict), "Flagsmith CLI returned an unexpected JSON shape")
        return data

    def test_demo_flags_and_targeted_override(self):
        # These fixture names are intentionally fixed; do not permit arbitrary flag names.
        for name in ("new_checkout", "targeted_pricing"):
            feature = self.get("feature", name)
            self.assertTrue(feature.get("name") == name, "Feature name did not match the requested demo flag")
            flag = self.get("flag", name)
            self.assertTrue(flag.get("enabled") is True, "Expected the demo flag default to be enabled")
            if name == "targeted_pricing":
                try:
                    count = override_count(flag.get("identity_overrides"))
                except ValueError:
                    self.fail("Flag output did not contain a supported identity-overrides count")
                self.assertGreater(count, 0, "Expected at least one identity override for the unsafe demo flag")

    def test_collector_reads_flags_without_claiming_safety(self):
        collector = Path(__file__).resolve().parents[1] / "scripts" / "collect_flagsmith.py"
        for name in ("new_checkout", "targeted_pricing"):
            with self.subTest(scenario="ordinary" if name == "new_checkout" else "targeted"):
                try:
                    env = dict(os.environ, FLAG_RETIREMENT_CLI=self.cli)
                    run = subprocess.run([sys.executable, str(collector), name, "--extended"], env=env, stdin=subprocess.DEVNULL,
                                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=70, check=False)
                except (OSError, subprocess.TimeoutExpired):
                    self.fail("Live collector process did not complete")
                self.assertTrue(run.returncode == 0, "Live collector failed; check local configuration privately")
                # CLI and application secrets must not appear even in error output.
                for key, value in env.items():
                    if key.startswith("FLAGSMITH_") and ("TOKEN" in key or "API_KEY" in key or key == "FLAGSMITH_ENVIRONMENT") and value:
                        self.assertTrue(value not in run.stdout and value not in run.stderr,
                                        "Sensitive environment value appeared in collector output")
                try:
                    result = json.loads(run.stdout)
                except (TypeError, json.JSONDecodeError):
                    self.fail("Live collector returned invalid JSON")
                self.assertTrue(isinstance(result, dict) and result.get("status") == "partial", "Expected a partial observation")
                self.assertTrue("eligible" not in result, "Collector must not claim cleanup eligibility")
                unknown = result.get("unknown")
                self.assertTrue(isinstance(unknown, list) and "inbound and outbound dependencies" in unknown,
                                "Collector must disclose uninspected dependencies")
                blockers = result.get("blockers")
                self.assertTrue(isinstance(blockers, list) and len(blockers) > 0,
                                "Collector must report the incomplete evidence blocker")
                self.assertTrue(type(result.get("observations", {}).get("reported_target_experiments_count")) is int,
                                "Expected a paginated experiment count from the local demo")
                for direction in ("dependencies", "dependents"):
                    self.assertTrue("returned live " + direction + " count" in unknown,
                                    "Local dependency response lacks explicit pagination metadata and must remain unknown")
                if name == "targeted_pricing":
                    count = result.get("observations", {}).get("reported_identity_overrides_count")
                    self.assertTrue(type(count) is int and count > 0, "Expected a nonzero reported identity override")
                    self.assertTrue(any("nonzero" in item for item in blockers), "Expected a positive-override blocker")


if __name__ == "__main__":
    unittest.main()
