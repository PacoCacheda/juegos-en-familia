"""Partida con un mayor, un peque y un artista, y la pizarra libre con dos dedos."""
import math,os,subprocess,time
from playwright.sync_api import sync_playwright
try: os.remove('privado/ajustes-local.json')
except FileNotFoundError: pass
S=subprocess.Popen(['java','-cp','out/pc','Local'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.5); fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
PX="(()=>{let c=document.getElementById('papel'),d=document.createElement('canvas');d.width=80;d.height=60;let x=d.getContext('2d');x.drawImage(c,0,0,80,60);return [...x.getImageData(0,0,80,60).data]})()"
try:
  with sync_playwright() as p:
    err=[]; tv=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']).new_page(viewport={'width':1280,'height':720}); ip=p.webkit.launch().new_context(viewport={'width':1180,'height':760},has_touch=True).new_page()
    for g in (tv,ip): g.on('pageerror',lambda e:err.append(str(e)))
    foto=lambda n:(tv.wait_for_timeout(250),tv.screenshot(path=f'out/f/n{n}t.png'),ip.screenshot(path=f'out/f/n{n}i.png')); vt=lambda:tv.inner_text('#vista'); bot=lambda t:ip.get_by_role('button',name=t,exact=True).click()
    igual=lambda:sum(abs(a-c)>90 for a,c in zip(tv.evaluate(PX),ip.evaluate(PX)))
    def dedos(n,tipo='touch'):
        ip.evaluate("""([n,tipo])=>{let c=document.getElementById('papel'),r=c.getBoundingClientRect(),E=(k,id,a)=>c.dispatchEvent(new PointerEvent(k,{pointerType:tipo,pointerId:id,clientX:r.left+r.width*((id-9)/(n+1)+.1*Math.cos(a)),clientY:r.top+r.height*(.5+.25*Math.sin(a)),bubbles:true,cancelable:true}));
          for(let i=0;i<n;i++)E('pointerdown',10+i,0);for(let a=0;a<6.3;a+=.2)for(let i=0;i<n;i++)E('pointermove',10+i,a);for(let i=0;i<n;i++)E('pointerup',10+i,0)}""",[n,tipo]); ip.wait_for_timeout(300)
    tinta=lambda:sum(1 for i,v in enumerate(ip.evaluate(PX)) if i%4==0 and v<200)
    tv.goto('http://localhost:8080/tele'); ip.goto('http://localhost:8080/'); ip.wait_for_timeout(600); bot('Pizarra libre'); dedos(1); t1=tinta(); bot('Borrar todo'); dedos(3); foto('1'); ok(tinta()>2*t1 and igual()<8,'la pizarra acepta varios dedos a la vez'); ok('Pizarra libre' in vt(),'la tele muestra la pizarra')
    bot('Salir'); bot('¿Seguro? Toca otra vez')
    for i,n in enumerate(['Ana','Peque','Leo','Juan']):
        if i>1: bot('Añadir jugador')
        ip.locator('#lista input').nth(i).fill(n)
    ip.locator('.seg').nth(1).get_by_text('Peque').click(); ip.locator('.seg').nth(2).get_by_text('Artista').click(); bot('Pizarra libre'); bot('Salir'); bot('¿Seguro? Toca otra vez'); ok(ip.locator('.seg [aria-pressed=true]').all_inner_texts()==['Mayor','Peque','Artista','Mayor'],'los tipos se conservan'); ip.get_by_role('button',name='Menos: Rondas').click(); ip.get_by_role('button',name='Menos: Rondas').click(); foto('2'); bot('¡A jugar!')
    def ver():
        m=ip.locator('#mantener').bounding_box(); ip.mouse.move(m['x']+50,m['y']+50); ip.mouse.down()
    bot('Fácil 1 punto'); ver(); ip.mouse.up(); bot('Empezar a dibujar'); dedos(1,'pen'); a=tinta(); dedos(3); ok(tinta()>a,'tras usar un lápiz el dedo sigue pintando'); ok(tinta()<3*a,'en un turno normal solo pinta un dedo')
    bot('¡Han acertado!'); ip.wait_for_timeout(550); ok(sorted(ip.locator('.resp button').all_inner_texts())==['Juan','Nadie','Peque'],'el artista no sale entre quienes aciertan'); bot('Juan'); foto('3')
    bot('¡Sí!'); ver(); foto('4'); w=ip.inner_text('h1.nom'); ok(len(ip.inner_text('.img'))>0,'la palabra del peque lleva imagen: '+w); ip.mouse.up(); ok('mirando su dibujo' in vt() and w.lower() not in vt().lower(),'la tele no la descubre'); bot('Empezar a dibujar'); ok(int(ip.inner_text('#seg'))>=88,'el peque tiene 30 segundos más'); dedos(1); bot('¡Han acertado!'); ip.wait_for_timeout(550); bot('Ana')
    tv.wait_for_timeout(8200); foto('5'); bot('¡A pintar!'); dedos(4); foto('6'); ok('¿Qué será?' in vt() and igual()<8,'el artista pinta con varios dedos'); bot('Terminar'); bot('¿Seguro? Toca otra vez'); ip.locator('.tit').fill('Un dragón con hipo'); foto('7'); ok('Ponedle título' in vt(),'la tele pide el título'); bot('Guardar'); foto('8'); ok('La obra de Leo' in vt() and 'Un dragón con hipo' in vt(),'la tele presenta la obra')
    bot('Media 2 puntos'); ver(); ip.mouse.up(); bot('Empezar a dibujar'); dedos(1); bot('¡Han acertado!'); ip.wait_for_timeout(550); bot('Peque'); tv.wait_for_timeout(6300); ok('Leo' not in vt(),'el artista no sale en la clasificación'); foto('9')
    bot('Ver los dibujos en la tele'); tv.wait_for_timeout(8200); foto('10'); ok('Obra de Leo' in vt(),'su obra sale en el desfile')
    bot('Salir'); ip.wait_for_timeout(200); ok(S.poll() is None,'un solo toque no cierra'); bot('¿Seguro? Toca otra vez'); ip.wait_for_timeout(900); foto('11'); ok(S.poll() is not None and 'Hasta la próxima' in ip.inner_text('#vista'),'Salir cierra la app y se despide')
    ip.wait_for_timeout(4000); ok('Hasta la próxima' in ip.inner_text('#vista') and not ip.locator('#red').is_visible(),'se queda en la despedida')
    S=subprocess.Popen(['java','-cp','out/pc','Local'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); t0=time.time()
    while time.time()-t0<15 and not ('¿Quién juega?' in ip.inner_text('#vista') and '¿Quién juega?' in vt()): tv.wait_for_timeout(100)
    print('     reconexión en',round(time.time()-t0,1),'s'); ok('¿Quién juega?' in ip.inner_text('#vista') and '¿Quién juega?' in vt(),'al reabrir se conecta sola y empieza de cero'); ok([e.input_value() for e in ip.locator('#lista input').all()]==['Ana','Peque','Leo','Juan'],'recuerda los nombres'); ok(not err,'sin errores '+str(err))
finally: S.kill()
print('FALLOS:',fallos)
