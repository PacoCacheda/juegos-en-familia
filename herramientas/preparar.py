"""Prepara las imágenes de Borrones.  Uso: python3 preparar.py <carpeta> <salida>
<carpeta>/<Familia>/<Nombre del personaje>.jpg  ->  <salida>/<id>.jpg e <salida>/indice.json"""
import hashlib,json,os,sys,unicodedata
from PIL import Image,ImageFilter,ImageOps
def lados(m):
    """Si los bordes que dan al hueco son de un color liso, devuelve ese color para seguir el fondo. Si no, None."""
    w,h=m.size; b=[m.crop((0,0,3,h)),m.crop((w-3,0,w,h))] if w/h<4/3 else [m.crop((0,0,w,3)),m.crop((0,h-3,w,h))]
    p=sorted((q for x in b for q in x.getdata()),key=sum); c=p[len(p)//2]
    return c if sum(max(abs(i-j) for i,j in zip(q,c))<=22 for q in p)>=.93*len(p) else None
def prepara(origen,salida):
    os.makedirs(salida,exist_ok=True); l=[]; mal=[]
    for d,_,fs in sorted(os.walk(origen)):
        fam=os.path.relpath(d,origen)
        if fam=='.' or os.sep in fam or fam[0] in '._': continue
        for f in sorted(fs):
            nom,ext=os.path.splitext(f)
            if f[0]=='.' or ext.lower()=='.txt': continue
            try: im=ImageOps.exif_transpose(Image.open(os.path.join(d,f))).convert('RGBA')
            except Exception as e: mal.append(f'{fam}/{f}'); continue
            b=Image.new('RGBA',im.size,'white'); b.alpha_composite(im); im=b.convert('RGB')
            fondo=ImageOps.fit(im,(300,225)).filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*.6)).resize((1200,900)) # el hueco se rellena con la propia imagen
            m=ImageOps.contain(im,(1200,900)); liso=lados(m)
            if liso: fondo=Image.new('RGB',(1200,900),liso)
            fondo.paste(m,((1200-m.width)//2,(900-m.height)//2))
            n=unicodedata.normalize('NFC',nom).strip(); g=unicodedata.normalize('NFC',fam).strip(); i=hashlib.sha1(f'{g}/{n}'.encode()).hexdigest()[:12]
            if any(x['id']==i for x in l): continue
            fondo.save(f'{salida}/{i}.jpg',quality=84); l.append({'id':i,'nombre':n,'familia':g})
    json.dump(l,open(f'{salida}/indice.json','w'),ensure_ascii=False); return l,mal
if __name__=='__main__':
    l,mal=prepara(*sys.argv[1:3]); c={}
    for x in l: c[x['familia']]=c.get(x['familia'],0)+1
    print(len(l),'imágenes:',c); mal and print('No se pueden leer (usa JPG o PNG):',*mal,sep='\n  ')
