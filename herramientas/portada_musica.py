"""Portada (1280x720), botón (320x180) e icono de «¿Qué suena?».  Uso: python3 herramientas/portada_musica.py"""
import base64
from playwright.sync_api import sync_playwright
INK='#10302A';PINE='#0E3B34';PINE2='#17503F';YEL='#FFC94A';ORA='#FF7A45';MOR='#5B3F8C'
F=base64.b64encode(open('app/assets/caveat-brush.woff2','rb').read()).decode()
def nota(x,y,s,c): return f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="0" cy="0" rx="26" ry="19" transform="rotate(-22)" fill="{c}"/><path d="M22 -8V-118L86 -134V-36" fill="none" stroke="{c}" stroke-width="12" stroke-linejoin="round"/><ellipse cx="64" cy="-28" rx="26" ry="19" transform="rotate(-22 64 -28)" fill="{c}"/></g>'
alturas=[90,170,250,140,300,210,120,260,180,100]
barras=''.join(f'<rect x="{80+i*58}" y="{560-h}" width="40" height="{h}" rx="14" fill="{YEL}"/>' for i,h in enumerate(alturas))
PORTADA=f'''<svg width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="{MOR}"/>{barras}
<circle cx="980" cy="350" r="210" fill="#C4532A"/><circle cx="980" cy="330" r="210" fill="{ORA}"/>
<text x="980" y="362" font-family="C" font-size="120" fill="#fff" text-anchor="middle">¡La sé!</text>
{nota(150,250,1.15,'#fff')}{nota(560,170,.8,'#fff')}{nota(700,520,.6,YEL)}</svg>'''
BOTON=f'<div style="width:320px;height:180px;background:{PINE2};display:flex;align-items:center;justify-content:center;color:{YEL};font:64px/.95 C;text-align:center">¿Qué suena?</div>'
def icono(fondo): return f'<svg width="432" height="432" viewBox="0 0 432 432">{f"<rect width=432 height=432 fill={MOR} />" if fondo else ""}{"".join(f"<rect x={176+i*38} y={320-h} width=26 height={h} rx=10 fill={YEL} />" for i,h in enumerate([60,120,170,100,140]))}{nota(110,250,.62,"#fff")}</svg>'
with sync_playwright() as w:
    b=w.chromium.launch(executable_path='/usr/bin/google-chrome')
    def foto(h,a,l,f,**k): g=b.new_page(viewport={'width':a,'height':l}); g.set_content(f'<style>@font-face{{font-family:C;src:url(data:font/woff2;base64,{F})}}body{{margin:0}}</style>'+h); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300); g.screenshot(path=f,**k); g.close()
    foto(PORTADA,1280,720,'musica/res/drawable-nodpi/portada.jpg',type='jpeg',quality=88); foto(BOTON,320,180,'musica/res/drawable-xhdpi/banner.png')
    foto(icono(False),432,432,'musica/res/drawable-nodpi/icono_dibujo.png',omit_background=True); foto(icono(True),432,432,'musica/res/mipmap-nodpi/icono.png')
