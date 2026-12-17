"""Cuatro móviles a la vez: ninguna foto se pierde y la ruleta no se pisa. Usa las imágenes que deja fotomaton.py."""
import os,shutil,subprocess,time
from playwright.sync_api import sync_playwright
D='out/fotosv'; shutil.rmtree(D,ignore_errors=True); S=subprocess.Popen(['java','-cp','out/pcf','LocalFotos',D],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.3); fallos=[]
def ok(c,m): print('ok   ' if c else 'FALLA',m); fallos.extend([] if c else [m])
try:
  with sync_playwright() as p:
    tv=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']).new_page(viewport={'width':1280,'height':720}); w=p.webkit.launch(); m=[w.new_context(viewport={'width':390,'height':760},has_touch=True).new_page() for _ in range(4)]; err=[]
    for g in [tv]+m: g.on('pageerror',lambda e:err.append(str(e)))
    tv.goto('http://localhost:8081/tele'); [g.goto('http://localhost:8081') for g in m]; tv.wait_for_timeout(900)
    tv.evaluate("window.vistas=new Set();setInterval(()=>{var i=document.querySelector('#m img');if(i&&!document.getElementById('tira'))vistas.add(i.src)},150)")
    b=lambda g,t:g.get_by_role('button',name=t,exact=True).click()
    def prepara(g,n,et='Hacer una foto'): g.locator('label',has_text=et).first.locator('input').set_input_files('out/f/'+n); g.get_by_role('button',name='Enviar a la tele').wait_for(timeout=15000)
    for g,n in zip(m,('p1.jpg','p2.jpg','p3.jpg','p1.jpg')): prepara(g,n)
    for g in m: b(g,'Enviar a la tele')
    tv.wait_for_timeout(5000); n=len(os.listdir(D+'/Con marco')); ok(n==4,f'cuatro fotos a la vez, guardadas {n}')
    # con fotos aún en espera, un móvil gira la ruleta y otro lo intenta
    b(m[0],'Girar la ruleta'); tv.wait_for_timeout(1200); b(m[1],'Girar la ruleta'); m[1].wait_for_timeout(500); ok('Otro móvil tiene la ruleta' in m[1].inner_text('#aviso'),'el segundo móvil espera su turno')
    ok('¿Qué os toca?' in tv.inner_text('#m'),'la ruleta del primero sigue'); prepara(m[2],'p2.jpg'); b(m[2],'Enviar a la tele'); tv.wait_for_timeout(8000); r=m[0].inner_text('h1'); ok(r in tv.inner_text('#m'),'una foto libre no tapa el reto: '+r)
    prepara(m[0],'p1.jpg','Hacer la foto'); b(m[0],'Enviar a la tele'); tv.wait_for_timeout(2500); b(m[1],'Girar la ruleta'); m[1].wait_for_timeout(9300); ok(m[1].locator('text=El reto es').count()==1,'hecha la foto, la ruleta queda libre'); b(m[1],'Volver')
    g=m[3]; antes=g.locator('.mc[aria-pressed=true]').inner_text(); g.route('**/ruleta?**',lambda r:r.fulfill(json=dict(id=99,gana=0,reto='Un beso bajo el muérdago',marco='muerdago',opciones=['a','b']))); b(g,'Girar la ruleta'); g.wait_for_timeout(9300); prepara(g,'p2.jpg','Hacer la foto'); g.wait_for_timeout(500); g.screenshot(path='out/f/muerdago.png'); ok('Muérdago' in g.locator('.mc[aria-pressed=true]').inner_text(),'el reto del beso trae su marco'); b(g,'Descartar'); b(g,'Volver'); ok(g.locator('.mc[aria-pressed=true]').inner_text()==antes,'y luego vuelve el de antes: '+antes)
    tv.wait_for_timeout(34000); v=tv.evaluate('vistas.size'); ok(v==6,f'las seis han salido en grande ({v})'); ok('6 fotos' in tv.inner_text('#m'),'y vuelve al pase'); ok(not err,f'sin errores {err}')
    import urllib.request,json; r=[json.loads(urllib.request.urlopen('http://localhost:8081/ruleta?de=z',data=b'').read()) for _ in range(66)]; k=[x for x in r if x['marco']]; ok(len({x['reto'] for x in r})==33 and len(k)>=1 and k[0]['marco']=='muerdago' and k[0]['reto']=='Un beso bajo el muérdago' and 'El muérdago' in k[0]['opciones'],'el muérdago sale en la ruleta')
finally: S.kill()
print('FALLOS:',fallos)
