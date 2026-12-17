"""Partida completa de Borrones, con cortes. Antes: herramientas/muestra.py y preparar.py dejan las imágenes en out/borrones."""
import json,os,subprocess,time
from playwright.sync_api import sync_playwright
try: os.remove('privado/ajustes-local.json')
except FileNotFoundError: pass
def srv(): p=subprocess.Popen(['java','-cp','out/pc','Local','borrones'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.5); return p
S=srv(); fallos=[]; rec=[]
NOM=[x['nombre'] for x in json.load(open('out/borrones/indice.json'))]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
try:
  with sync_playwright() as p:
    err=[]; tv=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server','--autoplay-policy=no-user-gesture-required']).new_page(viewport={'width':1280,'height':720}); ip=p.webkit.launch().new_context(viewport={'width':1180,'height':820},has_touch=True).new_page()
    for g in (tv,ip): g.on('pageerror',lambda e:err.append(str(e)))
    tv.on('websocket',lambda w:w.on('framereceived',lambda d:rec.append(d if isinstance(d,str) else d.decode())))
    foto=lambda n:(tv.wait_for_timeout(350),tv.screenshot(path=f'out/f/b{n}t.png'),ip.screenshot(path=f'out/f/b{n}i.png')); vt=lambda:tv.inner_text('#vista'); it=lambda:ip.inner_text('#vista'); bot=lambda t:ip.get_by_role('button',name=t,exact=True).click()
    adelanta=lambda ms:ip.evaluate(f"Date.now=(d=>()=>d()+{ms})(Date.now.bind(Date))")
    tv.goto('http://localhost:8080/tele'); ip.goto('http://localhost:8080/'); ip.wait_for_timeout(700); foto('1'); ok('¿Quién juega?' in it() and '¿Quién juega?' in vt() and 'Pizarra' not in it(),'entra directo a quién juega')
    for i,n in enumerate(['Ana','Leo','Peque']):
        if i>1: bot('Añadir jugador')
        ip.locator('#lista input').nth(i).fill(n)
    ip.locator('.seg').nth(2).get_by_text('Peque').click(); foto('2')
    ip.locator('.res').click(); foto('3'); ok('¿A quién vais a ver?' in vt(),'la tele enseña las familias'); ip.locator('.fam button',has_text='Animales').click(); ip.wait_for_timeout(250); ok('Animales' in vt() and '20 im' in vt(),'elegir familia se ve en la tele'); bot('Listo')
    for _ in range(5): 
        x=ip.get_by_role('button',name='Menos: Rondas')
        if x.is_disabled(): break
        x.click()
    bot('¡A jugar!'); foto('4'); ok('Presenta' in vt() and 'Ana' in vt(),'la tele anuncia quién presenta'); ir=ip.get_by_role('button',name='¡Que aparezca!'); ok(ir.is_disabled(),'no empieza sin haber mirado quién es')
    quien=lambda:ip.locator('.nom').text_content()
    def mira():
        m=ip.locator('#mantener').bounding_box(); ip.mouse.move(m['x']+50,m['y']+50); ip.mouse.down(); ip.wait_for_timeout(150); v=ip.locator('.nom').is_visible(); foto('5'); ip.mouse.up(); return v and not ip.locator('.nom').is_visible()
    a=quien(); ok(mira(),'se ve al mantener y se oculta al soltar'); bot('Otro personaje'); ip.wait_for_timeout(150); ok(quien()!=a,'otro personaje: '+a+' → '+quien()); mira()
    n=quien(); bot('¡Que aparezca!'); foto('6'); tv.wait_for_timeout(2500); foto('7'); ok('3 puntos' in vt(),'empieza valiendo 3')
    tv.reload(); ip.reload(); ip.wait_for_timeout(900); ok(abs(int(tv.inner_text('#seg'))-int(ip.inner_text('#seg')))<=1 and tv.locator('canvas').count()>0,'recargar las dos pantallas no pierde nada')
    S.kill(); S.wait(); ip.wait_for_timeout(600); S=srv(); ip.wait_for_timeout(2500); ok('Acertar ahora vale' in vt(),'sobrevive a reabrir la app')
    ip.wait_for_function("document.getElementById('vale').textContent.includes('vale 2')",timeout=15000); tv.wait_for_timeout(200); ok('2 puntos' in vt(),'a los diez segundos vale 2'); foto('8')
    bot('¡Han acertado!'); foto('9'); ok('¿Quién ha sido?' in vt(),'se para'); s=tv.inner_text('#seg'); tv.wait_for_timeout(1300); ok(tv.inner_text('#seg')==s,'el reloj no sigue'); bot('Falsa alarma, que siga'); ip.wait_for_timeout(200); bot('¡Han acertado!')
    ok(ip.get_by_role('button',name='Ana',exact=True).count()==0,'quien presenta no está entre los que aciertan'); ip.wait_for_timeout(600)
    ok(not any(x in m for m in rec for x in NOM),'la tele no ha recibido ningún nombre antes de tiempo'); bot('Peque'); foto('10'); ok('¡'+n+'!' in vt() and '3 puntos para Peque' in vt(),'resultado con el extra de peque'); rec.clear()
    tv.wait_for_timeout(6500); ok('Leo' in vt(),'pasa al siguiente'); m=quien(); mira(); bot('¡Que aparezca!'); ip.wait_for_timeout(400); foto('11'); adelanta(31000); ip.wait_for_timeout(400); ok('¡Tiempo!' in it(),'el tiempo se acaba solo'); ip.wait_for_timeout(600); bot('Nadie'); foto('12'); ok('Sin puntos' in vt(),'nadie acierta: cero'); tv.wait_for_timeout(6500)
    mira(); bot('¡Que aparezca!'); ip.wait_for_timeout(500); foto('13'); bot('¡Han acertado!'); ip.wait_for_timeout(600); bot('Ana'); tv.wait_for_timeout(6600); foto('14'); ok('¡' in vt() and 'Peque' in vt() and 'Ana' in vt(),'final: '+vt().replace('\n',' ')[:90])
    bot('Ver los personajes en la tele'); tv.wait_for_timeout(2500); foto('15'); ok(tv.locator('.lamina').count()>0,'desfile de personajes'); ok(not err,'sin errores '+str(err))
finally: S.kill()
print('FALLOS:',fallos)
