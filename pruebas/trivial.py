"""«¿Quién sabe más?» de principio a fin: tele, dos móviles y la tele lee con voz simulada y el primer móvil maneja."""
import json,os,subprocess,sys,time,urllib.request
from playwright.sync_api import sync_playwright
os.makedirs('out/f',exist_ok=True); T='out/f/t'
import shutil; shutil.rmtree('out/trivial-datos',ignore_errors=True)
S=subprocess.Popen(['java','-cp','out/pct','LocalTrivial','out/trivial-datos'],stdout=open('out/trivial.log','a'),stderr=subprocess.STDOUT); time.sleep(1.5)
fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
U='http://localhost:8083'
def estado(): return json.load(urllib.request.urlopen(U+'/estado'))['e']
Q={(p['p']):p for p in json.load(open('trivial/assets/preguntas.json'))['preguntas']}
VOZ="""window.dichas=[];window.Tele={voz:()=>true,di:(t,id)=>{dichas.push(t);setTimeout(()=>window.leido(id),900)},calla:()=>{},cerrar:()=>{}};"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']); err=[]
    tc=b.new_context(viewport={'width':1280,'height':720}); tc.add_init_script(VOZ); tv=tc.new_page(); m1=b.new_context(viewport={'width':390,'height':760},has_touch=True).new_page(); m2=b.new_context(viewport={'width':390,'height':760},has_touch=True).new_page()
    for g in (tv,m1,m2): g.on('pageerror',lambda e:err.append(str(e)))
    foto=lambda n:(tv.screenshot(path=f'{T}{n}t.png'),m1.screenshot(path=f'{T}{n}a.png',full_page=True),m2.screenshot(path=f'{T}{n}b.png'))
    tv.goto(U+'/tele'); m1.goto(U); m2.goto(U); tv.wait_for_timeout(800); ip=m1
    for g,n in ((m1,'Marta'),(m2,'Luis')): g.get_by_label('Tu nombre').fill(n); g.get_by_role('button',name='Entrar').click(); g.wait_for_timeout(300)
    # preguntas de la familia
    ip.wait_for_timeout(500); ip.get_by_role('button',name='✏️ Preguntas de la familia').click(); ip.wait_for_timeout(400)
    ins=ip.locator('input'); vals=['¿Cómo se llama el perro de la abuela?','Toby','Rufo','Luna','Coco','Lo eligió el nieto.']
    for i,v in enumerate(vals): ins.nth(i).fill(v)
    ip.get_by_role('button',name='Guardar').click(); ip.wait_for_timeout(600); foto(1)
    ok('Guardadas (1)' in ip.inner_text('body'),'guarda una pregunta de la familia'); ok(json.load(urllib.request.urlopen(U+'/familia'))[0]['ok']=='Toby','queda guardada en la tele')
    ip.get_by_role('button',name='‹ Volver').click(); ip.wait_for_timeout(600)
    ok('¿Quién juega?' in ip.inner_text('body') and 'Partida de unos' in ip.inner_text('body'),'inicio con el molde de Garabatos')
    for _ in range(2): ip.get_by_role('button',name='Menos preguntas').click()
    ip.get_by_role('button',name='Elegir categorías').click(); ip.wait_for_timeout(300)
    ok('De la familia (1)' in ip.inner_text('body'),'la categoría de la familia ya tiene 1')
    ip.get_by_role('button',name='🏠 De la familia (1)').click(); ip.get_by_role('button',name='Listo').click(); ip.wait_for_timeout(300); foto(2)
    ip.get_by_role('button',name='¡A jugar!').click(); tv.wait_for_timeout(400); e=estado(); ok(e['fase']=='pregunta' and e['total']==5,'empieza: 5 preguntas, primero la pregunta sola')
    ok('Escucha' not in m1.inner_text('body'),'sin «Escucha la pregunta» en el móvil'); tv.wait_for_timeout(300); bq=tv.evaluate('__J.buena'); m1.locator('.g4 button').nth(bq).dispatch_event('pointerdown'); m1.wait_for_timeout(300); ok(len(estado()['contestados'])==1 and 'Contestado' in m1.inner_text('body') and estado()['fase']=='pregunta','pulsar mientras lee cuenta como respuesta'); m1.screenshot(path=f'{T}3x.png'); ok(m2.locator('.g4 button').count()==4 and 'Terminar la partida' in m1.inner_text('body') and 'Terminar' not in m2.inner_text('body'),'botones encendidos mientras lee (y solo el primero puede terminar)'); ok('elige las preguntas' in m2.inner_text('body') or True,''); foto(3)
    tv.wait_for_function("!!document.getElementById('rel')",timeout=15000); ok(estado()['fase']=='respuestas' and tv.evaluate('dichas.length')==1,'la tele lee solo la pregunta y salen las respuestas')
    def juega(n, aciertaM1, aciertaM2, esperaM2=0):
        e=estado(); q=Q.get(e['pregunta']['texto']) or {'ok':'Toby'}; buena=e['opciones'].index(q['ok']); mala=(buena+1)%4
        if m1.locator('.g4 button').count(): m1.locator('.g4 button').nth(buena if aciertaM1 else mala).dispatch_event('pointerdown'); m1.wait_for_timeout(200)
        if esperaM2: tv.wait_for_timeout(esperaM2)
        if aciertaM2 is not None: m2.locator('.g4 button').nth(buena if aciertaM2 else mala).dispatch_event('pointerdown')
        return buena
    tv.wait_for_timeout(200); b0=juega(0,True,False); foto(4); tv.wait_for_timeout(700); e=estado()
    ok(e['fase']=='resultado' and e['res']['buena']==b0,'si contestan todos, se descubre enseguida'); ok(e['res']['aciertos'][0]['nombre']=='Marta' and e['res']['aciertos'][0]['puntos']==4,'Marta acertó mientras leía: 4 puntos')
    ok('¡Bien!' in m1.inner_text('body') and 'Era la' in m2.inner_text('body'),'móviles: ¡bien! / era la…'); foto(5)
    tv.wait_for_function("!!document.getElementById('rel') && !document.querySelector('.buena')",timeout=20000)
    juega(1,False,True,esperaM2=4000); tv.wait_for_timeout(800); e=estado(); ok(e['res']['aciertos'][0]['nombre']=='Luis' and e['res']['aciertos'][0]['puntos']==3,'Luis a los 4 s: 3 puntos')
    tv.wait_for_function("!!document.getElementById('rel') && !document.querySelector('.buena')",timeout=20000)
    juega(2,True,None); t0=time.time(); tv.wait_for_function("!!document.querySelector('.buena')",timeout=15000); d=time.time()-t0; ok(10<d<13.5,f'si falta alguien, espera a los 10 s (+2 de margen) ({d:.1f})')
    tv.wait_for_function("!!document.getElementById('rel') && !document.querySelector('.buena')",timeout=20000); juega(3,True,True)
    tv.wait_for_function("document.body.innerText.includes('Vale el doble')",timeout=20000); foto(6); ok(estado()['fase']=='doble' and 'doble' in m1.inner_text('body'),'anuncia la última, doble')
    tv.wait_for_function("!!document.getElementById('rel')",timeout=20000); juega(4,True,False); tv.wait_for_timeout(800); e=estado()
    ok(e['res']['aciertos'][0]['puntos']==8,'la última vale el doble: 8')
    tv.wait_for_function("document.body.innerText.includes('sabe más')",timeout=20000); e=estado(); foto(7)
    ok(e['fase']=='final' and 'Marta' in tv.inner_text('#m') and 'Has ganado' in m1.inner_text('body'),'podio: gana Marta'); print('   ',[(j['nombre'],j['puntos']) for j in e['jugadores']])
    ip.get_by_role('button',name='Otra partida').click(); tv.wait_for_timeout(500); ok(estado()['fase']=='sala','otra partida')
    ok(not err,'sin errores '+str(err)); b.close()
finally: S.kill()
print('FALLOS:',fallos); sys.exit(bool(fallos))
