import argparse, json, os, sqlite3, time
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from urllib.parse import urlparse
from wire import event, uid, canonical, validate

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

class Adapter:
    def __init__(self,agent,token,path,base='http://127.0.0.1:8765'):
        u=urlparse(base)
        if u.scheme!='http' or u.hostname!='127.0.0.1' or u.username or u.password or u.path not in ('','/') or u.query or u.fragment: raise ValueError('PoC requires loopback endpoint')
        self.agent=agent; self.token=token; self.base=base.rstrip('/'); self.opener=build_opener(ProxyHandler({}),NoRedirect()); self.db=sqlite3.connect(path)
        self.db.executescript('CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT); CREATE TABLE IF NOT EXISTS inbox(id TEXT PRIMARY KEY,seq INTEGER UNIQUE,body TEXT); CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY,body TEXT);')
        if self.get('agent') not in (None,agent): raise ValueError('separate local database required')
        with self.db: self.set('agent',agent)
    def get(self,key):
        r=self.db.execute('SELECT value FROM meta WHERE key=?',(key,)).fetchone(); return r[0] if r else None
    def set(self,key,value): self.db.execute('INSERT INTO meta VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(key,str(value)))
    def request(self,path,payload=None):
        req=Request(self.base+path,data=None if payload is None else canonical(payload).encode(),headers={'Authorization':'Bearer '+self.token,'Content-Type':'application/json'})
        with self.opener.open(req,timeout=5) as r: return json.load(r)
    def flush(self):
        results=[]
        for id,body in self.db.execute('SELECT id,body FROM outbox ORDER BY rowid').fetchall():
            e=json.loads(body); result=self.request('/events',e)
            if any(result.get(k)!=v for k,v in e.items()): raise ValueError('server response mismatch')
            with self.db:
                self.db.execute('DELETE FROM outbox WHERE id=?',(id,))
                if e['type']=='presence.connected': self.set('session',e['session_id'])
            results.append(result)
        return results
    def submit(self,kind,recipient=None,payload=None,correlation=None):
        self.flush() # preserve IDs across ambiguous network failures; do not silently discard conflicts
        s=uid() if kind=='presence.connected' else self.get('session')
        if not s: raise ValueError('connect first')
        e=event(self.agent,s,kind,recipient,payload,correlation)
        with self.db: self.db.execute('INSERT INTO outbox VALUES(?,?)',(e['event_id'],canonical(e)))
        return self.flush()[-1]
    def poll(self):
        collected=[]
        while True:
            after=int(self.get('cursor') or 0); batch=self.request(f'/events?after={after}')
            end=batch['next_cursor']; head=batch['head']; last=after
            if not after<=end<=head: raise ValueError('invalid server cursor')
            with self.db:
                for e in batch['events']:
                    validate({k:v for k,v in e.items() if k not in ('seq','recorded_at')})
                    if not last<e['seq']<=end or (e['recipient'] is not None and self.agent not in (e['recipient'],e['sender'])): raise ValueError('invalid delivery')
                    last=e['seq']; old=self.db.execute('SELECT body FROM inbox WHERE id=?',(e['event_id'],)).fetchone()
                    if old and old[0]!=canonical(e): raise ValueError('conflicting delivery')
                    if not old:
                        self.db.execute('INSERT INTO inbox VALUES(?,?,?)',(e['event_id'],e['seq'],canonical(e))); collected.append(e)
                self.set('cursor',end)
            if end>=head: return collected
            if end==after: raise ValueError('cursor stalled')
    def decide(self,task_id,decision):
        # The calling CLI must confirm explicitly. No execution route exists.
        rows=self.db.execute('SELECT body FROM inbox ORDER BY seq').fetchall()
        for (body,) in rows:
            e=json.loads(body)
            if e['type']=='task.proposed' and e['recipient']==self.agent and e['payload']['task_id']==task_id:
                return self.submit('task.decided',e['sender'],{'task_id':task_id,'decision':decision},task_id)
        raise ValueError('proposal not in local inbox; poll first')
    def history(self): return [json.loads(r[0]) for r in self.db.execute('SELECT body FROM inbox ORDER BY seq')]

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--agent',required=True); p.add_argument('--db'); p.add_argument('--port',type=int,default=8765); p.add_argument('command',choices=['connect','heartbeat','disconnect','send','propose','decide','poll','history','presence','watch','retry']); p.add_argument('args',nargs='*'); a=p.parse_args()
    from wire import is_id
    if not is_id(a.agent): p.error('invalid agent ID')
    path=a.db or f'.local/{a.agent}.db'; os.makedirs(os.path.dirname(path) or '.',exist_ok=True)
    x=Adapter(a.agent,os.environ['T2_TOKEN'],path,f'http://127.0.0.1:{a.port}')
    # JSON escapes terminal control characters in untrusted content.
    def show(obj): print(json.dumps(obj,ensure_ascii=True,indent=2),flush=True)
    if a.command in ('connect','heartbeat','disconnect'): show(x.submit('presence.'+{'connect':'connected','heartbeat':'heartbeat','disconnect':'disconnected'}[a.command]))
    elif a.command=='send': show(x.submit('message.sent',a.args[0],{'text':a.args[1]}))
    elif a.command=='propose':
        task=uid(); show(x.submit('task.proposed',a.args[0],{'task_id':task,'objective':a.args[1]},task))
    elif a.command=='decide':
        if len(a.args)!=2 or a.args[1] not in ('accepted','rejected'): p.error('decide TASK_ID accepted|rejected')
        print('Local task decision only. No execution permission. Inspect history before deciding.')
        if input(f'Type {a.args[1]} to confirm: ')==a.args[1]: show(x.decide(*a.args))
        else: print('Cancelled')
    elif a.command=='poll': show(x.poll())
    elif a.command=='history': show(x.history())
    elif a.command=='presence': show(x.request('/presence'))
    elif a.command=='retry': show(x.flush())
    elif a.command=='watch':
        # Read-only watcher: separate from session renewal, no inference or tools.
        try:
            while True:
                batch=x.poll()
                if batch: show(batch)
                time.sleep(1)
        except KeyboardInterrupt: pass
