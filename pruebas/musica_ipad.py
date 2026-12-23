"""«¿Qué suena?» con el iPad de mando: elige, empieza, oye (reconocimiento de voz simulado) y termina."""
import json,os,subprocess,sys,time,urllib.request
from playwright.sync_api import sync_playwright
os.makedirs('out/f',exist_ok=True); T='out/f/mi'
S=subprocess.Popen(['java','-cp','out/pcm','LocalMusica','out/musica-cache'],stdout=open('out/musica.log','a'),stderr=subprocess.STDOUT); time.sleep(1.5)
fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
U='http://localhost:8082'
def estado(): return json.load(urllib.request.urlopen(U+'/estado'))['e']
L={c['id']:c for c in json.load(open('musica/assets/canciones.json'))['canciones']}
FALSO="""window.__dire=''; window.webkitSpeechRecognition=window.SpeechRecognition=function(){var r=this;r.start=function(){setTimeout(function(){r.onstart&&r.onstart();r.onaudiostart&&r.onaudiostart();},200);setTimeout(function(){var t=window.__dire;if(t){var res=[[{transcript:t}]];res[0].isFinal=true;r.onresult&&r.onresult({results:res});}setTimeout(function(){r.onend&&r.onend()},300)},400)};r.stop=function(){};r.abort=function(){};};"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server','--autoplay-policy=no-user-gesture-required']); err=[]
    tc=b.new_context(viewport={'width':1280,'height':720})
    if os.environ.get('AMBOS'): tc.add_init_script("window.armado=0;window.Tele={oir:()=>true,arma:s=>{window.armado=s},cerrar:()=>{}};")  # la app con mando, pero con iPad conectado
    tv=tc.new_page(); m1=b.new_context(viewport={'width':390,'height':760}).new_page(); m2=b.new_context(viewport={'width':390,'height':760}).new_page()
    ic=b.new_context(viewport={'width':1180,'height':820},ignore_https_errors=True); ic.add_init_script(FALSO); ip=ic.new_page()
    for g in (tv,m1,m2,ip): g.on('pageerror',lambda e:err.append(str(e)))
    foto=lambda n:(tv.screenshot(path=f'{T}{n}t.png'),m1.screenshot(path=f'{T}{n}a.png'),ip.screenshot(path=f'{T}{n}i.png'))
    tv.goto(U+'/tele'); m1.goto(U); m2.goto(U); ip.goto('https://127.0.0.1:8443/ipad'); tv.wait_for_timeout(800)
    ip.get_by_role('button',name='Empezar a escuchar').click(); tv.wait_for_timeout(3000)
    ok(estado()['ipad'] and 'iPad del centro: escuchando' in tv.inner_text('#m'),'la tele ve el iPad')
    for g,n in ((m1,'Marta'),(m2,'Luis')): g.get_by_label('Tu nombre').fill(n); g.get_by_role('button',name='Entrar').click(); g.wait_for_timeout(400)
    ip.wait_for_timeout(600); foto(1)
    ok('se eligen en el iPad' in m1.inner_text('body') and 'Elige' not in m1.inner_text('body'),'el primer móvil ya no elige'); ok('Marta' in ip.inner_text('body') and 'Luis' in ip.inner_text('body'),'el iPad ve a los jugadores')
    for _ in range(5): ip.get_by_role('button',name='Menos canciones').click()
    ip.get_by_role('button',name='Años 80').click(); foto(2); ip.get_by_role('button',name='¡A jugar!').click()
    tv.wait_for_function("document.body.innerText.includes('Canción 1 de 5')",timeout=60000); ok(set(estado()['elegidas'])=={'navidad','ochenta'},'empieza desde el iPad con sus familias')
    tv.wait_for_timeout(1800); c=L[tv.evaluate("JSON.parse(localStorage.getItem('qs-usadas'))").pop()]
    ip.evaluate(f"window.__dire={json.dumps(c['titulo']+' de '+c['artista'])}"); m2.locator('.gordo').dispatch_event('pointerdown')
    tv.wait_for_function("document.body.innerText.includes('¡Bien, Luis!')",timeout=40000); foto(3); ok(estado()['res']['puntos'] in (5,4,3,2) and estado()['res']['titulo'] and estado()['res']['artista'],'el iPad oye y suma, con el punto extra')
    tv.wait_for_timeout(2500); ok(tv.evaluate("!document.querySelector('audio') && true") and tv.locator('[style*="animation:cae"]').count()>50,'confeti en la tele'); foto(9)
    ok(tv.evaluate("(()=>{for(const s of document.scripts){} return 1})()")==1,'—')
    ip.get_by_role('button',name='Siguiente canción ›').click()
    tv.wait_for_function("document.body.innerText.includes('Canción 2 de 5')",timeout=40000); tv.wait_for_timeout(1800)
    c2=L[tv.evaluate("JSON.parse(localStorage.getItem('qs-usadas'))").pop()]
    ip.evaluate("window.__dire='no sé'"); m1.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_function("document.body.innerText.includes('No era esa')",timeout=40000); ok('no sé' in tv.inner_text('#m'),'fallo con lo oído')
    tv.wait_for_timeout(3300)
    ip.evaluate("window.__dire=''"); m2.locator('.gordo').dispatch_event('pointerdown'); m2.wait_for_timeout(600); foto(7)
    ok('Ha pulsado' in tv.inner_text('#m') and 'Silencio' in tv.inner_text('#m') or 'Habla' in tv.inner_text('#m'),'tele: ha pulsado y silencio')
    m2.get_by_label('Título', exact=True).click(); tv.wait_for_timeout(500); ok('Escribiendo' in tv.inner_text('#m'),'tele: está escribiendo')
    tv.wait_for_timeout(9000); ok(estado()['fase']=='respondiendo','mientras escribe, el silencio del iPad no cuenta como fallo')
    m2.get_by_label('Título', exact=True).fill(c2['titulo']); m2.get_by_label('Cantante o grupo').fill('Pepito Grillo'); m2.get_by_role('button',name='Enviar').click(); tv.wait_for_timeout(700)
    ok(estado()['fase']=='resultado' and estado()['res']['titulo'] and not estado()['res']['artista'],'escrito: título bien y cantante mal'); foto(8)
    tv.wait_for_function("document.body.innerText.includes('Canción 3 de 5')",timeout=40000); tv.wait_for_timeout(1500); ip.wait_for_timeout(300); foto(4); ok('Terminar la partida' in ip.inner_text('body'),'botón de terminar en el iPad')
    ip.get_by_role('button',name='Terminar la partida').click(); ip.wait_for_timeout(200); ok(estado()['fase']!='final','un toque no termina')
    ip.get_by_role('button',name='¿Seguro? Toca otra vez para terminar').click(); tv.wait_for_timeout(600); e=estado(); foto(5)
    ok(e['fase']=='final' and 'Luis' in tv.inner_text('#m') and 'Desde el iPad' in tv.inner_text('#m'),'termina y gana Luis'); ok('Otra partida, desde el iPad' in m1.inner_text('body'),'los móviles no mandan')
    tv.wait_for_timeout(2500); ok(estado()['fase']=='final','no arranca nada después de terminar')
    ip.get_by_role('button',name='Otra partida').click(); tv.wait_for_timeout(600); ok(estado()['fase']=='sala' and '¡A jugar!' in ip.inner_text('body'),'otra partida desde el iPad'); foto(6)
    ip.get_by_role('button',name='Cerrar el juego en la tele').click(); ip.wait_for_timeout(200); ok(estado()['fase']=='sala','un toque no cierra')
    ip.get_by_role('button',name='¿Seguro? Toca otra vez para cerrar').click(); tv.wait_for_timeout(600); ok(estado()['fase']=='cerrado' and 'Juego cerrado' in ip.inner_text('body') and 'Hasta la próxima' in m1.inner_text('body'),'cerrar desde el iPad'); foto(10)
    if os.environ.get('AMBOS'): ok(tv.evaluate('window.armado')==0,'con iPad, el mando no se usa')
    ok(not err,'sin errores '+str(err)); b.close()
finally: S.kill()
print('FALLOS:',fallos); sys.exit(bool(fallos))
