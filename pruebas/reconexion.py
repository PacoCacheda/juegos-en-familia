"""Conecta tele e iPad a la vez muchas veces: el último aviso de presencia que recibe la tele debe ser el correcto."""
import base64,json,os,socket,struct,subprocess,sys,threading,time
P=subprocess.Popen(['java','-cp','out/pc','Local'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(2)
def ws(r):
    s=socket.create_connection(('127.0.0.1',8080),5); s.sendall(f'GET /ws/{r} HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\n\r\n'.encode()); return s
def ultimo(s):
    s.settimeout(.25); b=b''
    try:
        while True:
            d=s.recv(65536)
            if not d: break
            b+=d
    except socket.timeout: pass
    i=b.rfind(b'{"t":"n"'); return json.loads(b[i:b.index(b'}',i)+1])
mal=0; N=250
for k in range(N):
    r={}; h=[threading.Thread(target=lambda q=q:r.__setitem__(q,ws(q))) for q in ('tele','ipad')]; [t.start() for t in h]; [t.join() for t in h]
    n=ultimo(r['tele']); mal+=n['ipad']!=1 or n['tele']!=1; [s.close() for s in r.values()]; time.sleep(.03)
P.kill(); print('conexiones simultáneas:',N,'mal:',mal); sys.exit(bool(mal))
