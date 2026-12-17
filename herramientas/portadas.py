"""Dibuja las portadas (1280x720) y los botones (320x180) de cada juego y del menú.  Uso: python3 herramientas/portadas.py"""
import base64,os,random
from playwright.sync_api import sync_playwright
INK='#10302A';PINE='#0E3B34';PINE2='#17503F';YEL='#FFC94A';ORA='#FF7A45'
def p(d,c=INK,s=9,f='none'): return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{s}" stroke-linecap="round" stroke-linejoin="round"/>'
def arte(k):
    if k=='g':
        a=f'<rect width="640" height="360" fill="{YEL}"/><g transform="rotate(-4 400 180)"><rect x="212" y="34" width="376" height="292" rx="16" fill="#fff"/>'
        a+=p('M300 238C340 244 430 244 508 236C500 272 478 290 452 290H356C330 288 310 268 300 238Z','#D22F2F',10)+p('M402 236C400 190 402 140 404 88')+p('M414 100C450 132 474 172 486 212C460 216 436 216 414 214Z','#2F7FC1',10)+p('M390 120C370 152 348 186 326 212C350 216 370 216 390 214Z','#2F7FC1',10)
        a+=p('M240 300C262 286 280 286 298 302S336 316 356 302S396 288 416 302S456 316 476 302S516 288 540 302','#2F7FC1',8)+p('M262 92C262 74 290 70 298 88C304 108 276 120 264 104C260 98 260 94 262 90M280 52V44M316 70L324 64M322 98H332M242 66L236 60',ORA,9)+'</g>'
        a+=p('M60 250C90 190 120 290 150 230S190 210 176 176',INK,14)
    else:
        a=f'<rect width="640" height="360" fill="{ORA}"/>'
        a+=f'<path d="M276 360C268 250 300 150 400 146C500 150 532 250 524 360Z" fill="#5B3F8C"/><path d="M318 176C296 140 288 104 296 74C326 88 348 116 358 152ZM482 176C504 140 512 104 504 74C474 88 452 116 442 152Z" fill="#5B3F8C"/><circle cx="362" cy="222" r="36" fill="#fff"/><circle cx="446" cy="222" r="36" fill="#fff"/><circle cx="370" cy="226" r="15" fill="{INK}"/><circle cx="438" cy="226" r="15" fill="{INK}"/><path d="M346 290C374 322 432 322 460 290Z" fill="{INK}"/><path d="M372 296L382 312L394 299ZM414 299L426 312L436 296Z" fill="#fff"/>'
        random.seed(5); ab={(3,4),(2,4),(2,5),(3,5),(1,6),(4,5),(0,3),(1,7),(4,3),(2,7),(0,6)}
        a+=''.join(f'<rect x="{c*64+200+1}" y="{r*72+1}" width="62" height="70" rx="5" fill="{PINE if (r+c)%2 else PINE2}"/>' for r in range(5) for c in range(7) if (r,c+1) not in ab)
        a+=f'<path d="M76 130C76 84 148 80 148 130C148 164 112 164 112 204M112 244V246" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/>'
    return a
F=base64.b64encode(open('app/assets/caveat-brush.woff2','rb').read()).decode()
def boton(t,s): return f'<style>@font-face{{font-family:C;src:url(data:font/woff2;base64,{F})}}</style><div style="width:320px;height:180px;background:{PINE2};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;color:{YEL};font:{s}px/.95 C;text-align:center"><span>{t}</span><svg width="210" height="28" viewBox="0 0 210 28">{p("M6 14C34 4 54 24 80 13S130 6 156 15S190 18 204 9",ORA,8)}</svg></div>'
import sys; sys.path.insert(0,'herramientas')
import marcos,monstruos
_F=base64.b64encode(open('app/assets/caveat-brush.woff2','rb').read()).decode()
def enmarcada(n,v,t,al,x): W,H,a,b=marcos.medidas(v); return f'<svg height="{al}" width="{al*W/H:.0f}" viewBox="0 0 {W} {H}" style="position:absolute;{x}"><rect x="80" y="104" width="{a}" height="{b}" fill="{["#F2D7B8","#C9DDE8"][t]}"/><svg x="80" y="104" width="{a}" height="{b}" viewBox="{0 if not v else 95} 0 {760 if not v else 570} {570 if not v else 760}" preserveAspectRatio="xMidYMax slice">{monstruos.escena(0,0,1 if not v else 1.56,t).replace('y="0"',f'y="{82 if not v else 0}"',1)}</svg>{marcos.MARCOS[n](n+str(t),v)}</svg>'
FM=f'<style>@font-face{{font-family:"Caveat Brush";src:url(data:font/woff2;base64,{_F})}}</style><div style="position:relative;width:1280px;height:720px;overflow:hidden;background:{ORA}">'+enmarcada('navidad',0,1,560,'left:20px;top:110px;transform:rotate(-7deg);filter:drop-shadow(0 10px 16px rgba(0,0,0,.35))')+enmarcada('ano',0,0,620,'left:490px;top:46px;transform:rotate(4deg);filter:drop-shadow(0 10px 16px rgba(0,0,0,.35))')+'</div>'
with sync_playwright() as w:
    b=w.chromium.launch(executable_path='/usr/bin/google-chrome')
    def foto(h,a,l,f,**k): g=b.new_page(viewport={'width':a,'height':l}); g.set_content('<style>body{margin:0}</style>'+h); g.evaluate('document.fonts.ready'); g.wait_for_timeout(200); os.makedirs(os.path.dirname(f),exist_ok=True); g.screenshot(path=f,**k); g.close()
    for j,(k,n) in {'garabatos':('g','Garabatos'),'borrones':('b','Borrones')}.items():
        foto(f'<svg width="1280" height="720" viewBox="0 0 640 360">{arte(k)}</svg>',1280,720,f'juegos/{j}/res/drawable-nodpi/portada.jpg',type='jpeg',quality=88); foto(boton(n,72),320,180,f'juegos/{j}/res/drawable-xhdpi/banner.png')
    foto(boton('Fotomatón',66),320,180,'fotomaton/res/drawable-xhdpi/banner.png'); foto(FM,1280,720,'fotomaton/res/drawable-nodpi/portada.jpg',type='jpeg',quality=88)
    foto(boton('Juegos<br>en familia',58),320,180,'menu/res/drawable-xhdpi/banner.png')
# Iconos redondos (Google TV): fondo y dibujo por separado, con todo lo importante dentro del círculo central.
tele='<g transform="translate(72 72)">'+p('M112 46L144 82L180 40',YEL,11)+f'<rect x="48" y="80" width="192" height="138" rx="32" fill="{YEL}"/><rect x="66" y="98" width="156" height="102" rx="20" fill="#fff"/><circle cx="117" cy="133" r="10.5" fill="{INK}"/><circle cx="171" cy="133" r="10.5" fill="{INK}"/>'+p('M110 161C125 188 163 188 178 161',INK,11.5)+p('M96 220L86 242M192 220L202 242',YEL,13)+'</g>'
barco=p('M144 246C190 252 250 252 292 244C284 276 266 292 244 292H180C160 290 148 272 144 246Z','#D22F2F',11,'#fff')+p('M218 246V128')+p('M230 138C262 164 280 196 288 228C268 232 248 232 230 230Z','#2F7FC1',11)+p('M206 152C190 180 172 206 154 226C172 230 190 230 206 228Z','#2F7FC1',11)+p('M136 310C152 298 166 298 182 310S214 322 230 310S262 298 278 310','#2F7FC1',9)
bicho=f'<path d="M128 440L132 330C130 236 158 160 216 158C274 160 302 236 300 330L304 440Z" fill="#5B3F8C"/><path d="M158 178C146 150 142 126 146 106C168 116 184 138 190 160ZM274 178C286 150 290 126 286 106C264 116 248 138 242 160Z" fill="#5B3F8C"/><circle cx="190" cy="216" r="25" fill="#fff"/><circle cx="244" cy="216" r="25" fill="#fff"/><circle cx="196" cy="219" r="11" fill="{INK}"/><circle cx="238" cy="219" r="11" fill="{INK}"/><path d="M178 262C198 286 236 286 256 262Z" fill="{INK}"/>'+''.join(f'<rect x="{x*54+82}" y="{y*54+82}" width="50" height="50" rx="7" fill="{PINE if (x+y)%2 else PINE2}"/>' for x,y in [(0,0),(1,1),(0,2),(1,3),(0,3),(2,0),(4,1),(4,3),(3,4),(1,4),(4,4),(0,4)])
BLU='#2F7FC1'
camara='<g transform="translate(216 222) scale(.8) translate(-216 -214)">'+f'<path d="M166 138L182 108H250L266 138Z" fill="#fff" stroke="#fff" stroke-width="14" stroke-linejoin="round"/><rect x="88" y="136" width="256" height="172" rx="34" fill="#fff"/><circle cx="216" cy="222" r="66" fill="{INK}"/><circle cx="216" cy="222" r="50" fill="{BLU}"/><circle cx="198" cy="204" r="14" fill="#fff"/><circle cx="308" cy="170" r="13" fill="{ORA}"/>'+'</g>'+marcos.est(296,130,34,12,YEL)
IC={'fotomaton':('#D8322C',camara),'menu':(PINE2,tele),'juegos/garabatos':(YEL,'<circle cx="216" cy="216" r="122" fill="#fff"/><g transform="translate(216 216) scale(.84) translate(-214 -220)">'+barco+'</g>'),'juegos/borrones':(ORA,bicho)}
X='<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/icono_fondo"/><foreground android:drawable="@drawable/icono_dibujo"/></adaptive-icon>\n'
with sync_playwright() as w:
    b=w.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':432,'height':432}); ver=''
    for d,(c,a) in IC.items():
        for r in ('drawable-nodpi','mipmap-nodpi','mipmap-anydpi-v26','values'): os.makedirs(f'{d}/res/{r}',exist_ok=True)
        s=f'<svg width="432" height="432" viewBox="0 0 432 432" style="display:block">{a}</svg>'; g.set_content('<style>body{margin:0}</style>'+s); g.screenshot(path=f'{d}/res/drawable-nodpi/icono_dibujo.png',omit_background=True)
        g.set_content(f'<style>body{{margin:0;background:{c}}}</style>'+s.replace('0 0 432 432','72 72 288 288')); g.screenshot(path=f'{d}/res/mipmap-nodpi/icono.png')
        open(f'{d}/res/mipmap-anydpi-v26/icono.xml','w').write(X); open(f'{d}/res/values/icono.xml','w').write(f'<?xml version="1.0" encoding="utf-8"?>\n<resources><color name="icono_fondo">{c}</color></resources>\n')
        ver+=f'<div style="width:200px;height:200px;border-radius:50%;overflow:hidden;background:{c}">{s.replace("0 0 432 432","72 72 288 288").replace("432","200")}</div>'
    g.set_viewport_size({'width':900,'height':220}); g.set_content(f'<body style="margin:10px;background:#111;display:flex;gap:20px">{ver}'); g.screenshot(path='out/f/iconos.png')
