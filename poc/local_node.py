"""Opt-in local evaluation node; no automatic inference, execution or export."""
import argparse
import json
import os
import threading
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, ProxyHandler

from adapter import Adapter, NoRedirect
from wire import canonical, event, is_id, uid, validate

from inference import FIXTURES, HOSTED_MODEL, MistralBackend, OllamaBackend, messages_for, run_preview


def post_json(port, path, body, timeout, headers=None):
    """Fixed loopback transport; no redirects, ambient proxies or credentials."""
    request = Request(f'http://127.0.0.1:{port}{path}',
                      data=canonical(body).encode(),
                      headers={'Content-Type': 'application/json', **(headers or {})})
    with build_opener(ProxyHandler({}), NoRedirect()).open(request, timeout=timeout) as response:
        raw = response.read(262145)
    if len(raw) > 262144:
        raise ValueError('response exceeds size limit')
    return json.loads(raw)


class Presence:
    """Single-writer lease lifecycle, independent of inference and inbox polling."""
    def __init__(self, agent, send, interval=10, report=lambda state: None):
        if not 0 < interval <= 10:
            raise ValueError('heartbeat interval must be in (0, 10] seconds')
        self.agent, self.send, self.interval, self.report = agent, send, interval, report
        self.session = uid()
        self.pending = event(agent, self.session, 'presence.connected')
        self.previous = None
        self.online = threading.Event()
        self.halt = threading.Event()
        self.fatal = False
        self.connected = False

    def set_state(self, state):
        if state == 'online':
            self.online.set()
        else:
            self.online.clear()
        self.report(state)

    def checked_send(self, item, previous=None):
        result = self.send(item, previous)
        if not isinstance(result, dict) or any(result.get(k) != v for k, v in item.items()):
            raise ValueError('invalid event acknowledgement')

    def tick(self):
        """Retry ambiguous connects with the same ID; heartbeat pulses are fresh."""
        if self.fatal or self.halt.is_set():
            return
        try:
            if self.pending is not None:
                self.checked_send(self.pending, self.previous)
                self.pending = None
                self.connected = True
            # A duplicate connect acknowledgement does not prove a live lease.
            self.checked_send(event(self.agent, self.session, 'presence.heartbeat'))
            self.set_state('online')
        except HTTPError as exc:
            try:
                reason = json.loads(exc.read(4096)).get('error')
            except (ValueError, AttributeError, OSError):
                reason = None
            if exc.code == 409 and reason == 'lease expired; reconnect' and self.pending is None:
                self.previous, self.session = self.session, uid()
                self.pending = event(self.agent, self.session, 'presence.connected')
                self.connected = False
                self.set_state('reconnecting')
            elif exc.code == 429 or 500 <= exc.code < 600:
                self.set_state('unknown')
            else:
                self.fatal = True
                self.set_state(f'blocked_http_{exc.code}')
        except (URLError, TimeoutError, OSError):
            self.set_state('unknown')
        except (ValueError, TypeError):
            self.fatal = True
            self.set_state('blocked_invalid_response')

    def run(self):
        delay = 1.0
        try:
            while not self.halt.is_set() and not self.fatal:
                self.tick()
                if self.online.is_set():
                    delay = 1.0
                    self.halt.wait(self.interval)
                else:
                    self.halt.wait(delay)
                    delay = min(delay * 2, self.interval)
        finally:
            if self.connected and not self.fatal:
                try:
                    self.checked_send(event(self.agent, self.session, 'presence.disconnected'))
                except (URLError, OSError, ValueError, TypeError):
                    pass  # The coordinator expires unreachable leases.
            self.set_state('stopped')


def infer(model, item, agent, port=11434):
    """Only a locally selected direct message; never forward credentials or memory."""
    validate({k: v for k, v in item.items() if k not in ('seq', 'recorded_at')})
    if item['type'] != 'message.sent' or item['recipient'] != agent:
        raise ValueError('only an incoming direct message is eligible')
    return {'event_id': item['event_id'], **run_preview(OllamaBackend(model, port, post_json), item['payload']['text'])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--agent', required=True)
    parser.add_argument('--model')
    parser.add_argument('--backend', choices=['none', 'ollama', 'mistral'], default='ollama')
    parser.add_argument('--db')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--ollama-port', type=int, default=11434)
    args = parser.parse_args()
    if not is_id(args.agent):
        parser.error('invalid agent ID')
    if args.backend == 'none' and args.model is not None:
        parser.error('--backend none does not accept a model')
    if args.backend != 'none' and not args.model:
        parser.error('--model required for inference backends')
    try:
        backend = None if args.backend == 'none' else (OllamaBackend(args.model, args.ollama_port, post_json) if args.backend == 'ollama' else
                   MistralBackend(args.model, os.environ.get('MISTRAL_API_KEY', '')))
    except ValueError as exc:
        parser.error(str(exc))
    path = args.db or f'.local/{args.agent}-node.db'
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    token = os.environ['T2_TOKEN']
    inbox = Adapter(args.agent, token, path, f'http://127.0.0.1:{args.port}')
    if inbox.db.execute('SELECT 1 FROM outbox LIMIT 1').fetchone():
        inbox.db.close()
        parser.error('use a dedicated node database; unresolved outbox')

    def send(item, previous):
        headers = {'Authorization': 'Bearer ' + token}
        if previous is not None:
            headers['X-T2-Previous-Session'] = previous
        return post_json(args.port, '/events', item, 5, headers)

    def show(obj):
        print(json.dumps(obj, ensure_ascii=True), flush=True)

    presence = Presence(args.agent, send, report=lambda state: show({'adapter_presence': state}))
    worker = threading.Thread(target=presence.run, daemon=True)
    worker.start()
    try:
        show({'runtime_profile': backend.profile if backend else 'NO_INFERENCE',
              'model': backend.model if backend else None})
        if backend is None:
            print('Commands: poll | quit. Inference is disabled.', flush=True)
        else:
            print('Commands: poll | fixture FIXTURE_ID | infer EVENT_UUID (LOCAL only) | quit.', flush=True)
            print('Fixtures: ' + ', '.join(FIXTURES), flush=True)
        while not presence.fatal:
            command = input('node> ').strip().split()
            if not command:
                continue
            if command == ['quit']:
                break
            try:
                if command == ['poll']:
                    inbox.poll()
                    show([e for e in inbox.history() if e['type'] == 'message.sent' and e['recipient'] == args.agent])
                elif len(command) == 2 and command[0] == 'fixture':
                    if backend is None:
                        raise ValueError('inference is disabled')
                    if command[1] not in FIXTURES:
                        raise ValueError('unknown fixture')
                    data = FIXTURES[command[1]]
                    show({'runtime_profile': backend.profile, 'model': backend.model, 'messages': messages_for(data)})
                    confirmation = 'SEND SYNTHETIC TEST' if backend.profile == 'HOSTED_TRANSITIONAL' else 'yes'
                    if input('Confirm one inference by typing ' + confirmation + ': ') == confirmation:
                        show({'fixture_id': command[1], **run_preview(backend, data)})
                elif len(command) == 2 and command[0] == 'infer':
                    if backend is None or backend.profile != 'LOCAL':
                        raise ValueError('world events cannot be sent to a hosted backend')
                    row = inbox.db.execute('SELECT body FROM inbox WHERE id=?', (command[1],)).fetchone()
                    if row is None:
                        print('Poll first and select an incoming message ID.')
                    elif input('Run one local inference? Type yes: ') == 'yes':
                        show(infer(args.model, json.loads(row[0]), args.agent, args.ollama_port))
                else:
                    print('Unknown command.')
            except (URLError, OSError, ValueError, TypeError) as exc:
                show({'operation_failed': type(exc).__name__})
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        presence.halt.set()
        worker.join(timeout=12)
        inbox.db.close()


if __name__ == '__main__':
    main()
