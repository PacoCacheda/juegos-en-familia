"""«¿Qué suena?» de principio a fin: tele, dos móviles y un iPad simulado (manda lo que «ha oído»)."""
import json,os,subprocess,sys,time,urllib.request,ssl
from playwright.sync_api import sync_playwright
os.makedirs('out/f',exist_ok=True); T='out/f/m'
S=subprocess.Popen(['java','-cp','out/pcm','LocalMusica','out/musica-cache'],stdout=open('out/musica.log','a'),stderr=subprocess.STDOUT); time.sleep(1.5)
fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
U='http://localhost:8082'
def estado(): return json.load(urllib.request.urlopen(U+'/estado'))['e']
def accion(a): urllib.request.urlopen(urllib.request.Request(U+'/accion',data=json.dumps(a).encode()))
L={c['id']:c for c in json.load(open('musica/assets/canciones.json'))['canciones']}
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server','--autoplay-policy=no-user-gesture-required']); err=[]
    tv=b.new_page(viewport={'width':1280,'height':720}); m1=b.new_context(viewport={'width':390,'height':760},has_touch=True).new_page(); m2=b.new_context(viewport={'width':390,'height':760},has_touch=True).new_page()
    for g in (tv,m1,m2): g.on('pageerror',lambda e:err.append(str(e)))
    foto=lambda n:(tv.screenshot(path=f'{T}{n}t.png'),m1.screenshot(path=f'{T}{n}a.png'),m2.screenshot(path=f'{T}{n}b.png'))
    tv.goto(U+'/tele'); tv.wait_for_timeout(800); m1.goto(U); m2.goto(U); m1.wait_for_timeout(600); foto(1)
    ok('¿Qué suena?' in tv.inner_text('#m'),'la tele espera jugadores')
    for g,n in ((m1,'Marta'),(m2,'Luis')): g.get_by_label('Tu nombre').fill(n); g.get_by_role('button',name='Entrar').click(); g.wait_for_timeout(500)
    e=estado(); ok([j['nombre'] for j in e['jugadores']]==['Marta','Luis'] and e['anfitrion']==e['jugadores'][0]['id'],'entran y elige la primera')
    ok('Elige las canciones' in m1.inner_text('body') and 'está eligiendo' in m2.inner_text('body'),'solo la primera elige')
    m1.get_by_role('button',name='Menos canciones').click(); [m1.get_by_role('button',name='Menos canciones').click() for _ in range(4)]
    m1.get_by_role('button',name='✓ Navidad').click(); m1.get_by_role('button',name='Años 80').click(); foto(2)
    m1.get_by_role('button',name='¡A jugar!').click(); tv.wait_for_timeout(400); foto(3); ok(estado()['fase'] in ('preparando','sonando'),'prepara')
    tv.wait_for_function("document.body.innerText.includes('Canción 1 de')",timeout=60000); e=estado(); ok(e['total']==5,'cinco canciones listas')
    accion({'tipo':'ipad'}); baila=False
    for _ in range(30):
        tv.wait_for_timeout(150); baila=baila or tv.evaluate('document.querySelector(".eq").className').endswith('on')
    foto(4); ok(baila,'suena con barras que bailan')
    t0=tv.evaluate('performance.now()')
    # 1: Luis pulsa y acierta las dos cosas
    m2.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_timeout(500); e=estado(); foto(5)
    ok(e['fase']=='respondiendo' and e['turno']['nombre']=='Luis','Luis pulsa y se para'); accion({'tipo':'escucho','turno':e['turno']['seq']}); m2.wait_for_timeout(500); ok('Luis' in tv.inner_text('#m') and 'responde' in m1.inner_text('body') and 'Habla' in m2.inner_text('body'),'pantallas de responder')
    ok(tv.evaluate('document.querySelector("audio")')==None,'—')
    c=L[tv.evaluate("0")] if False else None
    actual=lambda: tv.evaluate("(()=>{var a=[...document.scripts].pop();return 0})()")
    # el iPad simulado «oye» la respuesta correcta: la sacamos de lo que la tele va a enseñar al final (no está en el estado público)
    pub=json.dumps(estado()); ok('titulo' not in pub,'el estado público no chiva la canción')
    # para saber cuál es, preguntamos a la tele por la canción que tiene cargada
    cid=int(tv.evaluate("(document.querySelector('audio')||{}).src||''") or 0) if False else None
    accion({'tipo':'oido','turno':e['turno']['seq'],'textos':['ni idea']}); tv.wait_for_timeout(500); foto(6); e=estado()
    ok(e['fase']=='fallo' and e['res']['dicho']=='ni idea','fallo: dice lo que ha oído'); ok('No era esa' in tv.inner_text('#m') and 'Esta ya no' in m2.inner_text('body'),'Luis queda fuera')
    tv.wait_for_timeout(3300); e=estado(); ok(e['fase']=='sonando' and e['bloqueados']==[e['turno'] and '' or e['jugadores'][1]['id']],'la canción sigue y Luis no puede pulsar')
    m2.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_timeout(400); ok(estado()['fase']=='sonando','pulsar fuera de turno no hace nada')
    # Marta pulsa: el iPad no la entiende dos veces → fallo → nadie queda → se descubre
    accion({'tipo':'ipad'}); m1.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_timeout(400); e=estado(); accion({'tipo':'oido','turno':e['turno']['seq'],'textos':['']}); tv.wait_for_timeout(400); e=estado(); foto(7)
    ok(e['fase']=='respondiendo' and e['turno']['intento']==2 and 'Silencio' in tv.inner_text('#m'),'«no te he entendido» y segundo intento')
    accion({'tipo':'oido','turno':e['turno']['seq'],'textos':[]}); tv.wait_for_timeout(3600); e=estado(); foto(8)
    ok(e['fase']=='resultado' and e['res']['tipo']=='nadie','sin nadie que pueda pulsar, se descubre'); ok('Era esta' in tv.inner_text('#m'),'tele: era esta'); c1=e['res']['cancion']
    ok(tv.evaluate("document.querySelector('.cara').naturalWidth")>=300,'carátula descargada')
    # 2: Marta acierta título y cantante con la canción siguiente; la sabemos al final, así que la adivinamos desde el servidor de pruebas
    tv.wait_for_function("document.body.innerText.includes('Canción 2 de')",timeout=40000)
    sig=tv.evaluate("1")  # la tele no expone la canción; usamos el registro de usadas que guarda
    usadas=tv.evaluate("JSON.parse(localStorage.getItem('qs-usadas'))"); c2=L[usadas[-1]]
    tv.wait_for_timeout(1700); m1.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_timeout(300); e=estado()
    accion({'tipo':'oido','turno':e['turno']['seq'],'textos':[c2['titulo']+' de '+c2['artista']]}); tv.wait_for_timeout(500); e=estado(); foto(9)
    ok(e['fase']=='resultado' and e['res']['tipo']=='acierto' and e['res']['titulo'] and e['res']['artista'] and e['res']['puntos']==[4,3,2,1][e['turno']['tramo'] if e.get('turno') else 0]+1,'acierta título y cantante: puntos según el trozo + 1'); ok('¡Bien, Marta!' in tv.inner_text('#m') and 'segundo' in tv.inner_text('#m'),'tele: ¡Bien, Marta! con los segundos')
    # 3: Luis solo el título
    tv.wait_for_function("document.body.innerText.includes('Canción 3 de')",timeout=40000); c3=L[tv.evaluate("JSON.parse(localStorage.getItem('qs-usadas'))").pop()]
    m2.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_timeout(300); e=estado(); accion({'tipo':'oido','turno':e['turno']['seq'],'textos':['creo que es '+c3['titulo']]}); tv.wait_for_timeout(500); e=estado()
    ok(e['res']['titulo'] and not e['res']['artista'] and e['res']['puntos'] in (1,2,3,4),'solo el título: sin el punto extra')
    # 4: sin iPad: el móvil apunta lo acertado
    tv.wait_for_function("document.body.innerText.includes('Canción 4 de')",timeout=40000); tv.wait_for_timeout(9000); ok(not estado()['ipad'],'sin señal del iPad, la tele lo nota')
    m2.locator('.gordo').dispatch_event('pointerdown'); m2.wait_for_timeout(500); foto(10); ok('No hay iPad' in m2.inner_text('body'),'sin iPad: el móvil pregunta')
    m2.get_by_role('button',name='El cantante').click(); m2.get_by_role('button',name='Listo').click(); tv.wait_for_timeout(500); ok(estado()['res']['artista'] and not estado()['res']['titulo'],'apunta el cantante: 1 punto')
    # 5: nadie pulsa: pasan los tramos y se descubre sola (1+3+7+30 s con pausas)
    tv.wait_for_function("document.body.innerText.includes('Canción 5 de')",timeout=40000); t=time.time()
    tv.wait_for_function("document.body.innerText.includes('Era esta')",timeout=70000); d=time.time()-t; ok(40<d<55,f'sin pulsar, tramos completos y se descubre ({d:.0f} s)')
    # empate Marta 2, Luis 2 → desempate
    tv.wait_for_timeout(6000); e=estado(); foto(11); print('   ', e['fase'], [(j['nombre'],j['puntos']) for j in e['jugadores']])
    pts=[j['puntos'] for j in e['jugadores']]
    if pts[0]!=pts[1]:
        ok(e['fase']=='final' and len(e['jugadas'])==5,'sin empate: final directo'); ganador=max(e['jugadores'],key=lambda j:j['puntos'])['nombre']; ok(ganador in tv.inner_text('#m'),'tele: gana '+ganador); nj=5
    else:
      ok(e['fase'] in ('empate','sonando') and e['desempate'] and len(e['desempate'])==2,'empate: canción de desempate')
      tv.wait_for_function("document.body.innerText.includes('Desempate')",timeout=40000); cd=L[tv.evaluate("JSON.parse(localStorage.getItem('qs-usadas'))").pop()]
      tv.wait_for_timeout(1800); m1.locator('.gordo').dispatch_event('pointerdown'); tv.wait_for_timeout(300); e=estado(); accion({'tipo':'oido','turno':e['turno']['seq'],'textos':[cd['titulo']]}); tv.wait_for_function("document.body.innerText.includes('Ha ganado')",timeout=40000); e=estado(); foto(12)
      ok(e['fase']=='final' and 'Marta' in tv.inner_text('#m') and len(e['jugadas'])==6,'gana Marta tras el desempate'); nj=6
    tv.wait_for_timeout(1500); ok(tv.locator('#tira img').count()>=nj and tv.locator('#m i').count()>50,'final: confeti y carátulas pasando'); foto(12)
    tv.wait_for_timeout(5500); src=tv.evaluate("(()=>{const a=[...document.querySelectorAll('audio')];return 1})()"); ahora=tv.inner_text('#ahora'); ok(ahora.startswith('🎵') and '·' in ahora and tv.locator('#tira .on').count()>=1,'suena una canción de la partida: '+ahora); foto(13)
    m1.get_by_role('button',name='Otra partida').click(); tv.wait_for_timeout(800); ok(estado()['fase']=='sala' and tv.evaluate('document.querySelector("#tira")')==None and tv.evaluate('document.querySelector("audio")')==None,'otra partida: se para la fiesta')
    ok('Elige las canciones' in m1.inner_text('body'),'otra partida')
    ok(not err,'sin errores de página '+str(err)); b.close()
finally: S.kill()
print('FALLOS:',fallos); sys.exit(bool(fallos))
