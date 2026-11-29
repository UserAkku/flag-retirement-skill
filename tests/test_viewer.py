import importlib.util
from pathlib import Path
import threading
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
