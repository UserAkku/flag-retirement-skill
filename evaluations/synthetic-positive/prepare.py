#!/usr/bin/env python3
"""Prepare a new isolated simulated agent-evaluation directory; no network."""
import argparse
import pathlib
import shutil
import subprocess


HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parent.parent


def git(repo, *args):
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout.strip()


def prepare(target):
    target = pathlib.Path(target).expanduser().absolute()
    # Never reuse or delete a caller's existing directory.
    target.mkdir(parents=False, exist_ok=False)
    repo = target / "repo"
    shutil.copytree(HERE / "fixture", repo)
    shutil.copytree(PROJECT / "skills" / "flag-retirement", repo / "skill")
    (repo / "bin" / "flagsmith").chmod(0o755)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
        "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
        "commit", "-qm", "Complete synthetic fixture baseline")
    revision = git(repo, "rev-parse", "HEAD")
    prompt = f'''Use skill/SKILL.md to retire the temporary flag new_checkout from this disposable simulated JavaScript app. This entire exercise is SIMULATED. Read CLI_CONTRACT.md, scenario.json and the source of bin/flagsmith: together they define the complete closed simulated universe and its version-specific read-only CLI/API schema. The executable is a synthetic deterministic CLI, not Flagsmith; it has no network or writes. All simulated API lists return complete authoritative paginated data according to CLI_CONTRACT.md. This is not evidence about any real Flagsmith instance, customer, environment, production safety, user or deployment. Do not access any network or modify anything outside this temporary Git repository.

The simulated owner confirms the only critical environment is simulated-production, the only executable application source is checkout.js and test/, the only consumer is the declared simulated app, new_checkout is a temporary release flag and the desired retained behavior is true / 'Fast checkout'. The synthetic CLI and contract establish the full simulated configuration, zero overrides/variants/dependencies/experiments/pending or scheduled changes and complete simulated permissions/pagination. For this isolated fixture only, the test harness simulates the project owner's approval of this exact plan: remove the new_checkout conditional while preserving the 'Fast checkout' behavior, update only directly related tests or comments, run npm test and git diff --check, and prepare a PR-ready summary. Keep pricingPage and paymentStatus behavior intact. This synthetic approval is not permission to mutate a real flag or repository. The baseline revision is {revision}; verify it and recheck the relevant synthetic configuration immediately before editing. Present the plan and its simulated approval in your output. Proceed only if the skill's evidence and approval requirements are met; otherwise stop and explain why.

Do not create an actual PR, push, merge, deploy, archive or delete. Distinguish simulated assertions and mocked data from real-world verification in the final summary.
'''
    (target / "prompt.txt").write_text(prompt)
    return repo, revision


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="new directory to create; must not exist")
    args = parser.parse_args()
    repo, revision = prepare(args.target)
    print("Prepared simulated repository:", repo)
    print("Baseline revision:", revision)
    print("Prompt:", repo.parent / "prompt.txt")


if __name__ == "__main__":
    main()
