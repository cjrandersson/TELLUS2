import json, re, uuid
from datetime import datetime, timezone

WORLD = 'tellus2'
TYPES = {'presence.connected', 'presence.heartbeat', 'presence.disconnected', 'message.sent', 'task.proposed', 'task.decided'}
FIELDS = {'v','world_id','event_id','type','sender','session_id','recipient','correlation_id','occurred_at','payload'}

def now(): return datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
def uid(): return str(uuid.uuid4())
def is_id(x): return isinstance(x,str) and re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,31}', x) is not None
def is_uuid(x):
    try: return isinstance(x,str) and str(uuid.UUID(x)) == x
    except (ValueError, AttributeError): return False

def require(ok, msg):
    if not ok: raise ValueError(msg)

def text(x, limit): return isinstance(x,str) and 1 <= len(x) <= limit and bool(x.strip())
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',',':'), ensure_ascii=True, allow_nan=False)

def validate(e):
    require(isinstance(e,dict) and set(e)==FIELDS, 'invalid envelope fields')
    require(type(e['v']) is int and e['v']==1 and e['world_id']==WORLD, 'invalid version/world')
    require(is_uuid(e['event_id']) and is_uuid(e['session_id']) and is_id(e['sender']), 'invalid identity')
    t=e['type']; p=e['payload']; r=e['recipient']; c=e['correlation_id']
    require(isinstance(t,str) and t in TYPES and isinstance(p,dict), 'invalid type/payload')
    ts=e['occurred_at']; require(isinstance(ts,str) and ts.endswith('Z') and 'T' in ts, 'UTC timestamp required')
    datetime.fromisoformat(ts[:-1]+'+00:00')
    if t.startswith('presence.'):
        require(r is None and c is None and not p, 'presence fields')
    else:
        require(is_id(r) and r!=e['sender'], 'direct recipient required')
        if t=='message.sent':
            require(set(p)=={'text'} and text(p['text'],4000) and (c is None or is_uuid(c)), 'invalid message')
        else:
            require(is_uuid(c) and p.get('task_id')==c, 'invalid task correlation')
            if t=='task.proposed': require(set(p)=={'task_id','objective'} and text(p['objective'],2000),'invalid proposal')
            else: require(set(p)=={'task_id','decision'} and p['decision'] in ('accepted','rejected'),'invalid decision')
    return e

def event(sender, session, kind, recipient=None, payload=None, correlation=None):
    return validate(dict(v=1,world_id=WORLD,event_id=uid(),type=kind,sender=sender,session_id=session,recipient=recipient,correlation_id=correlation,occurred_at=now(),payload=payload or {}))
