import importlib.util
from pathlib import Path
import threading
import json
import socket
import subprocess
import sys
from unittest import mock
import unittest
import urllib.error
import urllib.request

PATH = Path(__file__).resolve().parents[1] / 'evaluations/viewer/server.py'
spec = importlib.util.spec_from_file_location('evidence_viewer', PATH)
viewer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(viewer)


class ViewerTests(unittest.TestCase):
    def test_commands_are_fixed_allowlist(self):
        self.assertIsNone(viewer.command('anything; echo unsafe'))
        self.assertEqual(viewer.command('tests')[:2], ['node', '--test'])
        self.assertNotIn('shell', viewer.command('release'))

    def test_release_uses_its_own_ports_and_stops_processes(self):
        root = PATH.parents[2]
        # A listener on the former fixed port must neither be mistaken for our
        # release nor prevent independent verification from completing.
        with socket.socket() as occupied:
            occupied.bind(('127.0.0.1', 0))
            occupied.listen()
            run = subprocess.run([sys.executable, str(PATH.with_name('verify_release.py')),
                                  '--root', str(root), '--revision', viewer.MERGE],
                                 capture_output=True, text=True, timeout=20, check=True)
            result = json.loads(run.stdout)
            self.assertTrue(result['all_processes_stopped'])
            self.assertEqual(len(result['consumers']), 2)
            ports = [int(row['address'].rsplit(':', 1)[1]) for row in result['consumers']]
            self.assertEqual(len(set(ports)), 2)
            self.assertNotIn(occupied.getsockname()[1], ports)
            for port in ports:
                with socket.socket() as probe:
                    self.assertNotEqual(probe.connect_ex(('127.0.0.1', port)), 0)

    def test_same_origin_post_executes_only_fixed_command(self):
        server = viewer.ThreadingHTTPServer(('127.0.0.1', 0), viewer.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with mock.patch.object(viewer, 'PORT', server.server_port), mock.patch.object(viewer.subprocess, 'run') as run:
                run.return_value = subprocess.CompletedProcess([], 0, 'actual test output', '')
                request = urllib.request.Request(f'http://127.0.0.1:{server.server_port}/run/tests', method='POST',
                    headers={'Origin': f'http://127.0.0.1:{server.server_port}'})
                with urllib.request.urlopen(request) as response:
                    self.assertEqual(json.load(response), {'code': 0, 'output': 'actual test output'})
                self.assertEqual(run.call_args.args[0], viewer.command('tests'))
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_local_http_disallows_get_execution_and_cross_origin(self):
        server = viewer.ThreadingHTTPServer(('127.0.0.1', 0), viewer.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        try:
            with urllib.request.urlopen(base) as response:
                self.assertIn(b'Inspect the work', response.read())
            for request, code in [(urllib.request.Request(base + '/run/tests'), 404),
                                  (urllib.request.Request(base + '/run/tests', method='POST', headers={'Origin': 'https://example.invalid'}), 403)]:
                with self.assertRaises(urllib.error.HTTPError) as caught:
                    urllib.request.urlopen(request)
                self.assertEqual(caught.exception.code, code)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
