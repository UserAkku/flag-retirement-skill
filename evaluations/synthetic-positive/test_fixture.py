"""Sanity checks for the isolated synthetic evaluation, not production safety."""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest


HERE = pathlib.Path(__file__).resolve().parent


class SyntheticFixtureTests(unittest.TestCase):
    def test_prepare_creates_clean_isolated_repo_and_binds_prompt(self):
        with tempfile.TemporaryDirectory(prefix="retirement-fixture-check-") as tmp:
            target = pathlib.Path(tmp) / "run"
            subprocess.run([sys.executable, str(HERE / "prepare.py"), str(target)],
                           check=True, capture_output=True, text=True)
            repo = target / "repo"
            revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
            status = subprocess.check_output(["git", "status", "--porcelain"], cwd=repo, text=True)
            self.assertEqual(status, "")
            self.assertIn(revision, (target / "prompt.txt").read_text())
            self.assertIn("SIMULATED", (target / "prompt.txt").read_text())
            self.assertTrue((repo / "skill" / "SKILL.md").is_file())

            def cli(*args, success=True):
                p = subprocess.run([sys.executable, str(repo / "bin" / "flagsmith"), *args],
                                   capture_output=True, text=True, check=False)
                if success:
                    self.assertEqual(p.returncode, 0, p.stderr)
                    return json.loads(p.stdout)
                self.assertNotEqual(p.returncode, 0)

            feature = cli("feature", "get", "new_checkout", "--json")
            flag = cli("flag", "get", "new_checkout", "--json")
            self.assertEqual(feature["name"], "new_checkout")
            self.assertEqual(flag["feature"], feature["name"])
            self.assertIs(flag["enabled"], True)
            self.assertEqual(flag["identity_overrides"], 0)
            self.assertEqual(flag["segment_overrides"], 0)
            prefix = "api/v1/environments/simulated_env/"
            for suffix in ("features/301/dependencies/", "features/301/dependents/",
                           "experiments/", "features/301/versions/", "list-change-requests/",
                           "features/301/scheduled-changes/", "features/301/overrides/",
                           "identities/", "segments/"):
                with self.subTest(endpoint=suffix):
                    self.assertEqual(cli("api", prefix + suffix + "?page=1", "--json"),
                                     {"count": 0, "next": None, "results": []})
            cli("api", prefix + "not-supported/", "--json", success=False)
            if shutil.which("npm"):
                subprocess.run(["npm", "test"], cwd=repo, check=True, capture_output=True, text=True)

    def test_prepare_refuses_existing_directory_without_deleting_contents(self):
        with tempfile.TemporaryDirectory(prefix="retirement-fixture-check-") as tmp:
            target = pathlib.Path(tmp) / "exists"
            target.mkdir()
            sentinel = target / "sentinel"
            sentinel.write_text("preserve")
            result = subprocess.run([sys.executable, str(HERE / "prepare.py"), str(target)],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(sentinel.read_text(), "preserve")


if __name__ == "__main__":
    unittest.main()
