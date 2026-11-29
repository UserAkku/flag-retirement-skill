"""Verify the historical merged sandbox release without SDK keys or network clients."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('--root', required=True)
parser.add_argument('--revision', required=True)
args = parser.parse_args()
root = Path(args.root).resolve()
revision = subprocess.check_output(['git', 'rev-parse', args.revision + '^{commit}'], cwd=root, text=True).strip()
source = subprocess.check_output(['git', 'show', revision + ':evaluations/cloud-controlled/app.mjs'], cwd=root)
if b'checkout_release_demo' in source or b'flagsmith' in source or b'hasFeature' in source:
    raise SystemExit('Release still references a flag/SDK; check stopped.')
rows = []
with tempfile.TemporaryDirectory(prefix='retirement-release-') as temp:
    app = Path(temp) / 'app.mjs'
    app.write_bytes(source)
    processes = []
    try:
        for label, port in [('Development', 4281), ('Production', 4282)]:
            # Remove inherited keys: the retired application must run without them.
            env = {k: v for k, v in os.environ.items() if 'FLAGSMITH' not in k and k != 'SANDBOX_ENVIRONMENT'}
            env.update(PORT=str(port), DEPLOYED_REVISION=revision)
            process = subprocess.Popen(['node', str(app)], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            processes.append(process)
            for attempt in range(60):
                if process.poll() is not None:
                    raise RuntimeError('Release process exited, possibly because a test port is busy.')
                try:
                    with urllib.request.urlopen(f'http://127.0.0.1:{port}/', timeout=1) as response:
                        result = json.load(response)
                    break
                except OSError:
                    time.sleep(0.1)
            else:
                raise RuntimeError('Release did not start.')
            if result != {'checkout': 'Fast checkout', 'revision': revision}:
                raise RuntimeError('Behavior/revision readback mismatch.')
            rows.append({'environment': label, 'address': f'127.0.0.1:{port}', 'http_response': result,
                         'source_sha256': hashlib.sha256(source).hexdigest()})
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
            process.wait(timeout=10)
print(json.dumps({'kind': 'Local test release only, not production', 'source': 'Exact Git object at verified merge revision',
                  'consumers': rows, 'all_processes_stopped': True, 'sdk_credentials_required': False}, indent=2))
