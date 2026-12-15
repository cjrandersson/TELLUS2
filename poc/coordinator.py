import argparse, hmac, json, os, sqlite3, time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from wire import validate, canonical, now, is_id, is_uuid

TTL=30
class Fault(Exception):
    def __init__(self,status,msg): self.status=status; super().__init__(msg)

class Store:
    def __init__(self,path,agents,clock=time.time):
        self.path=path; self.agents=agents; self.clock=clock
        with self.db() as c:
            c.executescript('''PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE, body TEXT, recorded TEXT);
            CREATE TABLE IF NOT EXISTS presence(agent TEXT PRIMARY KEY, session TEXT, seen REAL, active INTEGER);
            CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, proposer TEXT, assignee TEXT, decision TEXT);
            CREATE TABLE IF NOT EXISTS sessions(agent TEXT, session TEXT, PRIMARY KEY(agent,session));''')
    @contextmanager
    def db(self):
        c=sqlite3.connect(self.path,timeout=10)
        try:
            with c: yield c
        finally: c.close()
    def commit(self,agent,e,previous_session=None):
        try: validate(e)
        except (ValueError,TypeError,OverflowError) as err: raise Fault(400,str(err))
        if e['sender']!=agent or (e['recipient'] is not None and e['recipient'] not in self.agents): raise Fault(403,'sender or recipient forbidden')
        body=canonical(e); t=e['type']; s=e['session_id']; p=e['payload']
        if previous_session is not None and (t!='presence.connected' or not is_uuid(previous_session)): raise Fault(400,'invalid reconnect precondition')
        with self.db() as c:
            c.execute('BEGIN IMMEDIATE')
            stamp=self.clock()
            old=c.execute('SELECT seq,body,recorded FROM events WHERE id=?',(e['event_id'],)).fetchone()
            if old:
                if old[1]!=body: raise Fault(409,'event id conflict')
                return dict(e,seq=old[0],recorded_at=old[2])
            current=c.execute('SELECT session,seen,active FROM presence WHERE agent=?',(agent,)).fetchone()
            if t=='presence.connected':
                if previous_session is not None and (not current or current[0]!=previous_session or not current[2] or stamp-current[1]<TTL): raise Fault(409,'reconnect fence failed')
                if c.execute('SELECT 1 FROM sessions WHERE agent=? AND session=?',(agent,s)).fetchone(): raise Fault(409,'new session UUID required')
                c.execute('INSERT INTO sessions VALUES(?,?)',(agent,s))
                c.execute('INSERT INTO presence VALUES(?,?,?,1) ON CONFLICT(agent) DO UPDATE SET session=excluded.session,seen=excluded.seen,active=1',(agent,s,stamp))
            else:
                if not current: raise Fault(409,'session unknown; reset required')
                if current[0]!=s: raise Fault(409,'session superseded')
                if not current[2]: raise Fault(409,'session disconnected')
                if stamp-current[1]>=TTL: raise Fault(409,'lease expired; reconnect')
                if t=='presence.heartbeat': c.execute('UPDATE presence SET seen=? WHERE agent=?',(stamp,agent))
                elif t=='presence.disconnected': c.execute('UPDATE presence SET active=0 WHERE agent=?',(agent,))
                elif t=='task.proposed':
                    if c.execute('SELECT 1 FROM tasks WHERE id=?',(p['task_id'],)).fetchone(): raise Fault(409,'task id conflict')
                    c.execute('INSERT INTO tasks VALUES(?,?,?,NULL)',(p['task_id'],agent,e['recipient']))
                elif t=='task.decided':
                    task=c.execute('SELECT proposer,assignee,decision FROM tasks WHERE id=?',(p['task_id'],)).fetchone()
                    if not task or task[1]!=agent or task[0]!=e['recipient']: raise Fault(403,'only assignee may decide')
                    if task[2] is not None: raise Fault(409,'already decided')
                    c.execute('UPDATE tasks SET decision=? WHERE id=?',(p['decision'],p['task_id']))
            recorded=now(); seq=c.execute('INSERT INTO events(id,body,recorded) VALUES(?,?,?)',(e['event_id'],body,recorded)).lastrowid
            return dict(e,seq=seq,recorded_at=recorded)
    def read(self,agent,after):
        with self.db() as c:
            c.execute('BEGIN')
            head=c.execute('SELECT COALESCE(MAX(seq),0) FROM events').fetchone()[0]
            if after>head: raise Fault(409,'cursor beyond head; reset required')
            rows=c.execute('SELECT seq,body,recorded FROM events WHERE seq>? ORDER BY seq LIMIT 100',(after,)).fetchall()
        visible=[]
        for seq,body,recorded in rows:
            e=json.loads(body)
            if e['recipient'] is None or agent in (e['sender'],e['recipient']): visible.append(dict(e,seq=seq,recorded_at=recorded))
        return dict(events=visible,next_cursor=rows[-1][0] if rows else after,head=head)
    def presence(self):
        with self.db() as c: rows={a:(seen,active) for a,seen,active in c.execute('SELECT agent,seen,active FROM presence')}
        return {a: {'status':'online' if a in rows and rows[a][1] and self.clock()-rows[a][0]<TTL else 'offline'} for a in self.agents}

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass # avoid logging messages or credentials
    def reply(self,status,data):
        b=canonical(data).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def authenticate(self):
        value=self.headers.get('Authorization',''); agent=None
        for name,token in self.server.tokens.items():
            if hmac.compare_digest(value.encode(),('Bearer '+token).encode()): agent=name
        if agent is None: raise Fault(401,'unauthorized')
        return agent
    def handle_api(self,post):
        try:
            agent=self.authenticate(); u=urlparse(self.path); st=self.server.store
            if post and u.path=='/events':
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=16384: raise Fault(400,'invalid body size')
                self.reply(200,st.commit(agent,json.loads(self.rfile.read(size)),self.headers.get('X-T2-Previous-Session')))
            elif not post and u.path=='/events':
                after=int(parse_qs(u.query).get('after',['0'])[0]);
                if after<0 or after>2**63-1: raise Fault(400,'invalid cursor')
                self.reply(200,st.read(agent,after))
            elif not post and u.path=='/presence': self.reply(200,st.presence())
            else: raise Fault(404,'unknown endpoint')
        except Fault as e: self.reply(e.status,{'error':str(e)})
        except (ValueError,TypeError,UnicodeError,OverflowError,RecursionError): self.reply(400,{'error':'invalid request'})
    def do_GET(self): self.handle_api(False)
    def do_POST(self): self.handle_api(True)

def server(path,tokens,port=8765):
    if not tokens or any(not is_id(a) or not isinstance(t,str) or len(t)<32 or not t.isascii() for a,t in tokens.items()) or len(set(tokens.values()))!=len(tokens): raise ValueError('unique ASCII tokens >=32 characters required')
    s=ThreadingHTTPServer(('127.0.0.1',port),Handler); s.tokens=tokens; s.store=Store(path,tokens); return s

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--db',default='.local/world.db'); p.add_argument('--port',type=int,default=8765); a=p.parse_args()
    tokens=json.loads(os.environ['T2_TOKENS']); os.makedirs(os.path.dirname(a.db) or '.',exist_ok=True)
    with server(a.db,tokens,a.port) as s:
        print(f'TELLUS 2 listening on loopback:{s.server_port}',flush=True); s.serve_forever()
