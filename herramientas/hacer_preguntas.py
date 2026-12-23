"""Junta herramientas/preguntas/*.txt en trivial/assets/preguntas.json y revisa que estén bien escritas.
Formato de cada línea:  pregunta | buena | mala | mala | mala | curiosidad (opcional)"""
import json,glob,os,hashlib,sys
CATS=[('geografia','Geografía','🌍','#3D8BD9'),('historia','Historia','🏛️','#B5651D'),('ciencia','Ciencia y naturaleza','🔬','#3FA35C'),('deportes','Deportes','⚽','#E8623A'),
      ('arte','Arte y literatura','📚','#8E5BC2'),('ocio','Cine, música y tele','🎬','#D94F8C'),('navidad','Navidad','🎄','#C0392B'),('repaso','Repaso del 2026','📅','#5B3F8C'),('familia','De la familia','🏠','#C98A12')]
fuera=[]; mal=0
for c,*_ in CATS:
    f=f'herramientas/preguntas/{c}.txt'
    if not os.path.exists(f): continue
    vistas=set()
    for n,l in enumerate(open(f,encoding='utf-8'),1):
        l=l.strip()
        if not l or l.startswith('#'): continue
        p=[x.strip() for x in l.split('|')]
        if len(p)<5 or not all(p[:5]): print(f'{f}:{n} faltan partes'); mal+=1; continue
        ops=[x.lower() for x in p[1:5]]
        if len(set(ops))<4: print(f'{f}:{n} respuestas repetidas'); mal+=1; continue
        if p[0] in vistas: print(f'{f}:{n} pregunta repetida'); mal+=1; continue
        if max(len(x) for x in p[1:5])>40: print(f'{f}:{n} respuesta larga: {max(p[1:5],key=len)}')
        vistas.add(p[0])
        fuera.append({'id':c[:3]+'-'+hashlib.md5(p[0].encode()).hexdigest()[:8],'cat':c,'p':p[0],'ok':p[1],'mal':p[2:5],'dato':p[5] if len(p)>5 else ''})
json.dump({'categorias':[{'id':a,'nombre':b,'emoji':e,'color':k} for a,b,e,k in CATS],'preguntas':fuera},open('trivial/assets/preguntas.json','w'),ensure_ascii=False,separators=(',',':'))
from collections import Counter
print(len(fuera),'preguntas',dict(Counter(x['cat'] for x in fuera)),'errores',mal); sys.exit(1 if mal else 0)
