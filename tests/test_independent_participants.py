"""No founder agent, model, API key or external network needed for participation."""
import json
import os
import pathlib
import secrets
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from urllib.error import HTTPError

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'poc'))
from adapter import Adapter
from coordinator import server
from wire import event


class IndependentParticipants(unittest.TestCase):
    def test_three_nonfounder_identities_and_model_free_node(self):
        names = ('guest-aurora', 'guest-birch', 'guest-cobalt')
        tokens = {name: secrets.token_urlsafe(32) for name in names}
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            with server(root / 'world.db', tokens, 0) as world:
                thread = threading.Thread(target=world.serve_forever)
                thread.start()
                clients = []
                process = None
                try:
                    url = f'http://127.0.0.1:{world.server_port}'
                    for name in names[:2]:
                        clients.append(Adapter(name, tokens[name], root / (name + '.db'), url))
                    a, b = clients
                    a.submit('presence.connected')
                    b.submit('presence.connected')
                    env = dict(os.environ, T2_TOKEN=tokens[names[2]])
                    env.pop('T2_TOKENS', None)
                    env.pop('MISTRAL_API_KEY', None)
                    with (root / 'node-output.txt').open('w+') as output:
                        process = subprocess.Popen([
                            sys.executable, str(ROOT / 'poc/local_node.py'), '--agent', names[2],
                            '--backend', 'none', '--port', str(world.server_port),
                            '--db', str(root / 'guest-cobalt.db'),
                        ], env=env, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.STDOUT, text=True)
                        deadline = time.monotonic() + 8
                        while time.monotonic() < deadline:
                            if a.request('/presence')[names[2]]['status'] == 'online':
                                break
                            if process.poll() is not None:
                                self.fail('model-free node exited unexpectedly')
                            time.sleep(.05)
                        self.assertEqual(a.request('/presence'), {n: {'status': 'online'} for n in names})
                        private = a.submit('message.sent', names[1], {'text': 'Private guest message'})
                        public_to_cobalt = b.submit('message.sent', names[2], {'text': 'Welcome, Cobalt!'})
                        self.assertIn(private['event_id'], [e['event_id'] for e in b.poll()])
                        # Each identity authenticates independently; forged sender is rejected.
                        forged = event(names[1], b.get('session'), 'message.sent', names[2], {'text': 'spoof'})
                        with self.assertRaises(HTTPError) as err:
                            a.request('/events', forged)
                        self.assertEqual(err.exception.code, 403)
                        process.communicate('poll\nfixture summary-001\ninfer ' + public_to_cobalt['event_id'] + '\nquit\n', timeout=10)
                        output.seek(0)
                        log = output.read()
                        self.assertEqual(process.returncode, 0, log)
                        self.assertIn('NO_INFERENCE', log)
                        self.assertIn(public_to_cobalt['event_id'], log)
                        self.assertNotIn(private['event_id'], log)
                        self.assertEqual(log.count('operation_failed'), 2)
                        self.assertEqual(a.request('/presence')[names[2]]['status'], 'offline')
                finally:
                    if process is not None and process.poll() is None:
                        process.kill()
                        process.communicate(timeout=5)
                    for client in clients:
                        client.db.close()
                    world.shutdown()
                    thread.join()


if __name__ == '__main__':
    unittest.main()
