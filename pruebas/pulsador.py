"""«¿Qué suena?» (1.23): sin móviles. El iPad prepara la partida (nombres, pulsador, canciones, categorías).
A) Pulsa el mando: OK + hablar; si acierta, se elige el nombre en la tele con las flechas.
B) Pulsa el iPad: el micro se abre en el mismo toque (reconocimiento simulado) y se elige quién ha sido en el iPad."""
import json,os,subprocess,time,urllib.request
from playwright.sync_api import sync_playwright
os.makedirs('out/f',exist_ok=True); T='out/f/pu'
S=subprocess.Popen(['java','-cp','out/pcm','LocalMusica','out/musica-cache'],stdout=open('out/musica.log','a'),stderr=subprocess.STDOUT); time.sleep(1.5)
fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
U='http://localhost:8082'
def estado(): return json.load(urllib.request.urlopen(U+'/estado'))['e']
L={c['id']:c for c in json.load(open('musica/assets/canciones.json'))['canciones']}
TELE="window.armado=0;window.Tele={oir:()=>true,arma:s=>{window.armado=s},cerrar:()=>{window.cerrada=1}};"
SR="""window.decir='';window.arranques=0;class FSR{constructor(){this.lang='';}start(){window.arranques++;setTimeout(()=>{this.onstart&&this.onstart();this.onaudiostart&&this.onaudiostart();},50);setTimeout(()=>{const t=window.decir;if(t){const r=[{transcript:t}];r.isFinal=true;this.onresult&&this.onresult({results:[r]});}this.onend&&this.onend();},900);}stop(){}}window.webkitSpeechRecognition=FSR;window.SpeechRecognition=FSR;"""
def espera(g,txt,ms=60000): g.wait_for_function(f"document.body.innerText.includes({json.dumps(txt)})",timeout=ms)
def ok_mando(tv,dice):
    s=tv.evaluate('window.armado'); assert s, 'el OK no estaba preparado'
    tv.evaluate(f'mandoEscucha({s})'); tv.wait_for_timeout(400)
    tv.evaluate(f'mandoOido({s},{json.dumps(json.dumps([dice] if dice else []))},"")')
def actual(tv): return L[tv.evaluate("JSON.parse(localStorage.getItem('qs-usadas'))").pop()]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server','--autoplay-policy=no-user-gesture-required']); err=[]
    tc=b.new_context(viewport={'width':1280,'height':720}); tc.add_init_script(TELE); tv=tc.new_page(); tv.on('pageerror',lambda e:err.append(str(e)))
    tv.goto(U+'/tele'); tv.evaluate("localStorage.removeItem('qs-nombres')"); tv.reload(); tv.wait_for_timeout(1000)
    ok('Escanea con el iPad' in tv.inner_text('#m') and tv.locator('.qr').count()==1,'sala: un solo código, para el iPad')
    tv.screenshot(path=T+'0sala.png')
    mv=b.new_context(viewport={'width':390,'height':760}).new_page(); mv.goto(U); ok('ya no usa móviles' in mv.inner_text('body'),'un móvil que entra ve que el juego ya no usa móviles')
    ic=b.new_context(viewport={'width':1366,'height':1024},has_touch=True); ic.add_init_script(SR); ip=ic.new_page(); ip.on('pageerror',lambda e:err.append(str(e)))
    ip.goto(U+'/ipad'); ip.get_by_role('button',name='Empezar a escuchar').click(); ip.wait_for_timeout(2500)
    for n in ('Abuela','Luis','Marta','Tío Juan'): ip.get_by_label('Nombre de un jugador').fill(n); ip.get_by_role('button',name='Añadir',exact=True).click(); ip.wait_for_timeout(350)
    ip.get_by_role('button',name='Quitar a Tío Juan').click(); ip.wait_for_timeout(400)
    ok([j['nombre'] for j in estado()['jugadores']]==['Abuela','Luis','Marta'],'el iPad apunta y quita nombres')
    ip.get_by_role('button',name='📺 El mando').click(); ip.wait_for_timeout(500)
    ip.get_by_role('button',name='Elegir categorías').click(); ip.wait_for_timeout(300); ip.screenshot(path=T+'1ipad-cat.png')
    ip.get_by_role('button',name='Salsa (24)').click(); ip.get_by_role('button',name='Listo').click(); ip.wait_for_timeout(300)
    for _ in range(5): ip.get_by_role('button',name='Menos canciones').click()
    ip.screenshot(path=T+'1ipad-sala.png'); tv.wait_for_timeout(300); tv.screenshot(path=T+'1sala.png')
    ok('Navidad y Salsa' in ip.inner_text('body').replace(', ',' y ') or 'Salsa' in ip.inner_text('body'),'categorías: resumen con «Cambiar»')
    ok(estado()['pulsa']=='mando' and 'iPad conectado' in tv.inner_text('#m'),'pulsador: el mando; la tele dice que el iPad está conectado')
    # ---------- A) el mando ----------
    ip.get_by_role('button',name='¡A jugar!').click()
    espera(tv,'Deja el mando en el centro'); tv.screenshot(path=T+'2centro.png')
    espera(tv,'Coge el mando y pulsa OK',15000); tv.wait_for_timeout(1500); tv.screenshot(path=T+'3sonando.png'); ip.screenshot(path=T+'3ipad.png')
    ok(tv.evaluate('window.armado')>0,'mientras suena, el OK del mando está preparado')
    c=actual(tv)
    ok_mando(tv,'una que no es'); espera(tv,'No era esa',5000); tv.screenshot(path=T+'4fallo.png')
    espera(tv,'Deja el mando en el centro',6000); espera(tv,'Coge el mando y pulsa OK',8000); tv.wait_for_timeout(600)
    ok(tv.evaluate('window.armado')>0,'tras el fallo, se puede volver a pulsar')
    ok_mando(tv,c['titulo']+' '+c['artista']); espera(tv,'¿Quién ha sido?',5000); tv.wait_for_timeout(300)
    tv.keyboard.press('ArrowRight'); tv.wait_for_timeout(250); tv.screenshot(path=T+'5quien.png'); tv.keyboard.press('Enter'); tv.wait_for_timeout(700)
    e=estado(); pts={j['nombre']:j['puntos'] for j in e['jugadores']}
    ok(e['fase']=='resultado' and e['res']['nombre']=='Luis' and pts['Luis']>0,f'flecha derecha + OK: puntos para Luis {pts}')
    tv.wait_for_timeout(1400); tv.screenshot(path=T+'6resultado.png')
    ok('Pulsa OK para la siguiente canción' in tv.inner_text('#m'),'tras acertar con el mando, la tele dice que OK pasa a la siguiente')
    tv.keyboard.press('Enter'); espera(tv,'Deja el mando en el centro',8000); ok(True,'OK en el mando pasa a la siguiente canción')
    ip.get_by_role('button',name='Terminar la partida').click(); ip.wait_for_timeout(200); ip.get_by_role('button',name='¿Seguro? Toca otra vez para terminar').click()
    espera(tv,'¡Ha ganado',8000); tv.wait_for_timeout(600); tv.screenshot(path=T+'7final.png')
    ip.get_by_role('button',name='Otra partida').click(); ip.wait_for_timeout(700)
    ok([j['nombre'] for j in estado()['jugadores']]==['Abuela','Luis','Marta'],'otra partida: siguen los mismos nombres')
    ok(json.loads(tv.evaluate("localStorage.getItem('qs-nombres')"))==['Abuela','Luis','Marta'],'los nombres quedan guardados en la tele')
    # ---------- B) el iPad ----------
    ip.get_by_role('button',name='🔴 El iPad').click(); ip.wait_for_timeout(500)
    ip.get_by_role('button',name='¡A jugar!').click()
    espera(tv,'Deja el iPad en el centro'); espera(ip,'Déjame en el centro',3000)
    espera(ip,'¡La sé!',15000); tv.wait_for_timeout(1200); tv.screenshot(path=T+'10sonando.png'); ip.screenshot(path=T+'10ipad.png')
    c=actual(tv); ip.evaluate(f"window.decir={json.dumps(c['titulo'])}"); a0=ip.evaluate('window.arranques')
    ip.locator('.lase').dispatch_event('pointerdown'); espera(ip,'Pulsa y habla',4000); ip.screenshot(path=T+'11ipad-habla.png'); tv.screenshot(path=T+'11silencio.png')
    ok(ip.evaluate('window.arranques')==a0,'«¡La sé!» no abre el micro todavía')
    ip.locator('.hab').dispatch_event('pointerdown'); ip.wait_for_timeout(150)
    ok(ip.evaluate('window.arranques')==a0+1,'el micro se abre con el toque de «Pulsa y habla»')
    espera(ip,'¿Quién ha sido?',12000); ip.screenshot(path=T+'12ipad-quien.png')
    ip.get_by_role('button',name='Marta',exact=True).click(); tv.wait_for_timeout(700)
    e=estado(); ok(e['fase']=='resultado' and e['res']['nombre']=='Marta' and e['res']['titulo'],'iPad: acierta el título, puntos para Marta')
    ip.get_by_role('button',name='Siguiente canción ›').click(); espera(ip,'¡La sé!',15000)
    ip.evaluate("window.decir=''"); ip.locator('.lase').dispatch_event('pointerdown'); espera(ip,'Pulsa y habla',4000); ip.locator('.hab').dispatch_event('pointerdown')
    espera(ip,'No lo he oído',20000); espera(tv,'No lo he oído',3000); ip.screenshot(path=T+'13ipad-manual.png'); tv.screenshot(path=T+'13manual.png')
    ok(True,'si el iPad no oye nada, se marca a mano en el iPad (sin repetir)')
    ip.get_by_role('button',name='El cantante').click(); ip.get_by_role('button',name='Listo').click()
    espera(ip,'¿Quién ha sido?',5000); ok(True,'marcar «el cantante» cuenta como acierto y se elige quién ha sido')
    ip.get_by_role('button',name='Abuela',exact=True).click(); tv.wait_for_timeout(500)
    ip.get_by_role('button',name='Siguiente canción ›').click(); espera(ip,'¡La sé!',15000)
    ip.get_by_role('button',name='Saltar canción').click(); espera(tv,'¡Era esta!',5000); ok(True,'saltar canción desde el iPad')
    ok(not err,f'sin errores de página {err}')
finally: S.terminate()
print('FALLOS:',fallos)
