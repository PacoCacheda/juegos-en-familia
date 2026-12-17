"""Partida completa de De espaldas, con cortes de conexión."""
import os,re,subprocess,time
from playwright.sync_api import sync_playwright
try: os.remove('privado/ajustes-local.json')
except FileNotFoundError: pass
def srv(): p=subprocess.Popen(['java','-cp','out/pc','Local','espaldas'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.5); return p
S=srv(); fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
try:
  with sync_playwright() as p:
    err=[]; tv=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server','--autoplay-policy=no-user-gesture-required']).new_page(viewport={'width':1280,'height':720}); ip=p.webkit.launch().new_context(viewport={'width':1180,'height':760},has_touch=True).new_page()
    for g in (tv,ip): g.on('pageerror',lambda e:err.append(str(e)))
    foto=lambda n:(tv.wait_for_timeout(250),tv.screenshot(path=f'out/f/e{n}t.png'),ip.screenshot(path=f'out/f/e{n}i.png')); vt=lambda:tv.inner_text('#vista'); bot=lambda t:ip.get_by_role('button',name=t,exact=True).click(); pal=lambda:tv.inner_text('h1.am')
    tv.goto('http://localhost:8080/tele'); ip.goto('http://localhost:8080/'); ip.wait_for_timeout(600); foto('1')
    for i,n in enumerate(['Ana','Leo','Peque']):
        if i>1: bot('Añadir jugador')
        ip.locator('#lista input').nth(i).fill(n)
    ip.locator('.seg').nth(1).get_by_text('Mira').click(); ip.locator('.seg').nth(2).get_by_text('Peque').click(); foto('2')
    for _ in range(3): ip.get_by_role('button',name='Menos: Tiempo para dibujar').click()
    for _ in range(2): ip.get_by_role('button',name='Menos: Rondas').click()
    bot('¡A jugar!'); foto('3'); ok('turno 1 de 2' in vt(),'quien mira no tiene turno')
    bot('Difícil 3 puntos'); foto('4'); ok('no mira' in vt(),'la tele espera antes de enseñar la palabra'); bot('¡Empezar!'); ip.wait_for_timeout(200); w=[pal()]; foto('5'); ok(w[0].lower() not in ip.inner_text('#vista').lower(),'el iPad no enseña la palabra')
    for t in ['¡Acertada!','Pasar','¡Acertada!']: ip.wait_for_timeout(480); bot(t); ip.wait_for_timeout(120); w.append(pal())
    ok(len(set(w))==4,'cada toque trae otra palabra: '+', '.join(w)); ip.wait_for_timeout(480); bot('¡Acertada!'); ip.locator('.enorme.si').click(); ip.wait_for_timeout(150); ok('lleva 3' in vt(),'un doble toque no cuenta dos veces')
    seg=lambda:(int(tv.inner_text('#seg')),int(ip.inner_text('#seg'))); a=pal(); tv.reload(); ip.reload(); ip.wait_for_timeout(900); x,y=seg(); ok(pal()==a and abs(x-y)<=1 and 'lleva 3' in vt(),'recargar las dos pantallas no pierde nada')
    S.kill(); S.wait(); ip.wait_for_timeout(800); S=srv(); ip.wait_for_timeout(2500); ok(pal()==a and 'lleva 3' in vt(),'sobrevive a reabrir la app')
    ip.wait_for_selector('.rep',timeout=35000); foto('6'); ok('3 aciertos, 9 puntos' in ip.inner_text('#vista') and '3 aciertos' in vt(),'el tiempo se acaba solo y muestra el repaso'); ip.locator('.rep button').nth(1).click(); ip.wait_for_timeout(200); ok('4 aciertos' in vt(),'se puede corregir una palabra'); bot('Siguiente turno'); foto('7'); ok('Suma 12 puntos' in vt(),'suma los puntos')
    tv.wait_for_timeout(8100); ok('Peque' in vt(),'pasa al siguiente'); bot('¡Vamos!'); bot('¡Empezar!'); foto('8'); ok(tv.locator('[aria-hidden=true]').first.inner_text()!='','el peque tiene palabra con dibujo: '+pal()); ok(int(tv.inner_text('#seg'))>55,'y más tiempo'); ip.wait_for_timeout(480); bot('¡Acertada!')
    ip.evaluate("Date.now=(d=>()=>d()+70000)(Date.now.bind(Date))"); ip.wait_for_selector('.rep'); bot('Siguiente turno'); tv.wait_for_timeout(6400); foto('9'); ok('¡Ha ganado!' in vt() and 'Ana' in vt(),'llega al final'); ok(ip.get_by_role('button',name='Ver los dibujos en la tele').count()==0,'sin desfile de dibujos')
    bot('Otra partida'); ip.wait_for_timeout(200); ok([e.input_value() for e in ip.locator('#lista input').all()]==['Ana','Leo','Peque'],'los nombres se conservan'); ok(not err,'sin errores '+str(err))
finally: S.kill()
print('FALLOS:',fallos)
