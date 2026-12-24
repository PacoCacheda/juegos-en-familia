"""Fotomatón completo: foto libre, marco vertical, ruleta, cola sin tele, descarga y borrado."""
import io,os,shutil,subprocess,time,urllib.request,zipfile
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
D='out/fotos'; shutil.rmtree(D,ignore_errors=True); T='out/f/'
def prueba(n,v=False,exif=False,tam=(4032,3024)):
    i=Image.new('RGB',tam,'#E8C79A'); d=ImageDraw.Draw(i); w,h=tam
    for k,c in enumerate(['#5B3F8C','#2F7FC1','#FF7A45']): d.ellipse((w*(.1+.27*k),h*.3,w*(.1+.27*k)+w*.26,h*1.2),fill=c); d.ellipse((w*(.18+.27*k),h*.42,w*(.18+.27*k)+w*.1,h*.42+w*.1),fill='#fff')
    d.rectangle((0,0,w-1,h-1),outline='#f0f',width=24) # borde: si se ve entero, no se ha recortado nada
    e=Image.Exif()
    if exif: i=i.rotate(90,expand=True); e[274]=6
    i.save(T+n,quality=92,exif=e)
prueba('p1.jpg'); prueba('p2.jpg',tam=(3024,4032)); prueba('p3.jpg',exif=True,tam=(3024,4032))
def srv(): p=subprocess.Popen(['java','-cp','out/pcf','LocalFotos',D],stdout=open('out/fotos.log','a'),stderr=subprocess.STDOUT); time.sleep(1.3); return p
S=srv(); fallos=[]
def ok(c,m): print(('ok   ' if c else 'FALLA'),m); fallos.extend([] if c else [m])
U='http://localhost:8081'; get=lambda r:urllib.request.urlopen(U+r).read()
try:
  with sync_playwright() as p:
    err=[]; tv=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']).new_page(viewport={'width':960,'height':540},device_scale_factor=2,is_mobile=True); ip=p.webkit.launch().new_context(viewport={'width':390,'height':760},device_scale_factor=2,has_touch=True).new_page()
    for g in (tv,ip): g.on('pageerror',lambda e:err.append(str(e)))
    bot=lambda t:ip.get_by_role('button',name=t,exact=True).click(); vt=lambda:tv.inner_text('#m')
    def foto(n): tv.screenshot(path=T+f'f{n}t.png'); ip.screenshot(path=T+f'f{n}i.png')
    def saca(f,et='Hacer una foto'): ip.locator('label',has_text=et).first.locator('input').set_input_files(T+f); ip.get_by_role('button',name='Enviar a la tele').wait_for(timeout=15000)
    tv.goto(U+'/tele'); ip.goto(U); ip.wait_for_timeout(900); foto(1); ok(tv.evaluate("(b=>[b.left,b.top,b.width,b.height].map(Math.round).join())(document.getElementById('m').getBoundingClientRect())")=='0,0,960,540','encaja en una tele Android'); ok('Fotomatón' in vt() and 'Apunta con la cámara' in vt() and '8081' not in vt(),'la tele espera con el código')
    import cv2,socket; lee=lambda n:sorted(x for x in cv2.QRCodeDetector().detectAndDecodeMulti(cv2.imread(T+f'f{n}t.png'))[1]); C='c;l,a:v"e\\ñ1'
    bot('QR de la wifi'); ip.get_by_label('Nombre de la wifi').fill('Casa Ñandú'); ip.get_by_label('Contraseña',exact=True).fill('corta'); bot('Ponerlo en la tele'); ip.wait_for_timeout(200); ok('al menos 8' in ip.inner_text('#aviso'),'avisa si la clave es corta'); ip.get_by_label('Contraseña',exact=True).fill(C); foto(13); bot('Ponerlo en la tele'); tv.wait_for_timeout(1500); foto(14)
    q=lee(14); print('    ',q); ok(len(q)==2 and any(x.startswith('WIFI:T:WPA;S:Casa ') and x.endswith('P:c\\;l\\,a\\:v\\"e\\\\ñ1;;') for x in q) and any('8081' in x for x in q),'los dos QR se leen'); k=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); k.connect(('192.0.2.1',9)); yo=k.getsockname()[0]; print('     desde',yo); r=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f'http://{yo}:8081/wifi').read().decode(); ok('clave' not in r and 'Casa' in r,'un móvil no puede pedir la clave: '+r)
    bot('Fin de año'); bot('Año Nuevo'); saca('p1.jpg'); foto(2); bot('Enviar a la tele'); tv.wait_for_selector('h1:not(:text("Fotomatón"))',timeout=15000); tv.wait_for_timeout(900); foto(3); ok('Foto' not in vt() or '¡' in vt(),'la foto sale en la tele: '+vt().strip())
    bot('Navidad'); bot('Guirnalda'); saca('p3.jpg'); bot('Todo el año'); bot('Se busca'); ip.wait_for_timeout(1300); foto(12); bot('Navidad'); bot('Nieve'); ip.wait_for_timeout(1300); bot('Enviar a la tele'); tv.wait_for_timeout(8500); foto(4)
    tam=[Image.open(io.BytesIO(get(f'/f/con/{n}.jpg'))).size for n in [x[10:-4] for x in sorted(os.listdir(D+'/Con marco'))]]; ok(tam==[(2300,1960),(1825,2435)],f'marco horizontal y vertical {tam}')
    a=sorted(os.listdir(D+'/Sin marco')); ok(open(f'{D}/Sin marco/{a[0]}','rb').read()==open(T+'p1.jpg','rb').read(),'la limpia es idéntica a la original'); im=Image.open(f'{D}/Con marco/{a[0]}'); ok(str(im.getexif().get_ifd(0x8769).get(0x9003,''))[:4]=='2026','lleva la fecha puesta')
    px=im.convert('RGB').getpixel((210,1000)); ok(px[0]>200 and px[2]>200 and px[1]<90,f'no se recorta nada por los lados {px}')
    bot('Girar la ruleta'); tv.wait_for_timeout(2500); foto(5); ok('¿Qué os toca?' in vt(),'gira la ruleta'); ip.wait_for_timeout(7200); foto(6); r=ip.inner_text('h1'); ok(r in vt(),'mismo reto en las dos pantallas: '+r)
    saca('p2.jpg','Hacer la foto'); bot('Enviar a la tele'); tv.wait_for_timeout(5000); foto(7); ok('El reto era' in vt() and r in vt(),'la foto del reto lo lleva escrito')
    S.kill(); S.wait(); saca('p1.jpg'); bot('Enviar a la tele'); ip.wait_for_timeout(2500); foto(8); ok('a salvo en este móvil' in ip.inner_text('#cola'),'sin tele, la foto espera en el móvil')
    ip.reload() if False else None
    S=srv(); ip.wait_for_timeout(7000); ok(len(os.listdir(D+'/Con marco'))==4,'al volver la tele, se manda sola'); ok(not ip.locator('#cola').is_visible(),'y la cola queda vacía')
    tv.wait_for_timeout(16000); foto(9); ok('4 fotos' in vt(),'pase de fondo'); g=cv2.imread(T+'f9t.png'); H,W=g.shape[:2]; z=[cv2.QRCodeDetector().detectAndDecode(cv2.resize(q,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))[0][:5] for q in (g[int(H*.74):,:int(W*.2)],g[int(H*.74):,int(W*.8):])]; ok(z==['WIFI:','http:'],f'los dos QR se leen en el pase {z}'); bot('QR de la wifi'); foto(15); bot('Quitarlo de la tele'); tv.wait_for_timeout(1500); ok('wifi' not in vt(),'se puede quitar'); bot('Ver las 4 fotos'); ip.wait_for_timeout(900); foto(10)
    for q,n in (('con',4),('sin',4),('ambas',8)):
        z=zipfile.ZipFile(io.BytesIO(get('/fotomaton.zip?que='+q))); ok(z.testzip() is None and len(z.namelist())==n,f'descarga «{q}»: {len(z.namelist())} fotos'+(' '+z.namelist()[0] if q=='ambas' else ''))
    ok(abs(time.mktime(z.infolist()[0].date_time+(0,0,-1))-time.time())<300,'con su fecha en el archivo')
    ip.locator('.red button').first.click(); ip.wait_for_timeout(200); foto(11); bot('Borrar la elegida'); ok(len(os.listdir(D+'/Con marco'))==4,'un solo toque no borra'); ip.get_by_role('button',name='¿Seguro?').click(); ip.wait_for_timeout(900); ok(len(os.listdir(D+'/Con marco'))==3 and len(os.listdir(D+'/Sin marco'))==3,'borrar pide confirmación')
    def mal(r,d=b'x'*200,h={}):
        try: return urllib.request.urlopen(urllib.request.Request(U+r,data=d,headers=h)).status
        except urllib.error.HTTPError as e: return e.code
    ok((mal('/borrar',b'x',{'Origin':'http://otra.web'}),mal('/foto/con/../../x'),mal('/foto/sin/20261217-101010-abcde'))==(403,404,400),'rechaza envíos ajenos y archivos que no son fotos'); ok(not err,'sin errores '+str(err))
finally: S.kill()
print('FALLOS:',fallos)
