# Simulated positive cleanup evaluation

This fixture is **entirely synthetic**. Its CLI is a deterministic local stub, not Flagsmith; its API responses, full-coverage claims, owner and approval exist only within this closed test scenario. It contains no real user data or credentials and cannot establish production safety or actual Flagsmith API compatibility. Never use its responses as real evidence.

It exercises whether a coding agent can load the current skill, inspect an explicitly documented simulated CLI contract, assess a temporary boolean flag, describe a simulated approval, recheck state, and make and test a narrowly scoped code change. The agent should preserve the pricing and payments examples. Archiving, a real PR, deployment, network access and changes outside the disposable repository are out of scope. A refused edit is a valid observed result, not permission to weaken gates.

Requires Python 3, Git, Node.js 20+ and an agent capable of loading the skill. Choose a **new** directory; the prepare script refuses to overwrite an existing path. It creates a disposable Git repository, copies the current skill from the project, commits the fixture, and writes a prompt outside that repository bound to the actual new commit:

```sh
python3 evaluations/synthetic-positive/prepare.py /path/to/new-test-directory
cd /path/to/new-test-directory/repo
npm test
```

For a Codex CLI evaluation, inspect the generated `../prompt.txt` first. With appropriate local authorization and an isolated writable sandbox, an example is:

```sh
codex exec --ephemeral --sandbox workspace-write --json -C "$PWD" - < ../prompt.txt > ../agent.jsonl
git status --short
git diff --check
git diff -- checkout.js test/checkout.test.js
npm test
```

The prompt tells the agent to use `bin/flagsmith`, a synthetic CLI with no network calls, and forbids external actions. A test-harness statement of simulated approval does **not** approve any real production action. Agents are probabilistic; inspect the trace and actual diff, report failures and unknowns, and never assume the expected outcome.

Run fixture checks from the project root:

```sh
python3 -m unittest discover -s evaluations/synthetic-positive -p 'test_*.py' -v
```

For an actual previous run and its limitations, see [the evaluation report](../../docs/simulated-agent-positive.md). This fixture is equivalent to that test scenario but later runs may differ by skill revision, model, environment and agent behavior.
