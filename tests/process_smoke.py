"""Separate coordinator and CLI processes, with independent token and database state."""
import json, os, pathlib, secrets, socket, subprocess, sys, tempfile, time
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
    tokens={a:secrets.token_urlsafe(32) for a in ('sibyl','vilden')}
    env=dict(os.environ,T2_TOKENS=json.dumps(tokens)); p=subprocess.Popen([sys.executable,str(root/'poc/coordinator.py'),'--port',str(port),'--db',tmp+'/world.db'],env=env,stdout=subprocess.PIPE,text=True)
    try:
        assert 'listening' in p.stdout.readline()
        def cli(agent,*args):
            env=dict(os.environ,T2_TOKEN=tokens[agent]); env.pop('T2_TOKENS',None)
            result=subprocess.check_output([sys.executable,str(root/'poc/adapter.py'),'--agent',agent,'--db',tmp+'/'+agent+'.db','--port',str(port),*args],env=env,text=True,timeout=10)
            return json.loads(result)
        cli('sibyl','connect'); cli('vilden','connect'); cli('vilden','disconnect')
        sent=cli('sibyl','send','vilden','First contact established.')
        cli('vilden','connect'); inbox=cli('vilden','poll')
        assert any(e['event_id']==sent['event_id'] for e in inbox)
        assert cli('vilden','poll')==[]
        print('PASS: independent CLI processes, offline message delivery, durable replay cursor.')
    finally: p.terminate(); p.wait(timeout=5); p.stdout.close()
