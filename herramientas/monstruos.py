"""Los monstruos de los juegos posando con accesorios. Dibujos propios."""
import math
from marcos import est,YEL,ORA
INK="#10302A";VIO="#5B3F8C";BLU="#2F7FC1";GRN="#3FA34D";RED="#E0403A"
u=[0]
def bicho(x,y,e,c,o=2):
    ojos='<circle cx="-24" cy="-78" r="21" fill="#fff"/><circle cx="24" cy="-78" r="21" fill="#fff"/><circle cx="-20" cy="-76" r="10" fill="%s"/><circle cx="20" cy="-76" r="10" fill="%s"/>'%(INK,INK) if o==2 else '<circle cy="-80" r="30" fill="#fff"/><circle cy="-77" r="14" fill="%s"/>'%INK
    cu={2:'<path d="M-50 -112C-62 -136 -62 -156 -58 -168C-38 -160 -24 -146 -18 -126ZM50 -112C62 -136 62 -156 58 -168C38 -160 24 -146 18 -126Z" fill="%s"/>'%c,1:'<path d="M0 -130V-160" stroke="%s" stroke-width="11" stroke-linecap="round"/><circle cy="-166" r="13" fill="%s"/>'%(c,c)}[o]
    return f'<g transform="translate({x} {y}) scale({e})">{cu}<path d="M-72 0C-74 -90 -50 -136 0 -136S74 -90 72 0Z" fill="{c}"/>{ojos}<path d="M-28 -42C-14 -22 14 -22 28 -42Z" fill="{INK}"/></g>'
def escena(x,y,k,tipo=0):
    """Los monstruos hacen de familia: aquí irá la foto."""
    u[0]+=1; i=f'e{u[0]}'
    pal=lambda x1,y1,x2,y2:f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#E8D3A6" stroke-width="7" stroke-linecap="round"/>'
    labios=lambda a,b:pal(a,b+10,a-6,b+130)+f'<path d="M{a-44} {b}C{a-26} {b-24} {a-12} {b-26} {a} {b-14}C{a+12} {b-26} {a+26} {b-24} {a+44} {b}C{a+22} {b+26} {a-22} {b+26} {a-44} {b}Z" fill="{RED}"/><path d="M{a-40} {b}C{a-16} {b+5} {a+16} {b+5} {a+40} {b}" fill="none" stroke="#9E2420" stroke-width="5"/>'
    gafas=lambda a,b:pal(a+58,b+10,a+84,b+150)+''.join(f'<g fill="none" stroke="{YEL}" stroke-width="11" stroke-linejoin="round"><polygon points="'+est(a+s,b,44,s/4).split('"')[1]+'"/></g>' for s in (-38,38))
    chis=lambda a,b,r:f'<g transform="rotate({r} {a} {b})"><rect x="{a-44}" y="{b-92}" width="88" height="86" rx="5" fill="{RED}"/><rect x="{a-44}" y="{b-34}" width="88" height="20" fill="{INK}"/><rect x="{a-72}" y="{b-10}" width="144" height="18" rx="8" fill="{RED}"/></g>'
    big=lambda a,b:pal(a+10,b+6,a+26,b+120)+f'<path d="M{a} {b-4}C{a-14} {b-24} {a-44} {b-20} {a-62} {b+6}C{a-42} {b+18} {a-16} {b+18} {a} {b+6}C{a+16} {b+18} {a+42} {b+18} {a+62} {b+6}C{a+44} {b-20} {a+14} {b-24} {a} {b-4}Z" fill="{INK}"/>'
    f=f'<rect width="760" height="488" fill="{"#F2D7B8" if tipo==0 else "#C9DDE8"}"/>'
    f+=''.join(f'<path d="M{a} 0H{a+26}V488H{a}Z" fill="{"#EBCBA5" if tipo==0 else "#BAD1DE"}"/>' for a in range(12,760,62))
    if tipo==0: f+=bicho(130,500,1.75,ORA,1)+bicho(610,500,1.6,BLU,1)+bicho(390,500,2.35,VIO)+bicho(262,500,1.05,GRN,1)+bicho(505,500,.95,YEL,2)+gafas(390,318)+labios(130,438)+chis(604,262,12)+big(262,460)
    elif tipo==1: f+=bicho(250,500,2.2,BLU,1)+bicho(500,500,2.3,VIO)+bicho(378,500,1.0,YEL,1)+chis(250,180,-10)+big(500,408)
    else: f+=bicho(380,500,2.9,ORA,1)+labios(380,396)
    return f'<svg x="{x}" y="{y}" width="{760*k}" height="{488*k}" viewBox="0 0 760 488">{f}</svg>'
