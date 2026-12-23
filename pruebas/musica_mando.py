"""«¿Qué suena?» con el mando de la tele (sin iPad): el primer móvil elige, empieza y termina;
quien pulsa «¡La sé!» coge el mando, pulsa OK y habla (el reconocimiento de la tele va simulado)."""
import json,os,subprocess,sys,time,urllib.request
from playwright.sync_api import sync_playwright
os.makedirs('out/f',exist_ok=True); T='out/f/mm'
S=subprocess.Popen(['java','-cp','out/pcm','LocalMusica','out/musica-cache'],stdout=open('out/musica.log','a'),stderr=subprocess.STDOUT); time.sleep(1.5)
fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
U='http://localhost:8082'
def estado(): return json.load(urllib.request.urlopen(U+'/estado'))['e']
L={c['id']:c for c in json.load(open('musica/assets/canciones.json'))['canciones']}
# La app de Android: Tele.oir() dice que hay reconocedor; Tele.arma(turno) prepara el OK del mando
TELE="window.armado=0;window.escuchando=0;window.cortes=0;window.Tele={oir:()=>true,arma:s=>{window.armado=s},cerrar:()=>{window.cerrada=1}};"
def ok_mando(tv,dice,parcial=True):  # pulsar OK en el mando y hablar
    s=tv.evaluate('window.armado'); assert s, 'el OK no estaba preparado'
    tv.evaluate(f'mandoEscucha({s})'); tv.wait_for_timeout(400)
    if parcial and dice: tv.evaluate(f'mandoParcial({s},{json.dumps(dice[:6])})'); tv.wait_for_timeout(300)
    tv.evaluate(f'mandoOido({s},{json.dumps(json.dumps([dice] if dice else []))},"")')
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server','--autoplay-policy=no-user-gesture-required']); err=[]
    tc=b.new_context(viewport={'width':1280,'height':720}); tc.add_init_script(TELE); tv=tc.new_page()
    m1=b.new_context(viewport={'width':390,'height':760}).new_page(); m2=b.new_context(viewport={'width':390,'height':760}).new_page()
    for g in (tv,m1,m2): g.on('pageerror',lambda e:err.append(str(e)))
    foto=lambda n:(tv.screenshot(path=f'{T}{n}t.png'),m1.screenshot(path=f'{T}{n}a.png'),m2.screenshot(path=f'{T}{n}b.png'))
    tv.goto(U+'/tele'); m1.goto(U); m2.goto(U); tv.wait_for_timeout(800)
    ok(estado()['voz'] and 'mando de la tele' in tv.inner_text('#m') and 'Preferís el iPad' in tv.inner_text('#m'),'sala: con el mando (y el iPad como opción)')
    for g,n in ((m1,'Marta'),(m2,'Luis')): g.get_by_label('Tu nombre').fill(n); g.get_by_role('button',name='Entrar').click(); g.wait_for_timeout(400)
    tv.wait_for_timeout(500); foto(1)
    ok('Elige las canciones' in m1.inner_text('body') and 'Marta' in m2.inner_text('body'),'Marta (la primera) elige')
    for _ in range(5): m1.get_by_role('button',name='Menos canciones').click()
    m1.get_by_role('button',name='¡A jugar!').click()
    tv.wait_for_function("document.body.innerText.includes('Canción 1 de 5')",timeout=60000); tv.wait_for_timeout(1800)
    ok('Terminar la partida' in m1.inner_text('body') and 'Terminar' not in m2.inner_text('body'),'solo Marta puede terminar')
    c=L[tv.evaluate("JSON.parse(localStorage.getItem('qs-usadas'))").pop()]
    m2.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_timeout(600); foto(2)
    ok('Silencio' in tv.inner_text('#m') and 'coge el mando, pulsa OK' in tv.inner_text('#m') and tv.evaluate('window.armado')==estado()['turno']['seq'],'tele: coge el mando y pulsa OK (OK preparado)')
    ok('pulsa OK' in m2.inner_text('body') and m2.locator('input').count()==0 and 'Silencio' in m1.inner_text('body'),'móviles: a Luis le dice lo del mando (sin casillas); a Marta, silencio')
    s=tv.evaluate('window.armado'); tv.evaluate(f'mandoEscucha({s})'); tv.wait_for_timeout(300); tv.evaluate(f'mandoParcial({s},{json.dumps(c["titulo"][:5])})'); tv.wait_for_timeout(300); foto(3)
    ok('Habla ahora' in tv.inner_text('#m') and c['titulo'][:5] in tv.inner_text('#m') and tv.evaluate('window.armado')==0,'al pulsar OK: ¡habla ahora!, se ve lo que va oyendo y el OK se suelta')
    tv.evaluate(f'mandoOido({s},{json.dumps(json.dumps([c["titulo"]+" de "+c["artista"]]))},"")')
    tv.wait_for_function("document.body.innerText.includes('¡Bien, Luis!')",timeout=10000); tv.wait_for_timeout(600); tv.screenshot(path=f'{T}6t.png'); m2.screenshot(path=f'{T}6b.png'); ok(tv.evaluate("document.querySelector('img[src=\"/apple-music.svg\"]')?.naturalWidth||0")>0 and m2.locator('a[href*=\"music.apple.com\"]').count()==1,'distintivo de Apple Music en la tele y enlace en el móvil'); r=estado()['res']; ok(r['titulo'] and r['artista'] and r['puntos']>=2,'acierta los dos con el mando: '+str(r['puntos'])+' puntos')
    tv.wait_for_timeout(800); ok('Siguiente canción' in m1.inner_text('body'),'Marta puede pasar a la siguiente'); m1.get_by_role('button',name='Siguiente canción ›').click()
    # 2: no pulsa OK a tiempo → segundo intento → tampoco → fallo
    tv.wait_for_function("document.body.innerText.includes('Canción 2 de 5')",timeout=40000); tv.wait_for_timeout(1800)
    m1.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_timeout(500); s1=estado()['turno']['seq']
    s0=tv.evaluate('window.armado'); tv.evaluate(f'mandoEscucha({s0})'); tv.wait_for_timeout(300); tv.evaluate(f'mandoOido({s0},"[]","error 5")'); tv.wait_for_timeout(500); e=estado()
    ok(not e['turno'].get('manual') and m1.locator('text=Listo').count()==0,'un error del reconocedor no pide apuntar nada en el móvil')
    ok(e['fase']=='respondiendo' and e['turno']['intento']==2 and tv.evaluate('window.armado')==e['turno']['seq']!=s1 and 'No te he entendido' in tv.inner_text('#m'),'no se le entiende: segundo intento con el OK otra vez preparado'); foto(4)
    ok_mando(tv,'ni idea'); tv.wait_for_timeout(500); ok(estado()['fase']=='fallo' and 'ni idea' in tv.inner_text('#m'),'falla con lo que ha dicho')
    tv.wait_for_timeout(3300); c2=L[tv.evaluate("JSON.parse(localStorage.getItem('qs-usadas'))").pop()]
    m2.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_timeout(500); ok(m2.locator('input').count()==0,'con el mando, el móvil no pide escribir'); ok_mando(tv,c2['titulo'])
    tv.wait_for_function("document.body.innerText.includes('¡Bien, Luis!')",timeout=10000); m1.get_by_role('button',name='Siguiente canción ›').click()
    tv.wait_for_function("document.body.innerText.includes('Canción 3 de 5')",timeout=40000); tv.wait_for_timeout(1200)
    m1.get_by_role('button',name='Terminar la partida').click(); m1.wait_for_timeout(200); ok(estado()['fase']!='final','un toque no termina')
    m1.get_by_role('button',name='¿Seguro? Toca otra vez para terminar').click(); tv.wait_for_timeout(800); e=estado(); foto(5)
    ok(e['fase']=='final' and 'Desde el móvil de Marta' in tv.inner_text('#m'),'termina desde el móvil de Marta')
    m1.get_by_role('button',name='Cerrar el juego en la tele').click(); m1.wait_for_timeout(200); m1.get_by_role('button',name='¿Seguro? Toca otra vez para cerrar').click(); tv.wait_for_timeout(1500)
    ok(estado()['fase']=='cerrado' and tv.evaluate('window.cerrada')==1,'cierra el juego desde el móvil')
    ok(not err,'sin errores '+str(err)); b.close()
finally: S.kill()
print('FALLOS:',fallos); sys.exit(bool(fallos))
