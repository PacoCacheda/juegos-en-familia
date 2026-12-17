"""Juega una partida entera con dos navegadores: uno hace de tele y otro de iPad."""
import math,os,subprocess,sys,time
from playwright.sync_api import sync_playwright
os.makedirs('out/f',exist_ok=True)
try: os.remove('privado/ajustes-local.json')
except FileNotFoundError: pass
def srv(): p=subprocess.Popen(['java','-cp','out/pc','Local'],stdout=open('out/srv.log','a'),stderr=subprocess.STDOUT); time.sleep(1.5); return p
S=srv(); fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
PX="(()=>{let c=document.getElementById('papel'),d=document.createElement('canvas');d.width=80;d.height=60;let x=d.getContext('2d');x.drawImage(c,0,0,80,60);return [...x.getImageData(0,0,80,60).data]})()"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server','--autoplay-policy=no-user-gesture-required']); err=[]
    tv=b.new_context(viewport={'width':960,'height':540},device_scale_factor=2).new_page(); ci=b.new_context(viewport={'width':1180,'height':760},device_scale_factor=1,has_touch=True); ip=ci.new_page()
    for g in (tv,ip): g.on('pageerror',lambda e:err.append(str(e)))
    foto=lambda n:(tv.wait_for_timeout(250),tv.screenshot(path=f'out/f/{n}t.png'),ip.screenshot(path=f'out/f/{n}i.png'))
    vt=lambda:tv.inner_text('#vista'); bot=lambda t,g=None:(g or ip).get_by_role('button',name=t,exact=True).click()
    def dib(n=1,g=None):
        g=g or ip; r=g.evaluate("(()=>{let r=document.getElementById('papel').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
        for k in range(n):
            for i in range(41):
                a=i/40*6.3; x=r[0]+r[2]*(.5+(.1+.06*k)*math.cos(a)); y=r[1]+r[3]*(.5+(.14+.08*k)*math.sin(a)); g.mouse.move(x,y); (i==0 and g.mouse.down())
            g.mouse.up()
        g.wait_for_timeout(250)
    igual=lambda g=None:sum(abs(a-c)>90 for a,c in zip(tv.evaluate(PX),(g or ip).evaluate(PX)))
    def ver(g=None):
        g=g or ip; m=g.locator('#mantener').bounding_box(); g.mouse.move(m['x']+50,m['y']+50); g.mouse.down(); w=g.inner_text('h1.nom'); v=g.locator('h1.nom').evaluate('e=>getComputedStyle(e).visibility'); g.mouse.up(); return w,v
    tv.goto('http://localhost:8080/tele'); ip.goto('http://localhost:8080/'); ip.wait_for_timeout(700); foto('1'); ok('¿Quién juega?' in vt(),'entra directo a quién juega'); bot('Pizarra libre'); dib(2); ok(igual()<8,'el dibujo de la pizarra llega a la tele'); bot('Salir'); bot('¿Seguro? Toca otra vez')
    bot('¡A jugar!'); ok('al menos dos' in ip.inner_text('#error'),'pide dos nombres')
    for i,n in enumerate(['Marta','Luis','Carmen']):
        if i==2: bot('Añadir jugador')
        ip.locator('#lista input').nth(i).fill(n)
    ip.get_by_role('button',name='Elegir familias de palabras').click(); foto('fam'); F=lambda n: ip.locator('.fam button',has_text=n); F('Animales').click(); ok(F('Mezcla').get_attribute('aria-pressed')=='false','una familia suelta quita la mezcla'); F('Mezcla').click(); ok(F('Animales').get_attribute('aria-pressed')=='false','la mezcla ya incluye las demás'); F('Las nuestras').click(); ip.locator('textarea').nth(0).fill('la tortilla de la abuela\n\n  el perro del vecino \nel perro del vecino'); foto('2b'); bot('Guardar'); ok(F('Las nuestras').get_attribute('aria-pressed')=='true' and '2 palabras' in F('Las nuestras').inner_text(),'guarda las palabras propias'); bot('Listo'); ok('Mezcla' in ip.inner_text('.res'),'resume las familias')
    ip.get_by_role('button',name='Menos: Rondas').click(); foto('2'); bot('¡A jugar!'); foto('3'); ok('Ronda 1 de 2, turno 1 de 3' in vt(),'la tele anuncia ronda y turno')
    niv=['Difícil 3 puntos','Media 2 puntos','Fácil 1 punto']; quien=['Luis','Carmen',None,'Carmen','Marta','Luis']
    for t in range(6):
        bot(niv[t%3]); ok(ip.get_by_role('button',name='Empezar a dibujar').is_disabled(),'no empieza sin ver la palabra') if t==0 else None
        w0,v=ver(); ok(v=='visible' and ip.locator('h1.nom').evaluate('e=>getComputedStyle(e).visibility')=='hidden','la palabra se ve solo al pulsar') if t==0 else None
        if t==0:
            m=ip.locator('#mantener').bounding_box(); ip.mouse.move(m['x']+50,m['y']+50); ip.mouse.down(); foto('4'); ip.mouse.up(); bot('Cambiar palabra'); w,_=ver(); ok(w!=w0,'cambiar palabra da otra')
        else: w=w0
        bot('Empezar a dibujar'); dib(3); ok(w.lower() not in tv.content().lower().split('<script')[0],'la tele no enseña la palabra') if t<2 else None
        if t==0:
            foto('5'); ok(ip.evaluate('1')==1 and tv.locator('#lado p span').last.inner_text() in ['Animales','Comida','Cosas','Lugares','Personajes y oficios','Acciones','Naturaleza','Frases hechas','Navidad','Las nuestras'],'la tele da la familia como pista'); ip.get_by_role('button',name='Deshacer').click(); ip.wait_for_timeout(300); ok(igual()<8,'deshacer llega a la tele')
            s0=int(tv.inner_text('#seg')); tv.reload(); tv.wait_for_timeout(700); ok(igual()<8 and abs(int(tv.inner_text('#seg'))-int(ip.inner_text('#seg')))<=1,'la tele se recupera con dibujo y tiempo')
            ip.reload(); ip.wait_for_timeout(700); ok(igual()<8 and abs(int(tv.inner_text('#seg'))-int(ip.inner_text('#seg')))<=1,'el iPad se recupera con dibujo y tiempo')
            bot('¡Han acertado!'); ip.wait_for_timeout(550); foto('6'); bot('Era falsa alarma, sigo dibujando'); dib(1)
        if t==1: # otro movil toma el mando
            mo=b.new_context(viewport={'width':844,'height':340}).new_page(); mo.on('pageerror',lambda e:err.append(str(e))); mo.goto('http://localhost:8080/'); mo.wait_for_timeout(800); mo.screenshot(path='out/f/movil.png')
            ok('otro dispositivo' in ip.inner_text('#vista') and igual(mo)<10,'un móvil toma el relevo'); bot('Seguir aquí'); ip.wait_for_timeout(700); ok(ip.locator('#seg').count()==1,'el iPad lo recupera'); mo.context.close()
        if t==3: # se cierra y se abre la app de la tele
            S.kill(); S.wait(); ip.wait_for_timeout(1200); foto('red'); S=srv(); ip.wait_for_timeout(2500); ok(igual()<8 and 'Dibuja Marta' in vt(),'sobrevive a reabrir la app de la tele')
        bot('¡Han acertado!'); ip.wait_for_timeout(550); bot(quien[t] or 'Nadie'); ip.wait_for_timeout(300)
        if t==0:
            foto('7'); ok(w.lower() in vt().lower(),'al resolver se descubre la palabra'); bot('Corregir los puntos'); ip.wait_for_timeout(550); bot('Carmen'); ip.wait_for_timeout(300); ok('3 puntos para Carmen' in vt(),'corregir cambia los puntos')
            tv.wait_for_timeout(8000); ok('Le toca dibujar a\n' in vt() and 'Luis' in vt(),'la tele pasa sola al siguiente turno')
    foto('8a'); tv.wait_for_timeout(6200); foto('8'); ok(tv.locator('#desfile').count()==0,'primero sale el ganador'); ok('Así ha quedado' in vt(),'llega al final'); print(vt().replace('\n',' '))
    bot('Ver los dibujos en la tele'); vistos={}; maximo=0; fin=time.time()+40
    while time.time()<fin and tv.locator('#desfile').count():
        ahora=tv.evaluate("[...document.querySelectorAll('.lamina')].map(e=>[e.innerText.replace(/\\n+/g,' | '),e.getBoundingClientRect().x])"); maximo=max(maximo,sum(-200<x*4/3<1240 for _,x in ahora))
        for n,x in ahora: vistos.setdefault(n,[]).append(x)
        if len(vistos)==5: foto('9')
        tv.wait_for_timeout(120)
    print(list(vistos),'máximo a la vez',maximo); ok(len(vistos)==6 and 'Así ha quedado' in vt(),'desfilan los seis dibujos y vuelve el ganador')
    ok(all(x==sorted(x,reverse=True) for x in vistos.values()) and 3<=maximo<=4,'van de derecha a izquierda, tres o cuatro a la vista')
    ok(any('Marta, acertó Carmen' in v for v in vistos) and any('Carmen, sin acertar' in v for v in vistos),'refleja los puntos corregidos')
    tv.reload(); tv.wait_for_timeout(8800); ok(tv.locator('.lamina').count()>0,'empieza solo y sobrevive a recargar la tele')
    S.kill(); S.wait(); S=srv(); ip.wait_for_timeout(2500); ip.reload(); ip.wait_for_timeout(700); bot('Ver los dibujos en la tele'); tv.wait_for_timeout(400); ok(tv.locator('.lamina').count()>0,'los dibujos sobreviven a reabrir la app')
    bot('Otra partida'); ip.wait_for_timeout(300); ok([e.input_value() for e in ip.locator('#lista input').all()]==['Marta','Luis','Carmen'],'conserva los nombres')
    # diez jugadores con nombres largos y tiempo agotado
    for i in range(10):
        if i>2: bot('Añadir jugador')
        ip.locator('#lista input').nth(i).fill('Maximiliana'+str(i))
    for _ in range(3): ip.get_by_role('button',name='Menos: Tiempo para dibujar').click()
    foto('10a'); bot('¡A jugar!'); foto('10b'); bot('Fácil 1 punto'); ver(); bot('Empezar a dibujar'); dib(2); foto('10c'); tv.wait_for_timeout(30500); ok('Tiempo' in ip.inner_text('#vista') and '¡Se acabó!' in vt(),'el tiempo se agota solo'); foto('10d')
    ip.wait_for_timeout(400); bot('Maximiliana3'); foto('10e'); bot('Terminar la partida'); bot('¿Seguro? Toca otra vez'); foto('10f'); ok('Maximiliana0 y Maximiliana3' in vt(),'anuncia el empate')
    ok(not err,'sin errores de página '+str(err)); b.close()
S.kill(); print('FALLOS:',fallos); sys.exit(bool(fallos))
