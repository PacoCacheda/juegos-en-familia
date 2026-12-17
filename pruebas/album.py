"""Mide cuánto dura el repaso final con muchos dibujos y guarda capturas."""
import math,random,subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['java','-cp','out/pc','Local'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.5); random.seed(4)
P=['buscar una aguja en un pajar','pulpo','turrón','montaña rusa','vecino ruidoso','Papá Noel','eco']; J=['Marta','Luis','Carmen','Pablo','Nora','Andrés','Maximiliano1','Guadalupe']
def dib(i): return dict(palabra=P[i%7],dibuja=J[i%8],acierta=None if i%5==4 else J[(i+3)%8],trazos=[dict(c=['#10302A','#D22F2F','#2F7FC1'][k],w=.012,p=[round(v,4) for a in range(60) for v in (.5+(.1+.1*k)*math.cos(a/9.4)*(1+.3*math.sin(a*i/19)),.5+(.13+.1*k)*math.sin(a/9.4))]) for k in range(3)])
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']); tv=b.new_page(viewport={'width':1280,'height':720}); err=[]; tv.on('pageerror',lambda e:err.append(str(e))); q=b.new_page(); q.goto('http://localhost:8080/juego.js'); tv.goto('http://localhost:8080/tele'); tv.wait_for_timeout(500)
    q.evaluate("()=>new Promise(r=>{window.w=new WebSocket('ws://localhost:8080/ws/ipad');w.onopen=r;setInterval(()=>w.send('{\"t\":\"v\"}'),5000)})")
    for n in (3,7,18,24):
        e=dict(fase='final',jugadores=J,puntos=[5,8,3,2,9,1,0,4],dibuja=0,orden=1,ronda=1,rondas=3,tiempo=60,nivel=None,quedan=0,ultimo=None)
        q.evaluate("([d,e])=>{w.send('{\"t\":\"r\"}');d.forEach((x,i)=>w.send(JSON.stringify({t:'d',n:i,d:x})));w.send(JSON.stringify({t:'e',d:{...e,fase:'jugadores'}}));w.send(JSON.stringify({t:'e',d:e}))}",[[dib(i) for i in range(n)],e])
        tv.wait_for_selector('#desfile',timeout=12000); t=time.time(); tv.wait_for_timeout(5200); tv.screenshot(path=f'out/f/a{n}.png'); tv.wait_for_function("!document.querySelector('#desfile')",timeout=90000); d=time.time()-t
        tv.wait_for_timeout(9000); print(n,'dibujos:',round(d),'s; se queda en el ganador:',tv.locator('#desfile').count()==0)
    print('errores',err); b.close()
finally: s.kill()
