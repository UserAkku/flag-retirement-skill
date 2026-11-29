"""Recreate a historical merged sandbox release, without SDK keys or fixed ports."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import selectors
import subprocess
import tempfile
import urllib.request


def verify(root, requested_revision):
    revision = subprocess.check_output(['git', 'rev-parse', requested_revision + '^{commit}'], cwd=root, text=True).strip()
    source = subprocess.check_output(['git', 'show', revision + ':evaluations/cloud-controlled/app.mjs'], cwd=root)
    if any(term in source for term in (b'checkout_release_demo', b'flagsmith', b'hasFeature')):
        raise RuntimeError('Release still references a flag/SDK; check stopped.')
    rows = []
    # No proxy or unrelated listener may supply a successful local readback.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with tempfile.TemporaryDirectory(prefix='retirement-release-') as temp:
        app = Path(temp) / 'app.mjs'
        app.write_bytes(source)
        launcher = Path(temp) / 'launch.mjs'
        launcher.write_text("import { start } from './app.mjs';\n"
                            "const server = await start({port: 0, revision: process.env.DEPLOYED_REVISION});\n"
                            "console.log(JSON.stringify({port: server.address().port}));\n"
                            "for (const signal of ['SIGTERM','SIGINT']) process.once(signal, () => server.close(() => process.exit(0)));\n")
        processes = []
        try:
            for label in ('Development', 'Production'):
                env = {k: v for k, v in os.environ.items() if 'FLAGSMITH' not in k.upper() and k not in {'SANDBOX_ENVIRONMENT', 'NODE_OPTIONS', 'NODE_PATH'}}
                env['DEPLOYED_REVISION'] = revision
                process = subprocess.Popen(['node', str(launcher)], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                processes.append(process)
                with selectors.DefaultSelector() as selector:
                    selector.register(process.stdout, selectors.EVENT_READ)
                    if not selector.select(timeout=10):
                        raise RuntimeError('Release did not report its own listening port.')
                    line = process.stdout.readline()
                if process.poll() is not None:
                    raise RuntimeError('Release process exited before readback.')
                port = json.loads(line).get('port')
                if type(port) is not int or not 1 <= port <= 65535:
                    raise RuntimeError('Invalid release listener.')
                with opener.open(f'http://127.0.0.1:{port}/', timeout=5) as response:
                    result = json.load(response)
                if result != {'checkout': 'Fast checkout', 'revision': revision}:
                    raise RuntimeError('Behavior/revision readback mismatch.')
                rows.append({'environment': label, 'address': f'127.0.0.1:{port}', 'http_response': result,
                             'source_sha256': hashlib.sha256(source).hexdigest()})
        finally:
            for process in processes:
                if process.poll() is None:
                    process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
                process.stdout.close()
                process.stderr.close()
    return {'kind': 'Local test release only, not production', 'source': 'Exact Git object at verified merge revision',
            'consumers': rows, 'all_processes_stopped': True, 'sdk_credentials_required': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', required=True)
    parser.add_argument('--revision', required=True)
    args = parser.parse_args()
    print(json.dumps(verify(Path(args.root).resolve(), args.revision), indent=2))
