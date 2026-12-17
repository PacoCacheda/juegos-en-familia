"""Con el iPad abierto, en la tele se cierra un juego y se abre otro: el iPad debe pasar solo al nuevo, con los nombres puestos."""
import os,subprocess,time
from playwright.sync_api import sync_playwright
try: os.remove('privado/ajustes-local.json')
except FileNotFoundError: pass
A='privado/ajustes-local.json'; mem={}
def srv(j):
    if j in mem: open(A,'w').write(mem[j])
    elif os.path.exists(A): os.remove(A)
    p=subprocess.Popen(['java','-cp','out/pc','Local',j],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.5); return p
def fin(p,j): p.kill(); p.wait(); mem[j]=open(A).read()  # cada app guarda lo suyo
S=srv('garabatos'); fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
try:
  with sync_playwright() as p:
    ip=p.webkit.launch().new_context(viewport={'width':1180,'height':820},has_touch=True).new_page(); err=[]; ip.on('pageerror',lambda e:err.append(str(e)))
    ip.goto('http://localhost:8080/'); ip.wait_for_timeout(700); v=lambda:ip.inner_text('#vista'); nom=lambda:[e.input_value() for e in ip.locator('#lista input').all()]
    for i,n in enumerate(['Ana','Leo']): ip.locator('#lista input').nth(i).fill(n)
    ip.get_by_role('button',name='¡A jugar!').click(); ip.wait_for_timeout(300); ok('Ana' in v(),'Garabatos en marcha')
    fin(S,'garabatos'); S=srv('borrones'); ip.wait_for_timeout(3500); ok('Borrones' in v() and '¿Quién juega?' in v(),'el iPad pasa solo a Borrones'); ok(nom()==['Ana','Leo'],'con los mismos nombres')
    ip.locator('#lista input').nth(1).fill('Eva'); ip.get_by_role('button',name='¡A jugar!').click(); ip.wait_for_timeout(300)
    fin(S,'borrones'); S=srv('garabatos'); ip.wait_for_timeout(3500); ok('Ana' in v() and 'iPad' in v(),'al volver, Garabatos sigue con su partida'); ok('Leo' in ip.evaluate("localStorage.getItem('garabatos.partida')"),'con sus jugadores')
    ok('Eva' in ip.evaluate("localStorage.getItem('ajustes')"),'y los nombres nuevos quedan para la siguiente'); ok(not err,'sin errores '+str(err))
finally: S.kill()
print('FALLOS:',fallos)
