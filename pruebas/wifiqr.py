"""QR de la wifi en la sala de ¿Quién sabe más? y ¿Qué suena?: el que maneja lo pone desde el móvil y la tele enseña los dos pasos."""
import os,subprocess,time,shutil,json,urllib.request
from playwright.sync_api import sync_playwright
os.makedirs('out/f',exist_ok=True); fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
JUEGOS=[('trivial','out/pct','LocalTrivial','out/wq-t',8083),('musica','out/pcm','LocalMusica','out/wq-m',8082)]
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server'])
  for nom,cp,cls,dat,pt in JUEGOS:
    shutil.rmtree(dat,ignore_errors=True)
    S=subprocess.Popen(['java','-cp',cp,cls,dat],stdout=open('out/wq.log','a'),stderr=subprocess.STDOUT); time.sleep(1.5); U=f'http://localhost:{pt}'
    try:
      err=[]; tv=b.new_context(viewport={'width':1280,'height':720}).new_page(); m=b.new_context(viewport={'width':390,'height':760},has_touch=True).new_page()
      for g in (tv,m): g.on('pageerror',lambda e:err.append(str(e)))
      tv.goto(U+'/tele'); m.goto(U); tv.wait_for_timeout(1200)
      tv.screenshot(path=f'out/f/wq-{nom}-antes.png')
      ok(tv.locator('.qr').count()>=1 and 'Entra en la wifi' not in tv.inner_text('body'),f'{nom}: sin wifi, la sala sigue como antes')
      m.get_by_label('Tu nombre').fill('Paco'); m.get_by_role('button',name='Entrar').click(); m.wait_for_timeout(700)
      m.get_by_role('button',name='📶 QR de la wifi').click(); m.wait_for_timeout(500)
      m.get_by_role('button',name='Ponerlo en la tele').click(); m.wait_for_timeout(200)
      ok('Falta el nombre' in m.inner_text('body'),f'{nom}: avisa si falta el nombre')
      m.get_by_label('Nombre de la wifi').fill('Wifi-Invitados'); m.get_by_label('Contraseña de la wifi').fill('corta')
      m.get_by_role('button',name='Ponerlo en la tele').click(); m.wait_for_timeout(200)
      ok('al menos 8' in m.inner_text('body'),f'{nom}: avisa si la clave es corta')
      m.get_by_label('Contraseña de la wifi').fill('ejemplo-de-clave')
      m.screenshot(path=f'out/f/wq-{nom}-movil.png')
      m.get_by_role('button',name='Ponerlo en la tele').click(); m.wait_for_timeout(600)
      ok('📶 QR de la wifi' in m.inner_text('body'),f'{nom}: vuelve a la pantalla de elegir')
      tv.wait_for_timeout(5600); t=tv.inner_text('body')
      ok('1. Entra en la wifi' in t and '2. Entra en el juego' in t and 'Wifi-Invitados' in t,f'{nom}: la tele enseña los dos pasos')
      ok(tv.locator('.qr').count()>=2,f'{nom}: dos QR')
      tv.screenshot(path=f'out/f/wq-{nom}-tele.png')
      w=json.load(urllib.request.urlopen(U+'/wifi')); ok(w.get('red')=='Wifi-Invitados',f'{nom}: queda guardada en la tele')
      m.get_by_role('button',name='📶 QR de la wifi').click(); m.wait_for_timeout(500)
      m.get_by_role('button',name='Quitarlo de la tele').click(); tv.wait_for_timeout(5600)
      ok('Entra en la wifi' not in tv.inner_text('body'),f'{nom}: se quita')
      ok(not err,f'{nom}: sin errores de JS {err}')
    finally: S.terminate()
print('FALLOS:',fallos)
