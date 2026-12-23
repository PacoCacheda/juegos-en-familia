"""Portada (1280x720), botón (320x180) e icono de «¿Quién sabe más?».  Uso: python3 herramientas/portada_trivial.py"""
import base64
from playwright.sync_api import sync_playwright
F=base64.b64encode(open('app/assets/caveat-brush.woff2','rb').read()).decode()
C=['#E8623A','#3D8BD9','#E8B020','#3FA35C']; S=['▲','◆','●','■']
def fichas(x,y,t,g):
    return ''.join(f'<g transform="translate({x+(i%2)*(t+g)} {y+(i//2)*(t+g)})"><rect width="{t}" height="{t}" rx="{t*.18}" fill="{C[i]}"/><text x="{t/2}" y="{t*.68}" font-size="{t*.5}" fill="#fff" text-anchor="middle" font-family="sans-serif">{S[i]}</text></g>' for i in range(4))
PORTADA=f'''<svg width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#2B6CB0"/>{fichas(110,130,210,26)}
<text x="900" y="300" font-family="C" font-size="300" fill="#FFC94A" text-anchor="middle">?</text>
<text x="900" y="520" font-family="C" font-size="96" fill="#fff" text-anchor="middle">¿Quién sabe</text><text x="900" y="620" font-family="C" font-size="96" fill="#fff" text-anchor="middle">más?</text></svg>'''
BOTON=f'<div style="width:320px;height:180px;background:#17503F;display:flex;align-items:center;justify-content:center;color:#FFC94A;font:58px/.95 C;text-align:center">¿Quién sabe más?</div>'
def icono(fondo): return f'<svg width="432" height="432" viewBox="0 0 432 432">{"<rect width=432 height=432 fill=#0E3B34 />" if fondo else ""}{fichas(126,126,80,20)}</svg>'
with sync_playwright() as w:
    b=w.chromium.launch(executable_path='/usr/bin/google-chrome')
    def foto(h,a,l,f,**k): g=b.new_page(viewport={'width':a,'height':l}); g.set_content(f'<style>@font-face{{font-family:C;src:url(data:font/woff2;base64,{F})}}body{{margin:0}}</style>'+h); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300); g.screenshot(path=f,**k); g.close()
    foto(PORTADA,1280,720,'trivial/res/drawable-nodpi/portada.jpg',type='jpeg',quality=88); foto(BOTON,320,180,'trivial/res/drawable-xhdpi/banner.png')
    foto(icono(False),432,432,'trivial/res/drawable-nodpi/icono_dibujo.png',omit_background=True); foto(icono(True),432,432,'trivial/res/mipmap-nodpi/icono.png')
