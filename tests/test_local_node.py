import io
import json
import pathlib
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import HTTPError, URLError
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'poc'))
from coordinator import Store, Fault, server as coordinator_server
from local_node import Presence, infer, post_json
from wire import event, uid


class LocalPresence(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.now = 100.0
        self.store = Store(pathlib.Path(self.tmp.name) / 'world.db', {'sibyl': 's'*40}, lambda: self.now)
        self.states = []
        self.node = Presence('sibyl', self.send, report=self.states.append)

    def send(self, item, previous):
        try:
            return self.store.commit('sibyl', item, previous)
        except Fault as e:
            raise HTTPError('http://127.0.0.1', e.status, 'test', {},
                            io.BytesIO(json.dumps({'error': str(e)}).encode()))

    def test_pulses_and_expiry_reconnect(self):
        self.node.tick()
        first = self.node.session
        self.assertTrue(self.node.online.is_set())
        self.now += 20
        self.node.tick()
        self.now += 20
        self.assertEqual(self.store.presence()['sibyl']['status'], 'online')
        self.now += 11
        self.node.tick()
        self.assertFalse(self.node.online.is_set())
        self.assertEqual(self.states[-1], 'reconnecting')
        self.node.tick()
        self.assertNotEqual(first, self.node.session)
        self.assertTrue(self.node.online.is_set())

    def test_fenced_node_never_reclaims_identity(self):
        self.node.tick()
        other = uid()
        self.send(event('sibyl', other, 'presence.connected'), None)
        self.node.tick()
        self.assertTrue(self.node.fatal)
        self.assertFalse(self.node.online.is_set())
        self.node.tick()
        self.send(event('sibyl', other, 'presence.heartbeat'), None)

    def test_reconnect_compare_and_set_race(self):
        self.node.tick()
        self.now += 31
        self.node.tick()
        other = uid()
        self.send(event('sibyl', other, 'presence.connected'), None)
        self.node.tick()
        self.assertTrue(self.node.fatal)
        self.send(event('sibyl', other, 'presence.heartbeat'), None)

    def test_ambiguous_connect_reuses_event_id(self):
        original = self.node.pending['event_id']
        def lost(item, previous):
            self.send(item, previous)
            raise URLError('lost acknowledgement')
        self.node.send = lost
        self.node.tick()
        self.assertEqual(self.node.pending['event_id'], original)
        self.assertFalse(self.node.online.is_set())
        self.node.send = self.send
        self.node.tick()
        self.assertTrue(self.node.online.is_set())
        self.assertEqual(self.store.read('sibyl', 0)['head'], 2)

    def test_worker_disconnects(self):
        self.node.interval = .01
        thread = threading.Thread(target=self.node.run)
        thread.start()
        try:
            self.assertTrue(self.node.online.wait(2))
        finally:
            self.node.halt.set()
            thread.join(2)
        self.assertFalse(thread.is_alive())
        self.assertEqual(self.store.presence()['sibyl']['status'], 'offline')

    def test_http_reconnect_precondition(self):
        with coordinator_server(pathlib.Path(self.tmp.name) / 'http.db', {'sibyl': 's'*40}, 0) as server:
            server.store.clock = lambda: self.now
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                def send(item, previous):
                    headers = {'Authorization': 'Bearer ' + 's'*40}
                    if previous is not None:
                        headers['X-T2-Previous-Session'] = previous
                    return post_json(server.server_port, '/events', item, 2, headers)
                node = Presence('sibyl', send)
                node.tick()
                first = node.session
                self.now += 31
                node.tick()
                self.assertEqual(node.previous, first)
                node.tick()
                self.assertTrue(node.online.is_set())
                self.assertNotEqual(first, node.session)
            finally:
                server.shutdown()
                thread.join()

    def test_inference_does_not_block_heartbeat(self):
        item = event('vilden', uid(), 'message.sent', 'sibyl', {'text': 'Test data'})
        pulse = threading.Event()
        original_send = self.node.send
        def send(item, previous):
            result = original_send(item, previous)
            if item['type'] == 'presence.heartbeat':
                pulse.set()
            return result
        self.node.send = send
        self.node.interval = .01
        thread = threading.Thread(target=self.node.run)
        thread.start()
        try:
            self.assertTrue(self.node.online.wait(2))
            def slow_model(*args, **kwargs):
                pulse.clear()
                self.assertTrue(pulse.wait(2), 'no heartbeat during inference')
                return {'done': True, 'message': {'role': 'assistant', 'content': 'Summary'}}
            with patch('local_node.post_json', side_effect=slow_model):
                self.assertEqual(infer('local', item, 'sibyl')['preview'], 'Summary')
        finally:
            self.node.halt.set()
            thread.join(2)
        self.assertFalse(thread.is_alive())


class LocalInference(unittest.TestCase):
    def setUp(self):
        self.item = event('sibyl', uid(), 'message.sent', 'vilden', {'text': 'Test data'})

    def test_loopback_http_contract(self):
        requests = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_POST(self):
                requests.append((self.path, dict(self.headers), json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
                raw = json.dumps({'done': True, 'message': {'role': 'assistant', 'content': 'Summary'}, 'eval_count': 2}).encode()
                self.send_response(200)
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                result = infer('qwen2.5-coder:3b', self.item, 'vilden', server.server_port)
            finally:
                server.shutdown()
                thread.join()
        path, headers, body = requests[0]
        self.assertEqual(path, '/api/chat')
        self.assertNotIn('Authorization', headers)
        self.assertFalse(body['stream'])
        self.assertNotIn('tools', body)
        self.assertEqual(body['options']['num_predict'], 256)
        self.assertEqual(json.loads(body['messages'][1]['content']), {'untrusted_message': 'Test data'})
        self.assertEqual(result['preview'], 'Summary')
        self.assertFalse(result['exported'])

    @patch('local_node.post_json')
    def test_invalid_recipient_and_task_never_infer(self, post):
        with self.assertRaises(ValueError):
            infer('local', self.item, 'observer')
        task = uid()
        proposed = event('sibyl', uid(), 'task.proposed', 'vilden', {'task_id': task, 'objective': 'test'}, task)
        with self.assertRaises(ValueError):
            infer('local', proposed, 'vilden')
        post.assert_not_called()

    @patch('local_node.post_json')
    def test_tool_call_rejected(self, post):
        post.return_value = {'done': True, 'message': {'role': 'assistant', 'content': 'x', 'tool_calls': [{'function': {}}]}}
        with self.assertRaises(ValueError):
            infer('local', self.item, 'vilden')


if __name__ == '__main__':
    unittest.main()
