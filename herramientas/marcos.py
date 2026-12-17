"""Los cuatro marcos del Fotomatón: Navidad y Año Nuevo, horizontal y vertical. El hueco es 4:3, como la cámara del móvil, para no recortar a nadie.
Uso: python3 herramientas/marcos.py   (deja los PNG en fotomaton/assets)"""
import base64,math,random
YEL='#FFC94A';ORA='#FF7A45'
RED='#E0403A';GRN='#3FA34D';ORO='#E9B949'
def est(x,y,r,a=0,c='#F1F3F6'):
    p=' '.join(f'{x+(r if i%2==0 else r*.42)*math.sin(math.radians(a+i*36)):.1f},{y-(r if i%2==0 else r*.42)*math.cos(math.radians(a+i*36)):.1f}' for i in range(10))
    return f'<polygon points="{p}" fill="{c}"/>'
def copo(x,y,r,a=0):
    return f'<g transform="translate({x} {y}) rotate({a})" stroke="#fff" stroke-width="{max(3,r*.14):.1f}" stroke-linecap="round">'+''.join(f'<path d="M0 0V{-r}M0 {-r*.62:.1f}L{r*.26:.1f} {-r*.9:.1f}M0 {-r*.62:.1f}L{-r*.26:.1f} {-r*.9:.1f}" transform="rotate({k*60})" fill="none"/>' for k in range(6))+'</g>'
def brillo(i,c,cl,osc): # purpurina: puntos claros y oscuros sobre el color
    random.seed(7); d=''.join(f'<circle cx="{random.uniform(0,40):.1f}" cy="{random.uniform(0,40):.1f}" r="{random.uniform(.6,1.5):.1f}" fill="{cl if random.random()<.55 else osc}"/>' for _ in range(70))
    return f'<pattern id="{i}" width="40" height="40" patternUnits="userSpaceOnUse"><rect width="40" height="40" fill="{c}"/>{d}</pattern>'

X0,Y0,BAJO=80,104,110
def medidas(v): return (730,974,570,760) if v else (920,784,760,570) # ancho y alto del marco, y del hueco
def borde(v,r,ev,paso):
    """Sitios para estrellas o copos por los lados, dejando libres la cabecera, el letrero y lo que haya en «ev»."""
    W,H,a,b=medidas(v); random.seed(r); l=[]
    n=round((H-300)/paso)
    for k in range(n+1):
        y=150+(H-300)*k/n; big=k%2==0
        for x in (37,W-37):
            if not any(x0<x<x1 and y0<y<y1 for x0,y0,x1,y1 in ev): l.append((x+random.uniform(-4,4),y+random.uniform(-8,8),random.uniform(23,28) if big^(x>100) else random.uniform(14,18),random.uniform(-14,14)))
    return l
letrero=lambda i,v,t,tam,c:(lambda W,H:f'<path id="{i}t" d="M{W*.1:.0f} {H-26}C{W*.36:.0f} {H-52} {W*.64:.0f} {H-52} {W*.9:.0f} {H-26}" fill="none"/><text text-anchor="middle" style="font-family:\'Caveat Brush\',cursive;font-size:{tam}px;letter-spacing:2px" fill="{c}"><textPath href="#{i}t" startOffset="50%">{t}</textPath></text>')(*medidas(v)[:2])
hueco=lambda v:(lambda W,H,a,b:f'M0 0H{W}V{H}H0ZM{X0} {Y0}V{Y0+b}H{X0+a}V{Y0}Z')(*medidas(v))
def ano(i,v=False):
    W,H,a,b=medidas(v); c=W/2; bx,by=W-70,H-222
    arriba=[(40,44,30,-12),(c-218,58,15,8),(W-38,36,22,10)]+([] if v else [(118,66,20,8),(196,40,26,-6),(W-190,44,24,12),(W-114,76,32,-8)])
    abajo=[(44,H-50,26,10),(W-46,H-50,24,-10)]+([] if v else [(116,H-38,16,-8),(W-108,H-42,16,14)])
    g=f'<defs>{brillo(i+"v","#2F9E44","#A8F0B4","#1C6B2C")}{brillo(i+"r","#D8322C","#FFB0A8","#8F1A16")}{brillo(i+"p","#E9EBEF","#fff","#B9BEC8")}</defs>'
    g+=f'<path d="{hueco(v)}" fill="#16161B" fill-rule="evenodd"/><path d="M{X0} {Y0}H{X0+a}V{Y0+b}H{X0}Z" fill="none" stroke="#3A3A44" stroke-width="3"/>'+''.join(est(*q,c=f'url(#{i}p)') for q in arriba+abajo+borde(v,3,[(W-99,by-225,W,H)],98))
    n=lambda t,x,r:f'<text x="{x}" y="122" transform="rotate({r} {x} 80)" text-anchor="middle" style="font-family:\'Caveat Brush\',cursive;font-size:158px" fill="url(#{i}v)" stroke="#16161B" stroke-width="13" stroke-linejoin="round" paint-order="stroke">{t}</text>'
    g+=n('2',c-150,-8)+n('2',c+72,5)+n('7',c+166,9)
    g+=f'<g transform="translate({c-40} 74)"><circle r="69" fill="#16161B"/><circle r="60" fill="#E9B949"/><circle r="52" fill="#FBF6E6"/>'+''.join(f'<path d="M0 -47V{-36 if k%3==0 else -41}" stroke="#16161B" stroke-width="{6 if k%3==0 else 3.5}" transform="rotate({k*30})"/>' for k in range(12))+'<path d="M0 0V-38M0 0L-9 -23" stroke="#16161B" stroke-width="7" stroke-linecap="round"/><circle r="6" fill="#D8322C"/></g>'
    g+=f'<g transform="translate({bx} {by}) rotate(9)"><path d="M-13 -92H13V-58C13 -40 36 -30 36 0V92C36 101 30 106 22 106H-22C-30 106 -36 101 -36 92V0C-36 -30 -13 -40 -13 -58Z" fill="url(#{i}v)" stroke="#16161B" stroke-width="7"/><path d="M-15 -94H15V-56C6 -50 -6 -50 -15 -56Z" fill="{ORO}"/><rect x="-36" y="18" width="72" height="48" fill="#FBF6E6"/>{est(0,42,18,0,"#D8322C")}<path d="M-8 -108C-30 -130 -34 -152 -22 -168M2 -110C0 -140 6 -156 16 -172M12 -106C30 -118 40 -134 40 -150" fill="none" stroke="#FBF6E6" stroke-width="8" stroke-linecap="round"/><rect x="-32" y="-206" width="26" height="22" rx="5" fill="#C99A5B" transform="rotate(-24 -19 -195)"/></g>'
    return g+letrero(i,v,'¡Feliz Año Nuevo!',72 if not v else 64,f'url(#{i}r)')
def navi(i,v=False):
    W,H,a,b=medidas(v); c=W/2
    g=f'<defs>{brillo(i+"r","#D8322C","#FFB0A8","#8F1A16")}{brillo(i+"o","#E9B949","#FFF2C4","#A87B18")}<pattern id="{i}b" width="28" height="28" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="28" height="28" fill="#fff"/><rect width="14" height="28" fill="#D8322C"/></pattern></defs>'
    g+=f'<path d="{hueco(v)}" fill="#12583F" fill-rule="evenodd"/><path d="M{X0-7} {Y0-7}H{X0+a+7}V{Y0+b+7}H{X0-7}Z" fill="none" stroke="url(#{i}b)" stroke-width="15"/>'+''.join(copo(*q) for q in ([] if v else [(190,H-38,14,0),(W-190,H-38,14,12)])+borde(v,5,[(0,H-250,W,H)],98))
    # guirnalda: dos ondas a cada lado de la estrella
    def onda(x):
        m=c/2; d=abs(x-c); t=(d%m)/m; return 36+58*math.sin(math.pi*t)**.8
    xs=[k*6 for k in range(W//6+1)]; g+='<path d="M'+'L'.join(f'{x} {onda(x):.1f}' for x in xs)+'" fill="none" stroke="#0A3325" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>'
    paso=W/ (20 if not v else 16); pts=[(x,onda(x)) for k in range(int(W/paso)) for x in [paso*(k+.5)] if abs(x-c)>66]
    g+=''.join(f'<path d="M{x-15:.0f} {y+6:.0f}L{x:.0f} {y-18:.0f}L{x+15:.0f} {y+6:.0f}M{x-9:.0f} {y+18:.0f}L{x:.0f} {y-4:.0f}L{x+9:.0f} {y+18:.0f}" stroke="#2F8F5B" stroke-width="7" fill="none" stroke-linecap="round"/>' for x,y in pts)
    g+=''.join(f'<circle cx="{x:.0f}" cy="{y+14:.0f}" r="11" fill="{[YEL,"#fff",ORA,"#8FD0F2"][k%4]}"/>' for k,(x,y) in enumerate(pts))
    bola=lambda x,y,r,f:f'<path d="M{x} {y-r-34}V{y-r}" stroke="#FBF6E6" stroke-width="4"/><rect x="{x-8}" y="{y-r-9}" width="16" height="12" rx="3" fill="#E9B949"/><circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/><path d="M{x-r*.5:.0f} {y-r*.35:.0f}C{x-r*.35:.0f} {y-r*.62:.0f} {x-r*.1:.0f} {y-r*.7:.0f} {x+r*.1:.0f} {y-r*.68:.0f}" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/>'
    g+=bola(122,152,32,f'url(#{i}r)')+bola(176,128,21,f'url(#{i}o)')+bola(W-122,152,32,f'url(#{i}o)')+bola(W-176,128,21,f'url(#{i}r)')
    g+=f'<g transform="translate({c} 66)">{est(0,0,62,0,"#0A3325")}{est(0,0,52,0,"url(#"+i+"o)")}</g>'
    return g+letrero(i,v,'¡Feliz Navidad!',74 if not v else 62,'#FBF6E6')+poner(i,'#FBF6E6',[(82,H-10,1.18,arbol(f'url(#{i}o)')),(W-80,H-8,'-1.14 1.14',noel())])

INK='#10302A';VIO='#5B3F8C';BLU='#2F7FC1'
CB="font-family:'Caveat Brush',cursive"; SE="font-family:'DejaVu Serif','Liberation Serif',serif;font-weight:700"
def fondo(v,c): return f'<path d="{hueco(v)}" fill="{c}" fill-rule="evenodd"/>'
def filo(v,c,g,d): W,H,a,b=medidas(v); return f'<rect x="{X0-d}" y="{Y0-d}" width="{a+2*d}" height="{b+2*d}" fill="none" stroke="{c}" stroke-width="{g}"/>'
def txt(x,y,t,tam,c,st=CB,mas=''): return f'<text x="{x}" y="{y}" text-anchor="middle" style="{st};font-size:{tam}px" fill="{c}" {mas}>{t}</text>'
# Motivos de las esquinas. Se apoyan en (0,0), miden unos 140 de ancho y 210 de alto, y llevan un contorno del color del marco para despegarse de la foto.
def poner(i,c,l): return f'<defs><filter id="{i}k" x="-20%" y="-20%" width="140%" height="140%"><feMorphology in="SourceAlpha" operator="dilate" radius="5" result="m"/><feFlood flood-color="{c}"/><feComposite in2="m" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'+''.join(f'<g filter="url(#{i}k)"><g transform="translate({x} {y}) scale({e})">{d}</g></g>' for x,y,e,d in l)
caja=lambda x,y,w,h,p,q,g=0:f'<g transform="translate({x} {y}) rotate({g})"><rect x="{-w/2}" y="{-h}" width="{w}" height="{h}" rx="5" fill="{p}"/><rect x="-7" y="{-h}" width="14" height="{h}" fill="{q}"/><rect x="{-w/2}" y="{-h*.6:.0f}" width="{w}" height="13" fill="{q}"/><path d="M0 {-h}C-30 {-h-32} -42 {-h-4} 0 {-h}C42 {-h-4} 30 {-h-32} 0 {-h}Z" fill="none" stroke="{q}" stroke-width="9"/></g>'
def arbol(o):
    b=lambda x,y,c:f'<circle cx="{x}" cy="{y}" r="8.500" fill="{c}"/><circle cx="{x-3}" cy="{y-3}" r="2.500" fill="#fff" opacity=".85"/>'
    g='<rect x="-11" y="-30" width="22" height="24" fill="#6E4525"/><path d="M-27 -14H27L21 0H-21Z" fill="#E0403A"/>'
    for y,w,h,c in((-26,68,70,'#1F7A4D'),(-72,54,62,'#278C59'),(-116,40,58,'#31A069')): g+=f'<path d="M0 {y-h}L{w} {y}C{w*.66:.0f} {y+9} {w*.36:.0f} {y+1} 0 {y+7}C{-w*.36:.0f} {y+1} {-w*.66:.0f} {y+9} {-w} {y}Z" fill="{c}"/>'
    g+=''.join(f'<path d="M{-w} {y}C{-w*.4:.0f} {y+17} {w*.4:.0f} {y+9} {w*.86:.0f} {y-14}" stroke="#FFE7A6" stroke-width="5" fill="none" stroke-linecap="round"/>' for w,y in((47,-52),(36,-98),(22,-140)))
    return g+b(-40,-34,'#E0403A')+b(-4,-28,YEL)+b(34,-38,'#8FD0F2')+b(-24,-80,ORA)+b(18,-76,'#E0403A')+b(-12,-122,'#8FD0F2')+b(14,-118,YEL)+est(0,-176,23,0,o)
def noel():
    R='#E0403A'
    return f'<path d="M42 -64C66 -70 82 -86 86 -106" stroke="{R}" stroke-width="27" fill="none" stroke-linecap="round"/><path d="M74 -108L99 -103" stroke="#fff" stroke-width="13" stroke-linecap="round"/><circle cx="89" cy="-123" r="15" fill="#1F6B45"/><path d="M-58 0C-64 -50 -48 -96 0 -96S64 -50 58 0Z" fill="{R}"/><path d="M-50 -58C-66 -42 -66 -26 -50 -20" stroke="{R}" stroke-width="25" fill="none" stroke-linecap="round"/><circle cx="-40" cy="-20" r="13" fill="#1F6B45"/><rect x="-8" y="-62" width="16" height="62" fill="#fff"/><path d="M-60 -30C-20 -22 20 -22 60 -30V-13C20 -6 -20 -6 -60 -13Z" fill="{INK}"/><rect x="-13" y="-30" width="26" height="23" rx="4" fill="none" stroke="{YEL}" stroke-width="6"/><circle cx="-40" cy="-20" r="13" fill="#1F6B45"/>'\
     f'<circle cy="-118" r="37" fill="#F6C9A4"/><path d="M-41 -122C-48 -74 -22 -50 0 -50S48 -74 41 -122C32 -104 18 -104 0 -107C-18 -104 -32 -104 -41 -122Z" fill="#fff"/><path d="M0 -105C-8 -114 -24 -112 -29 -98C-19 -90 -6 -92 0 -101C6 -92 19 -90 29 -98C24 -112 8 -114 0 -105Z" fill="#E4EAF0"/><path d="M-9 -90C-4 -83 4 -83 9 -90Z" fill="{R}"/><circle cy="-113" r="8" fill="#EE9A78"/><circle cx="-14" cy="-125" r="4.500" fill="{INK}"/><circle cx="14" cy="-125" r="4.500" fill="{INK}"/><circle cx="-25" cy="-113" r="6" fill="#F2A58C"/><circle cx="25" cy="-113" r="6" fill="#F2A58C"/><path d="M-38 -138C-34 -188 10 -204 42 -184C54 -176 58 -162 54 -148C48 -158 40 -164 31 -164C36 -156 38 -148 38 -138Z" fill="{R}"/><circle cx="54" cy="-144" r="12" fill="#fff"/><rect x="-46" y="-149" width="92" height="20" rx="10" fill="#fff"/>'
def reno():
    c='<path d="M-20 -140C-34 -156 -38 -176 -34 -198M-35 -170C-48 -172 -58 -182 -60 -196M-27 -154C-42 -152 -56 -156 -64 -166" stroke="#C99A5B" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    p=''.join(f'<path d="M{x-5} {-30+(k%2)*8}L{x} {-25+(k%2)*8}L{x+5} {-30+(k%2)*8}" stroke="#FFF4E0" stroke-width="4" fill="none"/>' for k,x in enumerate(range(-48,52,12)))
    return f'{c}<g transform="scale(-1 1)">{c}</g><path d="M-60 0C-64 -44 -44 -66 0 -66S64 -44 60 0Z" fill="#1F6B45"/>{p}<rect x="-60" y="-11" width="120" height="11" fill="#FFF4E0"/><path d="M-32 -126C-54 -144 -70 -134 -68 -122C-62 -108 -44 -106 -30 -114ZM32 -126C54 -144 70 -134 68 -122C62 -108 44 -106 30 -114Z" fill="#8A5A34"/><path d="M0 -150C-34 -150 -42 -122 -34 -98C-30 -72 -22 -54 0 -54S30 -72 34 -98C42 -122 34 -150 0 -150Z" fill="#A06A3E"/><ellipse cy="-77" rx="27" ry="23" fill="#E2BC8E"/><circle cy="-88" r="13" fill="#FF4B3E"/><circle cx="-4" cy="-92" r="3.500" fill="#fff"/><path d="M-11 -68C-5 -61 5 -61 11 -68" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/><circle cx="-15" cy="-115" r="9" fill="#fff"/><circle cx="15" cy="-115" r="9" fill="#fff"/><circle cx="-14" cy="-114" r="5" fill="{INK}"/><circle cx="14" cy="-114" r="5" fill="{INK}"/>'
def ovillo():
    G='#1F6B45'
    return f'<path d="M-52 -150L34 -30M52 -156L-32 -30" stroke="#E6C48F" stroke-width="9" stroke-linecap="round"/><circle cx="-54" cy="-153" r="10" fill="#E0403A"/><circle cx="54" cy="-159" r="10" fill="#E0403A"/><circle cy="-58" r="58" fill="{G}"/><g fill="none" stroke="#63B48C" stroke-width="6" stroke-linecap="round"><path d="M-50 -72C-30 -108 10 -116 34 -100M-54 -52C-34 -90 14 -100 46 -84M-50 -34C-26 -72 20 -80 54 -62M-38 -18C-14 -52 24 -58 54 -42M-18 -6C2 -30 26 -34 46 -24M-38 -96C-46 -76 -40 -50 -20 -36"/></g><path d="M34 -10C58 4 66 -4 74 -14" stroke="{G}" stroke-width="7" fill="none" stroke-linecap="round"/>'
def duende():
    V='#57B947'; R='#E0403A'
    return f'<path d="M-40 -66C-62 -80 -70 -98 -66 -116" stroke="{V}" stroke-width="22" fill="none" stroke-linecap="round"/><circle cx="-66" cy="-126" r="12" fill="#F6C9A4"/><path d="M-50 0C-56 -46 -40 -76 0 -76S56 -46 50 0Z" fill="{V}"/><path d="M44 -56C58 -44 58 -30 44 -22" stroke="{V}" stroke-width="20" fill="none" stroke-linecap="round"/><circle cx="36" cy="-20" r="11" fill="#F6C9A4"/><path d="M-52 -26H52V-12H-52Z" fill="{INK}"/><rect x="-11" y="-29" width="22" height="20" rx="3" fill="{YEL}"/><path d="M-46 -70L-28 -52L-14 -66L0 -48L14 -66L28 -52L46 -70C20 -84 -20 -84 -46 -70Z" fill="{R}"/><path d="M-30 -112L-66 -122C-62 -102 -46 -92 -30 -94ZM30 -112L66 -122C62 -102 46 -92 30 -94Z" fill="#EDB88E"/><circle cy="-104" r="36" fill="#F6C9A4"/><circle cx="-13" cy="-106" r="5" fill="{INK}"/><circle cx="13" cy="-106" r="5" fill="{INK}"/><circle cx="-23" cy="-94" r="6" fill="#F2A58C"/><circle cx="23" cy="-94" r="6" fill="#F2A58C"/><path d="M-13 -91C-7 -80 7 -80 13 -91Z" fill="#9E2420"/><path d="M-38 -118C-32 -160 -8 -196 34 -200C26 -186 36 -150 38 -118Z" fill="{V}"/><rect x="-43" y="-129" width="86" height="17" rx="8" fill="{R}"/><circle cx="36" cy="-199" r="10" fill="{YEL}"/>'
def camello():
    A='#D9A35C'; O='#B98140'
    return f'<path d="M-46 -60V-4M-28 -58V-4M22 -58V-4M40 -60V-4" stroke="{O}" stroke-width="13" stroke-linecap="round"/><path d="M-46 -60V-4M40 -60V-4" stroke="{A}" stroke-width="13" stroke-linecap="round"/><path d="M-58 -82C-70 -70 -70 -54 -64 -42" stroke="{O}" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M-60 -70C-62 -96 -44 -104 -36 -108C-30 -140 0 -140 8 -106C30 -104 40 -100 48 -116C54 -130 52 -142 52 -152L72 -146C76 -112 70 -62 44 -52C10 -44 -54 -44 -60 -70Z" fill="{A}"/><path d="M42 -164C50 -180 70 -178 82 -164C96 -160 98 -144 84 -142C68 -138 46 -142 42 -164Z" fill="{A}"/><path d="M48 -172L42 -186L58 -178Z" fill="{O}"/><circle cx="66" cy="-164" r="4.500" fill="{INK}"/><path d="M78 -148C84 -146 90 -148 92 -152" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M-46 -104C-36 -144 6 -146 16 -106L22 -62C2 -54 -34 -54 -50 -62Z" fill="#C8322D"/><path d="M-49 -70C-32 -62 4 -62 21 -70" stroke="{YEL}" stroke-width="7" fill="none"/><path d="M50 -130L74 -126" stroke="#8E4FC9" stroke-width="8" stroke-linecap="round"/><circle cx="62" cy="-117" r="7" fill="{YEL}"/>'+caja(-14,-128,46,38,'#2F9E44','#FFC94A',-4)
def reyes(i,v=False):
    W,H,a,b=medidas(v); c=W/2; random.seed(11)
    g=f'<defs>{brillo(i+"o","#E9B949","#FFF2C4","#A87B18")}</defs>'+fondo(v,'#1D2858')+filo(v,f'url(#{i}o)',9,5)
    g+=''.join(est(*q,c=f'url(#{i}o)') for q in borde(v,9,[(0,H-240,W,H)],96))+''.join(f'<circle cx="{random.uniform(8,W-8):.0f}" cy="{y:.0f}" r="{random.uniform(1.6,3.4):.1f}" fill="#fff"/>' for y in [random.uniform(8,90) for _ in range(34)])
    def corona(x,y,r,p,e=1): return f'<g transform="translate({x} {y}) rotate({r}) scale({e})"><path d="M-58 34L-66 -22L-32 4L0 -40L32 4L66 -22L58 34Z" fill="url(#{i}o)" stroke="#1D2858" stroke-width="7" stroke-linejoin="round" paint-order="stroke"/><rect x="-58" y="30" width="116" height="17" rx="5" fill="{p}"/>'+''.join(f'<circle cx="{q}" cy="{w}" r="8" fill="{p}"/>' for q,w in((-66,-26),(0,-44),(66,-26)))+''.join(f'<circle cx="{q}" cy="38" r="5" fill="#fff"/>' for q in(-34,0,34))+'</g>'
    g+=corona(c-160,66,-9,'#D8322C')+corona(c+160,66,9,'#2F9E44')+corona(c,60,0,'#8E4FC9',1.12)
    reg=lambda x,y,w,h,p,q,r:f'<g transform="translate({x} {y}) rotate({r})"><rect x="{-w/2}" y="{-h}" width="{w}" height="{h}" rx="5" fill="{p}" stroke="#1D2858" stroke-width="6" paint-order="stroke"/><rect x="-8" y="{-h}" width="16" height="{h}" fill="{q}"/><rect x="{-w/2}" y="{-h*.62:.0f}" width="{w}" height="15" fill="{q}"/><path d="M0 {-h}C-34 {-h-38} -46 {-h-6} 0 {-h}C46 {-h-6} 34 {-h-38} 0 {-h}Z" fill="none" stroke="{q}" stroke-width="10"/></g>'
    g+=reg(W-62,H-18,92,98,BLU,'#FFC94A',3)+reg(W-50,H-114,60,46,ORA,'#fff',-5)
    return g+letrero(i,v,'¡Ya vienen los Reyes!' ,64 if not v else 48,'#FFE7A6')+poner(i,'#1D2858',[(86,H-10,1.15,camello())])
def fiesta(i,v=False):
    W,H,a,b=medidas(v); random.seed(4); P=[YEL,ORA,'#fff','#7FD1AE','#8FD0F2','#F48FB1']
    g=fondo(v,VIO)+filo(v,'#fff',7,4)
    for k in range(150 if not v else 140):
        x,y=random.uniform(0,W),random.uniform(0,H)
        if X0-14<x<W-X0+14 and Y0-14<y<H-BAJO+14 or (y>H-BAJO and abs(x-W/2)<W*.36): continue
        c,r=P[k%6],random.uniform(0,180); g+=f'<rect x="-5" y="-9" width="10" height="18" rx="2" fill="{c}" transform="translate({x:.0f} {y:.0f}) rotate({r:.0f})"/>' if k%3 else f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="{c}"/>'
    n=11 if not v else 9; w=W/n; cu=lambda x:18+46*math.sin(math.pi*x/W)
    g+='<path d="M'+'L'.join(f'{x} {cu(x):.1f}' for x in range(0,W+1,10))+'" fill="none" stroke="#fff" stroke-width="6"/>'+''.join(f'<path d="M{k*w+7:.0f} {cu(k*w+7):.0f}L{(k+1)*w-7:.0f} {cu((k+1)*w-7):.0f}L{(k+.5)*w:.0f} {cu((k+.5)*w)+66:.0f}Z" fill="{[YEL,ORA,"#7FD1AE","#F48FB1","#8FD0F2"][k%5]}" stroke="{VIO}" stroke-width="3"/>' for k in range(n))
    def globo(x,y,r,c): return f'<path d="M{x} {y+r*1.2:.0f}C{x-20} {y+r*2} {x+18} {y+r*2.6:.0f} {x-4} {y+r*3.5:.0f}" fill="none" stroke="#fff" stroke-width="4"/><path d="M{x-9} {y+r*1.36:.0f}L{x} {y+r*1.1:.0f}L{x+9} {y+r*1.36:.0f}Z" fill="{c}"/><ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*1.2:.0f}" fill="{c}" stroke="{VIO}" stroke-width="5" paint-order="stroke"/><path d="M{x-r*.5:.0f} {y-r*.3:.0f}C{x-r*.45:.0f} {y-r*.7:.0f} {x-r*.2:.0f} {y-r*.85:.0f} {x} {y-r*.85:.0f}" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" opacity=".75"/>'
    g+=globo(88,H*.50,36,'#8FD0F2')+globo(40,H*.40,40,ORA)+globo(W-92,H*.47,36,YEL)+globo(W-40,H*.58,40,'#F48FB1')
    return g+letrero(i,v,'¡Menuda fiesta!',76,'#FFC94A')
def monstruos(i,v=False):
    W,H,a,b=medidas(v); from monstruos import bicho
    cuadro=''.join(f'<rect x="{x}" y="{y}" width="44" height="44" fill="#FF8F60"/>' for y in range(0,H,44) for x in range((y//44%2)*44,W,88))
    g=f'<defs><clipPath id="{i}c"><path d="{hueco(v)}" clip-rule="evenodd"/></clipPath><clipPath id="{i}m"><rect width="{W}" height="{H}"/></clipPath></defs>'+fondo(v,ORA)+f'<g clip-path="url(#{i}c)">{cuadro}</g>'+filo(v,INK,9,4)
    g+=f'<g clip-path="url(#{i}m)"><g transform="translate({W*.24:.0f} {Y0+3})">{bicho(0,0,.64,BLU,1)}</g>{bicho(W*.76,Y0+3,.62,"#3FA34D",1)}{bicho(W*.5,Y0+3,.6,YEL)}'
    g+=f'{bicho(66,H+30,1.5,VIO)}{bicho(W-62,H+24,1.28,"#E0403A",1)}'
    g+=''.join(f'<g fill="{c}">'+''.join(f'<ellipse cx="{x+d}" cy="{Y0+6}" rx="9" ry="13"/>' for d in(-11,11))+'</g>' for x,c in((W*.24-62,BLU),(W*.24+62,BLU),(W*.5-60,YEL),(W*.5+60,YEL),(W*.76-60,"#3FA34D"),(W*.76+60,"#3FA34D")))+'</g>'
    return g+txt(W/2,H-30,'¡Cara de monstruo!',62 if not v else 47,INK)
def periodico(i,v=False):
    W,H,a,b=medidas(v); random.seed(2); T='#26231E'
    g=fondo(v,'#F3EDDD')+filo(v,T,4,2)+f'<path d="M22 20H{W-22}M22 92H{W-22}" stroke="{T}" stroke-width="4"/><path d="M22 70H{W-22}" stroke="{T}" stroke-width="2"/>'
    g+=txt(W/2,62,'EL DIARIO FAMILIAR',44 if not v else 40,T,SE,'letter-spacing="3"')+txt(W/2,87,'Edición de fiesta, hecha en casa',15,T,SE)
    for x in (16,W-68):
        y=116
        while y<H-128:
            n=random.randint(6,10); g+=f'<rect x="{x}" y="{y}" width="{random.randint(34,52)}" height="8" fill="{T}"/>'; y+=17
            for _ in range(n):
                if y>H-128: break
                g+=f'<rect x="{x}" y="{y}" width="{random.choice((52,52,50,47,52))}" height="3.500" fill="#9C958A"/>'; y+=9
            y+=12
    g+=f'<rect x="22" y="{H-94}" width="{W-44}" height="3" fill="{T}"/>'
    return g+txt(W/2,H-48,'¡Última hora: qué guapos!',46 if not v else 37,T,SE)+txt(W/2,H-20,'Testigos aseguran que nadie parpadeó en la foto',19 if not v else 18,'#5C564C',SE.replace('700','400'))
def busca(i,v=False):
    W,H,a,b=medidas(v); random.seed(8); T='#4A2A14'
    g=fondo(v,'#8A5A33')+''.join(f'<path d="M0 {y}H{X0-6}M{W-X0+6} {y}H{W}" stroke="#6E4525" stroke-width="5"/>' for y in range(86,H,118))
    p=[(x,14+random.uniform(-7,7)) for x in range(16,W-10,26)]+[(W-14+random.uniform(-7,5),y) for y in range(20,H-12,26)]+[(x,H-14+random.uniform(-6,7)) for x in range(W-16,10,-26)]+[(14+random.uniform(-5,7),y) for y in range(H-20,12,-26)]
    g=f'<defs><clipPath id="{i}c"><path d="{hueco(v)}" clip-rule="evenodd"/></clipPath></defs>'+g+f'<g clip-path="url(#{i}c)"><path d="M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in p)+'Z" fill="#E6C48F"/>'+''.join(f'<circle cx="{random.uniform(20,W-20):.0f}" cy="{random.uniform(20,H-20):.0f}" r="{random.uniform(8,34):.0f}" fill="#D6AE74" opacity=".55"/>' for _ in range(46))+'</g>'+filo(v,T,7,4)
    g+=''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="#5B6168"/><circle cx="{x-2.5}" cy="{y-2.5}" r="3" fill="#C9CED4"/>' for x,y in((38,38),(W-38,38),(38,H-38),(W-38,H-38)))
    return g+txt(W/2,82,'SE BUSCA',72,T,SE,'letter-spacing="10"')+txt(W/2,H-58,'por comerse el último turrón',36 if not v else 30,T,SE)+txt(W/2,H-26,'Recompensa: otro turrón',23,T,SE)
def museo(i,v=False):
    W,H,a,b=medidas(v)
    g=f'<defs>{brillo(i+"o","#D9A638","#FFEFB8","#9A6E14")}</defs>'+fondo(v,f'url(#{i}o)')
    for d,c,w in ((78,'#7A5410',6),(64,'#F7DC8C',5),(50,'#A87B18',10),(30,'#F7DC8C',5),(17,'#7A5410',7),(6,'#FFF2C4',6)):
        g+=f'<rect x="{X0-d}" y="{Y0-d}" width="{a+2*d}" height="{b+2*d}" rx="{max(0,d-20)/3:.0f}" fill="none" stroke="{c}" stroke-width="{w}"/>'
    flor=lambda x,y,r,e=1:f'<g transform="translate({x} {y}) rotate({r}) scale({e})"><path d="M0 0C-12 -40 -54 -46 -62 -14C-66 12 -34 22 -24 2M0 0C-40 -12 -46 -54 -14 -62C12 -66 22 -34 2 -24" fill="none" stroke="#7A5410" stroke-width="17" stroke-linecap="round"/><path d="M0 0C-12 -40 -54 -46 -62 -14C-66 12 -34 22 -24 2M0 0C-40 -12 -46 -54 -14 -62C12 -66 22 -34 2 -24" fill="none" stroke="#F7DC8C" stroke-width="8" stroke-linecap="round"/><circle r="17" fill="#7A5410"/><circle r="11" fill="#FFF2C4"/></g>'
    g+=flor(70,80,0)+flor(W-70,80,90)+flor(W-70,H-86,180)+flor(70,H-86,270)+flor(W/2,52,45,.85)
    return g+f'<rect x="{W/2-170}" y="{H-86}" width="340" height="66" rx="8" fill="#2B2118" stroke="#F7DC8C" stroke-width="4"/>'+txt(W/2,H-50,'Obra maestra',31,'#F7DC8C',SE)+txt(W/2,H-30,'Autor desconocido, estaba haciendo la foto',13.5,'#F7DC8C',SE.replace('700','400'))
def cine(i,v=False):
    W,H,a,b=medidas(v)
    g=fondo(v,'#17171B')+''.join(f'<rect x="{x}" y="{y}" width="36" height="28" rx="7" fill="#F3F1EA"/>' for x in (20,W-56) for y in range(22,H-120 if 0 else H-30,52))+filo(v,'#F3F1EA',5,3)
    g+=txt(W/2,82,'¡Luces, cámara… acción!',66 if not v else 54,YEL)
    x,y=W-182,H-172
    g+=f'<g transform="translate({x} {y}) rotate(-7)"><rect x="-12" y="30" width="172" height="112" rx="8" fill="#26262C" stroke="#F3F1EA" stroke-width="5"/><g transform="rotate(-13 -8 26)"><rect x="-12" y="-4" width="172" height="30" rx="4" fill="#F3F1EA"/>'+''.join(f'<path d="M{k*40-2} -4H{k*40+18}L{k*40+4} 26H{k*40-16 if k else -12}Z" fill="#17171B"/>' for k in range(4))+f'</g><path d="M-12 66H160M50 66V104M104 66V104M-12 104H160" stroke="#F3F1EA" stroke-width="3"/>'+txt(19,96,'27',28,'#F3F1EA')+txt(77,96,'1',28,'#F3F1EA')+txt(132,96,'ya',28,'#F3F1EA')+txt(74,132,'Toma buena',25,YEL)+'</g>'
    return g+f'<text x="{82}" y="{H-36}" style="{CB};font-size:{58 if not v else 46}px" fill="#F3F1EA">Una familia de película</text>'

def dentro(v,x,y,m=0): W,H,a,b=medidas(v); return X0-m<x<W-X0+m and Y0-m<y<H-BAJO+m
def jersey(i,v=False):
    W,H,a,b=medidas(v); R,C,G='#B5252B','#FFF4E0','#1F6B45'; t=10
    # dibujos de punto: cada letra es una puntada
    ab=["....c....","...ccc...","..ccccc..","...ccc...","..ccccc..",".ccccccc.","....c....","........."]
    re=["c.c...c.c","ccc...ccc",".cc...cc.","..ccccc..","..cgcgc..","..ccccc..","...crc...","........."]
    co=["...c...","c..c..c",".c.c.c.","..ccc..","ccccccc","..ccc..",".c.c.c.","c..c..c","...c..."]
    nx,ny=W//t,math.ceil(H/t); m=[[R]*nx for _ in range(ny)]; col={'c':C,'g':G,'r':R}
    def pinta(x,y,d):
        for q,f in enumerate(d):
            for p,c in enumerate(f):
                if c!='.' and 0<=x+p<nx and 0<=y+q<ny: m[y+q][x+p]=col[c]
    for x in range(nx):
        for y in (0,ny-1): m[y][x]=G if x%2 else C
    n=nx//11; o=(nx-n*11)//2+1
    for q in range(n): pinta(o+q*11,1,re if q%2 else ab)
    for x in range(nx): m[9][x]=G if (x//2)%2 else C
    for lado in (0,nx-7):
        y=12
        while y<ny-20: pinta(lado,y,co); y+=14 if (ny-32)%14<8 else 13
    g=f'<defs><clipPath id="{i}c"><path d="{hueco(v)}" clip-rule="evenodd"/></clipPath></defs>'+fondo(v,'#7E1418')+f'<g clip-path="url(#{i}c)">'
    for y in range(ny):
        for x in range(nx):
            if not dentro(v,x*t+5,y*t+5,-9) : X,Y=x*t,y*t; g+=f'<path d="M{X+.6} {Y}L{X+5} {Y+4.6}L{X+9.4} {Y}V{Y+5.6}L{X+5} {Y+10.2}L{X+.6} {Y+5.6}Z" fill="{m[y][x]}"/>'
    g+='</g>'+filo(v,C,8,4)
    p=176 if not v else 152
    return g+f'<rect x="{p}" y="{H-88}" width="{W-2*p}" height="66" rx="14" fill="{C}"/><rect x="{p+6}" y="{H-82}" width="{W-2*p-12}" height="54" rx="10" fill="none" stroke="{R}" stroke-width="3" stroke-dasharray="10 7"/>'+txt(W/2,H-41 if not v else H-43,'Jersey feo, foto bonita',50 if not v else 40,G)+poner(i,C,[(80,H-6,1.12,reno()),(W-76,H-12,1.06,ovillo())])
def nieve(i,v=False):
    W,H,a,b=medidas(v); random.seed(6); A='#3E8FBF'
    g=fondo(v,A)+''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.uniform(2.5,7):.1f}" fill="#fff" opacity="{random.uniform(.65,1):.2f}"/>' for x,y in [(random.uniform(4,W-4),random.uniform(4,H-130)) for _ in range(260)] if not dentro(v,x,y,16))
    g+=filo(v,'#fff',12,5)+f'<path d="M{X0-16} {Y0+2}C{X0-22} {Y0-34} {X0+60} {Y0-42} {X0+a*.2:.0f} {Y0-30}S{X0+a*.42:.0f} {Y0-46} {X0+a*.6:.0f} {Y0-30}S{X0+a*.86:.0f} {Y0-44} {X0+a+6} {Y0-30}S{X0+a+18} {Y0-8} {X0+a+14} {Y0+3}Z" fill="#fff"/>'
    x=X0+8
    while x<X0+a-14: w,l=random.uniform(15,25),random.uniform(16,50); g+=f'<path d="M{x:.0f} {Y0}H{x+w:.0f}L{x+w/2:.0f} {Y0+l:.0f}Z" fill="#E8F6FC" stroke="#A9D6EA" stroke-width="2"/>'; x+=w+random.uniform(0,16)
    pino=lambda x,y,e:f'<g transform="translate({x} {y}) scale({e})"><rect x="-9" y="-16" width="18" height="30" fill="#6E4525"/><path d="M0 -150L44 -92H24L60 -48H32L74 -8H-74L-32 -48H-60L-24 -92H-44Z" fill="#1F6B45"/><path d="M0 -150L20 -124C8 -114 -8 -114 -20 -124ZM-24 -92H24L36 -77C18 -66 -18 -66 -36 -77ZM-32 -48H32L46 -34C20 -22 -20 -22 -46 -34Z" fill="#fff"/></g>'
    g+=pino(W-52,H-70,1.12)+pino(W-118,H-52,.72)
    g+=f'<path d="M0 {H}V{H-84}C{W*.14:.0f} {H-116} {W*.26:.0f} {H-70} {W*.42:.0f} {H-84}S{W*.72:.0f} {H-70} {W*.82:.0f} {H-82}S{W*.95:.0f} {H-104} {W} {H-84}V{H}Z" fill="#fff"/>'
    g+=f'<g transform="translate(74 {H-48})"><path d="M-40 -74L-74 -104M-66 -97L-78 -90M44 -74L80 -108M72 -100L86 -96" stroke="#6E4525" stroke-width="7" stroke-linecap="round"/><circle cy="-36" r="50" fill="#fff" stroke="{A}" stroke-width="4"/><circle cy="-112" r="36" fill="#fff" stroke="{A}" stroke-width="4"/><path d="M-34 -84C-14 -72 14 -72 34 -84L36 -70C14 -56 -14 -56 -36 -70ZM16 -70L34 -34L18 -30L4 -66Z" fill="#E0403A"/><circle cx="-12" cy="-118" r="5" fill="{INK}"/><circle cx="12" cy="-118" r="5" fill="{INK}"/><path d="M0 -110L34 -103L0 -99Z" fill="{ORA}"/><circle cy="-36" r="5" fill="{INK}"/><circle cy="-16" r="5" fill="{INK}"/><rect x="-36" y="-150" width="72" height="11" rx="5" fill="{INK}"/><rect x="-24" y="-190" width="48" height="44" rx="4" fill="{INK}"/><rect x="-24" y="-160" width="48" height="10" fill="#E0403A"/></g>'
    return g+txt(W*.52,H-24,'¡Bajo cero y tan guapos!',52 if not v else 41,'#1E5F87')
def regalo(i,v=False):
    W,H,a,b=medidas(v); R='#1F7A4D'; c=W/2
    g=f'<defs>{brillo(i+"o","#E9B949","#FFF2C4","#A87B18")}<clipPath id="{i}c"><path d="{hueco(v)}" clip-rule="evenodd"/></clipPath></defs>'+fondo(v,R)+f'<g clip-path="url(#{i}c)">'+''.join(f'<path d="M{x+(y//46%2)*23} {y-9}L{x+(y//46%2)*23+9} {y}L{x+(y//46%2)*23} {y+9}L{x+(y//46%2)*23-9} {y}Z" fill="#5FB487"/>' for y in range(0,H+20,46) for x in range(0,W+30,46))
    g+=f'<rect x="{c-38}" width="76" height="{H}" fill="#E0403A"/><rect x="{c-26}" width="52" height="{H}" fill="url(#{i}o)"/><rect y="{H*.48-38:.0f}" width="{W}" height="76" fill="#E0403A"/><rect y="{H*.48-26:.0f}" width="{W}" height="52" fill="url(#{i}o)"/></g>'+filo(v,'#fff',8,4)
    laz=f'<path d="M0 0C-34 -74 -152 -86 -158 -26C-160 34 -54 34 0 0Z" fill="#E0403A" stroke="#9E2420" stroke-width="6"/><path d="M-22 -8C-54 -42 -118 -50 -122 -22C-120 4 -62 8 -22 -8Z" fill="#9E2420"/>'
    g+=f'<g transform="translate({c} 64)"><path d="M-8 6L-84 64L-60 66L-54 86L6 18ZM8 6L84 64L60 66L54 86L-6 18Z" fill="#C8322D" stroke="#9E2420" stroke-width="5" stroke-linejoin="round"/>{laz}<g transform="scale(-1 1)">{laz}</g><rect x="-30" y="-30" width="60" height="56" rx="16" fill="url(#{i}o)" stroke="#9E2420" stroke-width="5"/></g>'
    w=470 if not v else 400
    return g+f'<g transform="rotate(-2 {c} {H-56})"><path d="M{c-w/2} {H-56}L{c-w/2+34} {H-98}H{c+w/2}V{H-14}H{c-w/2+34}Z" fill="#FFF4E0" stroke="#9E2420" stroke-width="4"/><circle cx="{c-w/2+36}" cy="{H-56}" r="9" fill="{R}"/>'+txt(c+16,H-63,'De: los de siempre',35 if not v else 33,INK)+txt(c+16,H-27,'Para: enmarcar',35 if not v else 33,'#C8322D')+'</g>'+poner(i,'#fff',[(78,H-8,'-1.13 1.13',duende()),(W-80,H-12,1.1,caja(-28,0,74,78,'#E0403A','#FFF2C4',-2)+caja(36,0,60,58,'#2F7FC1','#FFC94A',3)+caja(4,-80,66,54,'#5B3F8C','#FF9A6E',3)+caja(0,-137,40,32,'#FFC94A','#E0403A',-6))])
def cifras(c,borde,cols):
    "El 2, el 2 y el 7 de 2027; el hueco del cero queda en (c-40,74) y lo pone cada marco."
    return ''.join(f'<text x="{c+x}" y="122" transform="rotate({g} {c+x} 80)" text-anchor="middle" style="font-family:\'Caveat Brush\',cursive;font-size:158px" fill="{p}" stroke="{borde}" stroke-width="13" stroke-linejoin="round" paint-order="stroke">{t}</text>' for t,x,g,p in (('2',-150,-8,cols[0]),('2',72,5,cols[1]),('7',166,9,cols[2])))
def uvas(i,v=False):
    W,H,a,b=medidas(v); c=W/2; B='#4B1D52'
    g=f'<defs>{brillo(i+"o","#E9B949","#FFF2C4","#A87B18")}</defs>'+fondo(v,B)+filo(v,f'url(#{i}o)',9,5)
    for k in range(12):
        l=k<6; y=Y0+46+(b-92)*(k if l else 11-k)/5; x=39 if l else W-39
        g+=f'<circle cx="{x}" cy="{y:.0f}" r="31" fill="#8CBF3F" stroke="#5E8A22" stroke-width="5"/><path d="M{x-18} {y-8:.0f}C{x-15} {y-19:.0f} {x-7} {y-23:.0f} {x+2} {y-23:.0f}" stroke="#E4F5BF" stroke-width="5" fill="none" stroke-linecap="round"/>'+txt(x,f'{y+13:.0f}',k+1,38,'#2E4A0D')
    rac=lambda x,y,e:f'<g transform="translate({x} {y}) scale({e})"><path d="M0 -40C-4 -62 10 -70 20 -74" stroke="#7A5A2C" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M4 -54C30 -84 66 -70 72 -44C46 -32 18 -34 4 -54Z" fill="#4E8A2E"/>'+''.join(f'<circle cx="{q}" cy="{w}" r="17" fill="#8CBF3F" stroke="#5E8A22" stroke-width="3.500"/>' for q,w in((-36,-26),(-12,-32),(13,-32),(37,-26),(-25,-4),(0,-8),(25,-4),(-12,18),(13,18),(0,40)))+'</g>'
    x=312 if not v else 268; g+=rac(c-x,62,.9)+rac(c+x,62,.9)
    g+=cifras(c,B,[f'url(#{i}o)']*3)
    g+=f'<g transform="translate({c-40} 74)"><circle r="70" fill="{B}"/><circle r="62" fill="url(#{i}o)"/><circle r="51" fill="#FBF6E6"/>'+''.join(f'<path d="M0 -46V{-35 if q%3==0 else -40}" stroke="{B}" stroke-width="{6 if q%3==0 else 3.5}" transform="rotate({q*30})"/>' for q in range(12))+f'<path d="M0 0V-37M0 0L0 -24" stroke="{B}" stroke-width="7" stroke-linecap="round"/><circle r="6" fill="#E0403A"/></g>'
    return g+letrero(i,v,'¡Que no te atragantes!',66 if not v else 54,'#FFE7A6')
def fuegos(i,v=False):
    W,H,a,b=medidas(v); random.seed(12); N='#13163A'
    g=f'<defs>{brillo(i+"o","#E9B949","#FFF2C4","#A87B18")}</defs>'+fondo(v,N)+''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.uniform(1.3,2.8):.1f}" fill="#fff"/>' for x,y in [(random.uniform(4,W-4),random.uniform(4,H-170)) for _ in range(170)] if not dentro(v,x,y,6))
    g+=filo(v,f'url(#{i}o)',8,4)
    def cohete(x,y,r,c,d,n=14): return f'<g transform="translate({x} {y}) rotate({random.uniform(0,25):.0f})" stroke-linecap="round">'+''.join(f'<g transform="rotate({k*360/n:.1f})"><path d="M0 {-r*.24:.0f}V{-r*(.8 if k%2 else .62):.0f}" stroke="{c if k%2 else d}" stroke-width="{max(4,r*.07):.1f}"/><circle cy="{-r*(1 if k%2 else .8):.0f}" r="{max(3.2,r*.065):.1f}" fill="{c if k%2 else d}"/></g>' for k in range(n))+'<circle r="5" fill="#fff"/></g>'
    g+=cohete(92,78,82,YEL,ORA,16)+cohete(W-96,84,90,'#F48FB1','#fff',16)+cohete(W/2,60,64,'#7FD1AE','#8FD0F2')+cohete(40,H*.42,44,'#8FD0F2','#fff',12)+cohete(W-40,H*.46,46,YEL,ORA,12)+cohete(42,H*.63,34,'#F48FB1',YEL,10)+cohete(W-42,H*.66,32,'#7FD1AE','#fff',10)
    if not v: g+=cohete(W*.3,52,46,ORA,YEL,12)+cohete(W*.7,52,48,'#8FD0F2','#fff',12)
    x=0; sk=''
    while x<W:
        w=random.randint(40,74); h=random.randint(96,122) if X0-30<x<W-X0 else random.randint(130,200); sk+=f'<rect x="{x}" y="{H-h}" width="{w}" height="{h}" fill="#2A2F66"/>'
        if random.random()<.3: sk+=f'<path d="M{x} {H-h}L{x+w/2} {H-h-22}L{x+w} {H-h}Z" fill="#2A2F66"/>'
        for q in range(x+8,x+w-9,15):
            for y in range(H-h+12,H-92,18):
                if random.random()<.6: sk+=f'<rect x="{q}" y="{y}" width="7" height="9" fill="{YEL}"/>'
        x+=w
    return g+sk+f'<rect y="{H-88}" width="{W}" height="88" fill="#2A2F66"/>'+txt(W/2,H-28,'¡Adiós, 2026! ¡Hola, 2027!',66 if not v else 54,'#fff')
def cotillon(i,v=False):
    W,H,a,b=medidas(v); random.seed(21); c=W/2; M='#B02A6B'; P=[YEL,'#fff','#8FD0F2','#7FD1AE',ORA]
    g=f'<defs>{brillo(i+"o","#E9B949","#FFF2C4","#A87B18")}<clipPath id="{i}b"><circle r="58"/></clipPath></defs>'+fondo(v,M)+filo(v,f'url(#{i}o)',9,5)
    g+=''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.uniform(3.5,6.5):.1f}" fill="{random.choice(P)}"/>' for x,y in [(random.uniform(6,W-6),random.uniform(6,H-6)) for _ in range(230)] if not dentro(v,x,y,16) and not (y>H-104 and abs(x-c)<W*.34) and not (y<118 and abs(x-c)<236))
    # serpentinas
    def serp(x,y0,y1,c1,f): n=int((y1-y0)/4); return f'<path d="M'+'L'.join(f'{x+20*math.sin(k/6+f):.1f} {y0+k*4+9*math.cos(k/6+f):.1f}' for k in range(n))+f'" fill="none" stroke="{c1}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
    g+=serp(40,-10,H*.62,YEL,0)+serp(W-40,-10,H*.62,'#8FD0F2',2)+serp(40,H*.1,H*.74,'#fff',3.2)+serp(W-40,H*.1,H*.74,ORA,5)
    ga=''.join(f'<path d="M{x-40} {10}H{x+40}" stroke="#fff" stroke-width="0"/>' for x in ())
    g+=f'<path d="M{c-40} 0V20" stroke="#FBF6E6" stroke-width="6"/><g transform="translate({c-40} 74)"><circle r="64" fill="{M}"/><g clip-path="url(#{i}b)"><rect x="-58" y="-58" width="116" height="116" fill="#8A94A6"/>'+''.join(f'<rect x="{x+1}" y="{y+1}" width="12.500" height="12.500" fill="{random.choice(["#E9EEF5","#C4CCDA","#A7B1C4","#fff","#F4B6D3","#BFE6F5"])}"/>' for x in range(-60,60,15) for y in range(-60,60,15))+'<path d="M-58 0A58 58 0 0 0 58 0A58 40 0 0 1 -58 0Z" fill="#3A3F55" opacity=".35"/></g></g>'
    br=lambda x,y,r:f'<path d="M{x} {y-r}L{x+r*.2:.0f} {y-r*.2:.0f}L{x+r} {y}L{x+r*.2:.0f} {y+r*.2:.0f}L{x} {y+r}L{x-r*.2:.0f} {y+r*.2:.0f}L{x-r} {y}L{x-r*.2:.0f} {y-r*.2:.0f}Z" fill="#fff"/>'
    g+=br(c-92,36,24)+br(c+10,108,18)+br(c-250,44,20)+br(c+256,58,22)
    g+=cifras(c,M,[YEL,'#7FD1AE',ORA])
    gorro=lambda x,y,r,p,q:f'<g transform="translate({x} {y}) rotate({r})"><path d="M-54 0L0 -138L54 0C30 14 -30 14 -54 0Z" fill="{p}" stroke="{M}" stroke-width="5" paint-order="stroke"/><path d="M-42 -30C-16 -18 18 -18 43 -30L31 -60C12 -51 -12 -51 -31 -60ZM-20 -88C-8 -83 8 -83 20 -88L10 -114H-10Z" fill="{q}"/><circle cy="-140" r="17" fill="#fff"/></g>'
    g+=gorro(66,H-18,-10,YEL,'#5B3F8C')+gorro(W-66,H-18,10,'#7FD1AE','#E0403A')
    return g+txt(c,H-30,'¡Hasta las tantas!',70 if not v else 56,'#fff')
def brindis(i,v=False):
    W,H,a,b=medidas(v); c=W/2; random.seed(5); T='#0F4044'
    g=f'<defs>{brillo(i+"o","#E9B949","#FFF2C4","#A87B18")}</defs>'+fondo(v,T)
    def ab(x,y,r):
        p=lambda q,t:f'{q*math.cos(math.radians(t)):.1f} {q*math.sin(math.radians(t)):.1f}'
        return f'<g transform="translate({x} {y}) rotate({r})">'+''.join(f'<path d="M{p(26,t)}L{p(104,t)}A104 104 0 0 1 {p(104,t+10)}L{p(26,t+10)}Z" fill="url(#{i}o)"/>' for t in range(0,90,20))+f'<path d="M0 0H26A26 26 0 0 1 0 26Z" fill="url(#{i}o)"/><path d="M114 0A114 114 0 0 1 0 114" fill="none" stroke="url(#{i}o)" stroke-width="5"/></g>'
    g+=f'<g>{ab(0,0,0)}{ab(W,0,90)}{ab(W,H,180)}{ab(0,H,270)}</g>'+filo(v,T,26,10)+filo(v,f'url(#{i}o)',8,4)+filo(v,f'url(#{i}o)',4,17)
    g+=''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="none" stroke="#F7DC8C" stroke-width="3"/>' for x,y,r in [(random.choice((1,0))*(W-62)+random.uniform(12,50),random.uniform(130,H-140),random.uniform(4,12)) for _ in range(46 if not v else 60)])
    cp=lambda s:f'<g transform="scale({s} 1) translate(-52 8) rotate(18)"><path d="M-25 -64H25C28 -16 18 12 0 16C-18 12 -28 -16 -25 -64Z" fill="#E6F4F1" stroke="#FBF6E6" stroke-width="5"/><path d="M-25 -38H25C25 -10 16 8 0 11C-16 8 -25 -10 -25 -38Z" fill="#F2C14E"/><path d="M0 16V58M-22 60H22" stroke="#FBF6E6" stroke-width="7" stroke-linecap="round"/><circle cx="-7" cy="-20" r="3.500" fill="#fff"/><circle cx="8" cy="-28" r="3" fill="#fff"/><circle cx="3" cy="-8" r="3" fill="#fff"/></g>'
    g+=cifras(c,T,[f'url(#{i}o)']*3)+f'<g transform="translate({c-40} 80)"><circle cy="-6" r="70" fill="{T}"/><circle cy="-6" r="61" fill="#1C5F62" stroke="url(#{i}o)" stroke-width="8"/><g transform="translate(0 2) scale(.5)">{cp(1)}{cp(-1)}<path d="M0 -62V-82M-18 -58L-28 -76M18 -58L28 -76" stroke="#F7DC8C" stroke-width="8" stroke-linecap="round"/></g></g>'
    return g+letrero(i,v,'¡Chin, chin!',62 if not v else 56,f'url(#{i}o)')
def muerdago(i,v=False):
    W,H,a,b=medidas(v); c=W/2; P='#FADFD8'; R='#C8322D'; random.seed(4)
    cor=lambda x,y,r,g,q:f'<path transform="translate({x:.0f} {y:.0f}) rotate({g:.0f}) scale({r/20:.2f})" d="M0 18C-30 -2 -20 -22 -8 -20C-3 -19 0 -15 0 -11C0 -15 3 -19 8 -20C20 -22 30 -2 0 18Z" fill="{q}"/>'
    def hoja(g,l,q,n): # hoja con pinchos, de la base a la punta
        L=[(.05,.14,.25,.20),(.15,.36,.31,.50),(.13,.62,.21,.79),(.07,.86,0,1.05)] # control y pincho de cada tramo
        p='M0 0'+''.join(f'Q{a*l:.1f} {-b*l:.1f} {x*l:.1f} {-y*l:.1f}' for a,b,x,y in L); ant=[(0,0)]+[(x,y) for _,_,x,y in L]
        p+=''.join(f'Q{-L[j][0]*l:.1f} {-L[j][1]*l:.1f} {-ant[j][0]*l:.1f} {-ant[j][1]*l:.1f}' for j in (3,2,1,0))
        return f'<g transform="rotate({g})"><path d="{p}Z" fill="{q}" stroke="{q}" stroke-width="4" stroke-linejoin="round"/><path d="M0 -8V{-l*.84:.0f}" stroke="{n}" stroke-width="5" stroke-linecap="round" fill="none"/></g>'
    V,V2,N='#8CC63F','#6DAF35','#5A9630'
    baya=lambda x,y,r=23:f'<circle cx="{x}" cy="{y}" r="{r}" fill="#D62F36"/><path d="M{x-r} {y}A{r} {r} 0 1 1 {x+r*.62:.1f} {y+r*.78:.1f}C{x+r*.1:.1f} {y+r*.95:.1f} {x-r*.7:.1f} {y+r*.8:.1f} {x-r} {y}Z" fill="#F2545B"/><path d="M{x-r*.62:.1f} {y-r*.3:.1f}C{x-r*.5:.1f} {y-r*.6:.1f} {x-r*.25:.1f} {y-r*.72:.1f} {x} {y-r*.7:.1f}" stroke="#FFC2C0" stroke-width="{r*.2:.1f}" fill="none" stroke-linecap="round"/><circle cx="{x+r*.3:.1f}" cy="{y+r*.2:.1f}" r="{r*.15:.1f}" fill="#7A1F22"/>'
    bayas=baya(-20,-6)+baya(21,-8)+baya(1,24)
    ramo=''.join(hoja(t,l,q,N) for t,l,q in((-58,92,V2),(58,92,V2),(-146,98,V2),(146,98,V2),(-102,104,V),(102,104,V),(180,98,V)))+bayas
    rama=lambda x,y,g,e:f'<g transform="translate({x:.0f} {y:.0f}) rotate({g}) scale({e})">'+hoja(-58,96,V2,N)+hoja(58,96,V2,N)+hoja(0,104,V,N)+baya(-19,-4,19)+baya(19,-4,19)+baya(0,-26,19)+'</g>'
    g=fondo(v,P)+filo(v,R,8,5)
    g+=''.join(cor(x,y,r*.8,t,['#E0403A','#F08C92'][(k//2+k)%2]) for k,(x,y,r,t) in enumerate(borde(v,8,[(0,H-240,W,H),(0,0,W,170)],88)))
    g+=rama(26,24,135,.9)+rama(W-26,24,-135,.9)+''.join(cor(x,y,q,t,k) for x,y,q,t,k in((c-196,48,17,-14,'#E0403A'),(c+196,48,17,14,'#E0403A'),(c-142,72,11,10,'#F08C92'),(c+142,72,11,-10,'#F08C92')))
    g+=f'<path d="M{c-14} 0L{c} 60L{c+14} 0" stroke="{R}" stroke-width="8" fill="none"/>'+poner(i,P,[(c,74,1.04,ramo)])
    paj=lambda q:f'<path d="M-64 -34L-104 -60L-96 -24Z" fill="#6E4A32"/><path d="M-18 -12L-22 4M10 -12L10 4" stroke="#E39A3A" stroke-width="7" stroke-linecap="round"/><path d="M-76 -40C-70 -8 -30 0 0 -6C42 -12 62 -50 52 -92C44 -130 -10 -136 -28 -104C-38 -84 -50 -66 -76 -40Z" fill="#8A6143"/><path d="M6 -6C44 -14 60 -50 52 -90C40 -98 22 -92 14 -76C2 -52 -8 -26 6 -6Z" fill="{q}"/><path d="M-56 -46C-40 -76 -14 -78 -4 -66C-8 -38 -30 -24 -56 -46Z" fill="#6E4A32"/><path d="M51 -98L76 -88L51 -80Z" fill="#E9A83A"/><circle cx="32" cy="-101" r="6.500" fill="{INK}"/><circle cx="34" cy="-103" r="2" fill="#fff"/><circle cx="26" cy="-84" r="7" fill="#F7A79B"/>'
    gor='<path d="M-24 -116C-24 -156 4 -172 -34 -182C6 -192 40 -164 42 -122Z" fill="#E0403A"/><circle cx="-36" cy="-180" r="10" fill="#fff"/><path d="M-27 -113L45 -119" stroke="#fff" stroke-width="15" stroke-linecap="round"/>'
    bu='<path d="M-40 -78C-10 -64 30 -58 56 -66L52 -50C24 -42 -14 -50 -44 -64Z" fill="#2F9E44"/><path d="M8 -56L0 -20L20 -18L24 -54Z" fill="#278C59"/>'
    g+=poner(i,'#fff',[(84,H-12,1.02,paj('#E8632F')+gor),(W-84,H-12,'-1.02 1.02',paj('#E8632F')+bu)])+cor(158,H-176,15,10,'#E0403A')+cor(W-158,H-176,15,-10,'#E0403A')
    return g+letrero(i,v,'¡Aquí toca beso!',70 if not v else 54,R)
MARCOS={'navidad':navi,'muerdago':muerdago,'jersey':jersey,'nieve':nieve,'regalo':regalo,'reyes':reyes,'ano':ano,'uvas':uvas,'fuegos':fuegos,'cotillon':cotillon,'brindis':brindis,'fiesta':fiesta,'monstruos':monstruos,'periodico':periodico,'busca':busca,'museo':museo,'cine':cine}
if __name__=='__main__':
    import sys; sys.path.insert(0,'herramientas')
    from playwright.sync_api import sync_playwright
    F=base64.b64encode(open('app/assets/caveat-brush.woff2','rb').read()).decode(); E=2.5
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for n,f in MARCOS.items():
            for v in (0,1):
                W,H=medidas(v)[:2]; g=b.new_page(viewport={'width':W,'height':H},device_scale_factor=E)
                g.set_content(f'<style>@font-face{{font-family:"Caveat Brush";src:url(data:font/woff2;base64,{F})}}body{{margin:0}}svg{{display:block}}</style><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{f("m",v)}</svg>'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300)
                g.screenshot(path=f'fotomaton/assets/marco-{n}-{"v" if v else "h"}.png',omit_background=True); g.close()
        from PIL import Image
        for n in MARCOS: # miniaturas para elegir
            m=Image.open(f'fotomaton/assets/marco-{n}-h.png').convert('RGBA'); z=Image.new('RGBA',m.size,'#C9DDE8'); z.alpha_composite(m); z.convert('RGB').resize((330,281),Image.LANCZOS).quantize(128).save(f'fotomaton/assets/mini-{n}.png',optimize=True)
