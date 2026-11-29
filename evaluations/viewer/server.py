"""Local-only evidence viewer. No credentials, package installs, or flag mutations."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
BASE = '1fa1950dcd8f87af5b814b6241ff838a4a0459ea'
MERGE = '9cfb1b0249c545549a28749acfac2ca2ae4e1bbf'
PORT = int(os.environ.get('VIEWER_PORT', '4290'))


def command(kind):
    if kind == 'diff':
        return ['git', 'diff', BASE, MERGE, '--', 'evaluations/cloud-controlled/app.mjs']
    if kind == 'tests':
        return ['node', '--test', 'evaluations/cloud-controlled/app.test.mjs']
    if kind == 'release':
        return [sys.executable, str(Path(__file__).with_name('verify_release.py')),
                '--root', str(ROOT), '--revision', MERGE]
    return None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.path != '/':
            self.send_error(404)
            return
        self.reply(Path(__file__).with_name('index.html').read_bytes(), 'text/html; charset=utf-8')

    def do_POST(self):
        # Avoid cross-origin pages triggering local command execution.
        if self.headers.get('Origin') != f'http://127.0.0.1:{PORT}':
            self.send_error(403)
            return
        cmd = command(self.path.removeprefix('/run/')) if self.path.startswith('/run/') else None
        if cmd is None:
            self.send_error(404)
            return
        try:
            result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)
            payload = {'code': result.returncode, 'output': result.stdout + result.stderr}
        except (OSError, subprocess.TimeoutExpired):
            payload = {'code': 1, 'output': 'Command unavailable or timed out. No successful check inferred.'}
        self.reply(json.dumps(payload).encode(), 'application/json')

    def reply(self, body, content_type):
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    print(f'Evidence viewer: http://127.0.0.1:{PORT}', flush=True)
    ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
