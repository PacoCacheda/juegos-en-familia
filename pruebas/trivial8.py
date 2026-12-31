"""«¿Quién sabe más?» con 8 móviles a la vez: 4 iPhone (motor de Safari) y 4 Android (Chrome),
dos de los Android con la wifi lenta (600 ms de retraso). Comprueba que a todos les llegan los botones,
que se cuentan las 8 respuestas, que el retraso no quita puntos y que no hay errores."""
import json, os, random, subprocess, sys, time, urllib.request, shutil
from playwright.sync_api import sync_playwright
os.makedirs('out/f8', exist_ok=True); shutil.rmtree('out/trivial-datos', ignore_errors=True)
S = subprocess.Popen(['java', '-cp', 'out/pct', 'LocalTrivial', 'out/trivial-datos'], stdout=open('out/trivial.log', 'a'), stderr=subprocess.STDOUT); time.sleep(1.5)
U = 'http://localhost:8083'; fallos = []
def ok(c, m): print(('ok   ' if c else 'FALLA'), m); fallos.extend([] if c else [m])
def estado(): return json.load(urllib.request.urlopen(U + '/estado'))['e']
Q = {p['p']: p for p in json.load(open('trivial/assets/preguntas.json'))['preguntas']}
VOZ = "window.dichas=[];window.Tele={voz:()=>true,di:(t,id)=>{dichas.push(t);setTimeout(()=>window.leido(id),700)},calla:()=>{},cerrar:()=>{}};"
MOVILES = [('webkit', 'iPhone 13', 'Ana', 0), ('chromium', 'Pixel 7', 'Bruno', 0), ('webkit', 'iPhone 12', 'Carla', 0), ('chromium', 'Galaxy S9+', 'Dani', 600),
           ('webkit', 'iPhone 11', 'Elena', 0), ('chromium', 'Pixel 5', 'Fran', 600), ('webkit', 'iPhone SE', 'Gema', 0), ('chromium', 'Galaxy S8', 'Hugo', 0)]
try:
    with sync_playwright() as p:
        ch = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-proxy-server']); wk = p.webkit.launch(); err = []
        tc = ch.new_context(viewport={'width': 1280, 'height': 720}); tc.add_init_script(VOZ); tv = tc.new_page(); tv.on('pageerror', lambda e: err.append('tele ' + str(e)))
        tv.goto(U + '/tele'); tv.wait_for_timeout(800)
        ms = []
        for motor, disp, nombre, lento in MOVILES:
            c = (wk if motor == 'webkit' else ch).new_context(**p.devices[disp]); g = c.new_page()
            g.on('pageerror', lambda e, n=nombre: err.append(n + ' ' + str(e)))
            if lento: s = c.new_cdp_session(g); s.send('Network.enable'); s.send('Network.emulateNetworkConditions', {'offline': False, 'latency': lento, 'downloadThroughput': -1, 'uploadThroughput': -1})
            g.goto(U); g.get_by_label('Tu nombre').fill(nombre); g.get_by_role('button', name='Entrar').click(); g.wait_for_timeout(250); ms.append((nombre, g, lento, disp))
        tv.wait_for_timeout(1500); e = estado()
        ok(len(e['jugadores']) == 8, 'entran los 8: ' + ', '.join(j['nombre'] for j in e['jugadores']))
        ok('¿Quién juega?' in ms[0][1].inner_text('body') and all('Ana elige' in g.inner_text('body') for _, g, _, _ in ms[1:]), 'Ana (la primera) elige; los demás lo ven')
        tv.screenshot(path='out/f8/sala.png')
        for _ in range(2): ms[0][1].get_by_role('button', name='Menos preguntas').click()
        ms[0][1].get_by_role('button', name='¡A jugar!').click()
        total = {n: 0 for n, _, _, _ in ms}
        for ronda in range(5):
            tv.wait_for_function("!!document.getElementById('rel')", timeout=40000); t0 = time.time()
            # cuánto tarda a cada móvil en ponerse «¡Ya!»
            llegan = {}
            while len(llegan) < 8 and time.time() - t0 < 5:
                for n, g, _, _ in ms:
                    if n not in llegan and '¡Ya!' in g.inner_text('#aviso') if g.locator('#aviso').count() else False: llegan[n] = time.time() - t0
                time.sleep(0.05)
            ok(len(llegan) == 8, f'ronda {ronda + 1}: a los 8 les salen los botones (más lento {max(llegan.values()) if llegan else 0:.2f} s)')
            e = estado(); q = Q[e['pregunta']['texto']]; buena = e['opciones'].index(q['ok'])
            orden = ms[:]; random.shuffle(orden); elige = {}
            for n, g, _, _ in orden:   # todos casi a la vez
                k = buena if random.random() < .6 else (buena + random.randint(1, 3)) % 4; elige[n] = k
                g.locator('.g4 button').nth(k).dispatch_event('pointerdown')
            tv.wait_for_function("document.body.innerText.includes('+') || !!document.querySelector('.buena')", timeout=15000); tv.wait_for_timeout(500); e = estado()
            ok(e['fase'] == 'resultado' and len(e['res']['eligio']) == 8, f'ronda {ronda + 1}: cuentan las 8 respuestas')
            pts = {a['nombre']: a['puntos'] for a in e['res']['aciertos']}
            bien = [n for n in elige if elige[n] == buena]
            ok(sorted(pts) == sorted(bien), f'ronda {ronda + 1}: aciertan los que deben ({", ".join(bien) or "nadie"})')
            ok(all(v >= 3 * (2 if e['doble'] else 1) for v in pts.values()), f'ronda {ronda + 1}: nadie pierde puntos por la wifi lenta ' + str(pts))
            for n in pts: total[n] += pts[n]
            if ronda == 0: tv.screenshot(path='out/f8/resultado.png'); [g.screenshot(path=f'out/f8/{n}.png') for n, g, _, _ in ms[:4]]
        des = 0
        while True:   # si hay empate arriba, pregunta de desempate solo para los empatados
            tv.wait_for_function("document.body.innerText.includes('sabe más') || !!document.getElementById('rel')", timeout=40000)
            e = estado()
            if e['fase'] == 'final': break
            if e['fase'] != 'respuestas': time.sleep(.3); continue
            des += 1; q = Q[e['pregunta']['texto']]; buena = e['opciones'].index(q['ok']); time.sleep(.5)
            for i, n in enumerate(e['desempate']):
                g = [x[1] for x in ms if x[0] == {j['id']: j['nombre'] for j in e['jugadores']}[n]][0]
                g.locator('.g4 button').nth(buena if i == 0 else (buena + 1) % 4).dispatch_event('pointerdown')
            tv.wait_for_function("!!document.querySelector('.buena')", timeout=15000); time.sleep(.5); r = estado()['res']
            for a2 in r['aciertos']: total[a2['nombre']] += a2['puntos']
        if des: print('    hubo', des, 'pregunta(s) de desempate'); tv.wait_for_timeout(800); e = estado()
        ok(e['fase'] == 'final' and {j['nombre']: j['puntos'] for j in e['jugadores']} == total, 'marcador final correcto ' + str(sorted(total.items(), key=lambda x: -x[1])))
        tv.screenshot(path='out/f8/final.png')
        ok(not err, 'sin errores en tele ni móviles ' + str(err[:3]))
        ch.close(); wk.close()
finally:
    S.kill()
print('FALLOS:', fallos); sys.exit(bool(fallos))
