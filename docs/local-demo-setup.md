# Reproduce the local Flagsmith demo

This guide is for a **new disposable local instance** only. It reproduces the CLI/SDK integration and the identity-override blocker, not a complete live retirement, PR, deployment or archive workflow. The project previously tested the Compose configuration from Flagsmith source revision `5369ece3ff3aefbd021d2496f82a7ce0e9cd04d6`, Flagsmith image digest `sha256:48905c664152d8ae2c843ec9cee72ff197e7caff6e91b959bb851a235915ea35`, and CLI `v2.0.0`; see [integration results](integration-results.md). Image/digest availability and Docker platform support may change.

The Compose transformation and configuration syntax were checked, but this exact guide has not yet been followed end-to-end from a fresh machine; the dashboard onboarding and key-creation steps have not been independently verified. UI labels and access requirements may differ.

The vendor Compose file contains **demo-only default secrets** and a fixed Postgres container name. Bind ports to loopback as below; do not expose this instance to a network or use it for real data. Use synthetic identities. This is not a production deployment guide.

## Prerequisites and isolation

Use Docker with Compose v2, Python 3, Node.js 20+, Git and Flagsmith CLI v2.0.0. The [official CLI installation instructions](https://docs.flagsmith.com/integrating-with-flagsmith/CLI) and [local setup guide](https://docs.flagsmith.com/getting-started/run-locally-with-a-coding-agent) describe vendor installation and prerequisites. The vendor recommends at least 4 GB of Docker memory.

Check ports 8000 and 8001 are free and check for an existing `flagsmith_postgres` container. On macOS/Linux with `lsof`:

```sh
docker info
docker compose version
lsof -nP -iTCP:8000 -iTCP:8001 -sTCP:LISTEN || true
docker ps -a --filter 'name=^/flagsmith_postgres$' --format '{{.Names}}'
```

If a port or the fixed container name is in use, stop here and resolve the conflict with its owner. Do not stop, delete or reuse an unrelated service or its data. A Compose project name alone does not isolate the vendor's fixed container name. If `lsof` is unavailable, use your operating system's equivalent port check.

## Start the pinned, loopback-bound instance

The following commands create a **new temporary directory outside the repository**. `curl` retrieves the official Compose file from the tested source revision. The Python step verifies the expected file shape before pinning the image and limiting both published ports to `127.0.0.1`.

```sh
FLAG_RETIREMENT_DEMO_DIR="$(mktemp -d)"
cd "$FLAG_RETIREMENT_DEMO_DIR"
curl -fsSL 'https://raw.githubusercontent.com/Flagsmith/flagsmith/5369ece3ff3aefbd021d2496f82a7ce0e9cd04d6/docker-compose.yml' -o compose.yaml
python3 - <<'PY'
from pathlib import Path
p = Path('compose.yaml')
s = p.read_text()
changes = [
    ('- 8000:8000', '- 127.0.0.1:8000:8000', 1),
    ('- 8001:8000', '- 127.0.0.1:8001:8000', 1),
    ('docker.flagsmith.com/flagsmith/flagsmith:latest',
     'docker.flagsmith.com/flagsmith/flagsmith@sha256:48905c664152d8ae2c843ec9cee72ff197e7caff6e91b959bb851a235915ea35', 3),
]
for old, new, count in changes:
    if s.count(old) != count:
        raise SystemExit('Unexpected Compose file shape; inspect before running.')
    s = s.replace(old, new)
p.write_text(s)
PY
```

If the download or Python step failed, stop; do not start Compose. If raw GitHub download is unavailable and GitHub CLI is authenticated, the same file can be retrieved without changing its contents with:

```sh
gh api 'repos/Flagsmith/flagsmith/contents/docker-compose.yml?ref=5369ece3ff3aefbd021d2496f82a7ce0e9cd04d6' \
  -H 'Accept: application/vnd.github.raw+json' > compose.yaml
```

Run the Python pinning step above **after** that download and before `compose up`. Only after it succeeds, verify the bindings again before starting:

```sh
python3 - <<'PY' && docker compose -p flag-retirement-demo -f compose.yaml config -q && docker compose -p flag-retirement-demo -f compose.yaml up -d
from pathlib import Path
s = Path('compose.yaml').read_text()
assert s.count('- 127.0.0.1:8000:8000') == 1
assert s.count('- 127.0.0.1:8001:8000') == 1
assert s.count('docker.flagsmith.com/flagsmith/flagsmith@sha256:48905c664152d8ae2c843ec9cee72ff197e7caff6e91b959bb851a235915ea35') == 3
PY
docker compose -p flag-retirement-demo -f compose.yaml ps -a
curl --fail --silent --show-error http://localhost:8000/health/liveness/
```

Wait for the health endpoint to succeed and the one-off `migrate-db` service to exit with code 0 before continuing. If image download, binding, migration or health checks fail, investigate and stop; do not connect the demo to another instance as a workaround.

## Create a disposable project and configure the CLI

Open `http://localhost:8000` locally. Use the initial onboarding screen to create a new local administrator, organisation and project; select its **Development** environment. The [Flagsmith quickstart](https://docs.flagsmith.com/getting-started/quick-start) describes projects, environments and flags. Create a new local organisation API key via **Organisation settings → API Access → Create API Key** as described in [Flagsmith authentication](https://docs.flagsmith.com/integrating-with-flagsmith/flagsmith-api-overview/management-api/authentication). Copy the Development **client-side SDK environment key** from its Environment Settings separately. A management key and SDK key are not interchangeable.

Do not put either key in a repository, chat, recording or a literal shell command. The following interactive commands read the keys without echoing input and set them only in this shell. Turn off shell tracing first. Enter the local project ID or name when prompted; use only the keys just created on this disposable instance.

```sh
set +x
export FLAGSMITH_API_URL='http://localhost:8000'
printf 'Local organisation API key (hidden): '
read -r -s FLAGSMITH_API_KEY_localhost_8000
printf '\nDevelopment client-side SDK key (hidden): '
read -r -s FLAGSMITH_ENVIRONMENT
printf '\nLocal project ID or name: '
read -r FLAGSMITH_PROJECT
export FLAGSMITH_API_KEY_localhost_8000 FLAGSMITH_ENVIRONMENT FLAGSMITH_PROJECT
flagsmith --version
flagsmith project list
```

The CLI inherits these environment variables; on self-hosted instances it uses the host-scoped management-key name shown above. `FLAGSMITH_ENVIRONMENT` is the selected SDK environment identifier. Some CLI calls pass the environment identifier as a process argument; see [collector.md](collector.md). Do not record credential prompts or paste their contents into logs. The CLI version, account permissions and local configuration determine which operations succeed; stop on errors rather than assuming data is complete.

## Seed only the local demo flags

After verifying the selected project and Development environment point to the new local instance, create these **new test flags**:

```sh
flagsmith feature create new_checkout --enabled
flagsmith feature create targeted_pricing --enabled
flagsmith feature create payments_enabled --enabled
```

To make the unsafe-case identity override used in the live smoke test, first register a synthetic identity via the local SDK endpoint, then disable `targeted_pricing` only for that identity. The key is taken from the environment, not printed or embedded in the command:

```sh
python3 - <<'PY'
import json, os, urllib.request
req = urllib.request.Request(
    'http://localhost:8000/api/v1/identities/',
    data=json.dumps({'identifier': 'retirement-test-user'}).encode(),
    headers={'Content-Type': 'application/json',
             'X-Environment-Key': os.environ['FLAGSMITH_ENVIRONMENT']},
)
with urllib.request.urlopen(req, timeout=20) as response:
    if response.status != 200:
        raise SystemExit('Local identity request failed')
print('Created or retrieved the synthetic local identity.')
PY
flagsmith flag update targeted_pricing --identifier retirement-test-user --disable --yes
```

These commands deliberately mutate only your disposable local project. The update uses `--yes` to confirm that specific test override; remove it if you prefer the CLI's interactive confirmation. An identity override is a blocker signal, not evidence that every other override or user has been inspected.

## Run the real CLI and SDK checks

Change back to the root of this cloned repository in the **same shell**, preserving the temporary environment variables. Run:

```sh
python3 scripts/collect_flagsmith.py targeted_pricing --extended
export FLAG_RETIREMENT_LIVE_CLI=1
python3 -m unittest discover -s tests -p 'test_live_flagsmith_cli.py' -v
```

The collector should report a nonzero identity-override count as a blocker while keeping other coverage unknown. If it does not, treat that as a failed demonstration. The test does not create flags, edit code or prove production safety. It requires both `new_checkout` and `targeted_pricing` enabled by default and the targeted override above; see [CLI live test](cli-live-test.md).

For a live SDK check, install the demo's pinned dependencies and pass the same **client-side SDK key**, never the management key:

```sh
cd demo
npm ci
export FLAGSMITH_DEMO_ENVIRONMENT_KEY="$FLAGSMITH_ENVIRONMENT"
export FLAGSMITH_DEMO_API_URL='http://localhost:8000/api/v1/'
npm run test:live
```

The SDK test initializes the real SDK and compares the demo's output with returned flag states. It does not perform retirement or verify complete targeting, consumers or deployment. See [demo/README.md](../demo/README.md) for the optional local browser interface and [demo-runbook.md](demo-runbook.md) for the recording outline.

## Stop without deleting data

From `"$FLAG_RETIREMENT_DEMO_DIR"`, stop the **named test Compose project** and clear the variables from the current shell:

```sh
cd "$FLAG_RETIREMENT_DEMO_DIR"
docker compose -p flag-retirement-demo -f compose.yaml down
unset FLAGSMITH_API_KEY_localhost_8000 FLAGSMITH_ENVIRONMENT FLAGSMITH_PROJECT
unset FLAGSMITH_API_URL FLAG_RETIREMENT_LIVE_CLI FLAGSMITH_DEMO_ENVIRONMENT_KEY FLAGSMITH_DEMO_API_URL
```

This leaves the named project's data volume in place. Removing volumes destroys its data and should be a separate deliberate action after verifying the exact project and data. Delete any separate temporary credential files you created by your own method; this guide does not create one.
