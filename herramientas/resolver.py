"""Busca cada canción de canciones/*.txt en el catálogo público de Apple (sin cuenta) y guarda su número.
Uso: python3 herramientas/resolver.py  →  musica/assets/canciones.json  (y avisa de las dudosas)"""
import json,os,re,sys,time,unicodedata,urllib.parse,urllib.request
NOMBRES={'navidad':'Navidad','ochenta':'Años 80','noventa':'Años 90 y 2000','espanol':'En español','ahora':'Ñ: lo de ahora','kpop':'K-pop','salsa':'Salsa','merengue':'Merengue','orquestas':'Orquestas y Venezuela','baladas':'Boleros y baladas','italianas':'Italianas','francesas':'Francesas','peques':'Disney y peques'}
ORDEN=list(NOMBRES)
MALAS=re.compile(r'karaoke|instrumental|tribute|in the style|made famous|cover|live|en directo|en vivo|remix|mix\b|version\)|versi[oó]n|acoustic|ac[uú]stic|lullaby|nana|piano|orchestra|sped up|slowed|8-bit|medley|reprise|demo|sinf[oó]nic|rmx|extended|hippy|broadcast|spanglish',re.I)
def n(s): s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if unicodedata.category(c)!='Mn'); s=re.sub(r'\(.*?\)|\[.*?\]',' ',s); s=re.sub(r' - .*','',s); return ' '.join(re.sub(r'[^a-z0-9ñ]+',' ',s).split())
def busca(term,pais='es'):
    u='https://itunes.apple.com/search?'+urllib.parse.urlencode({'term':term,'media':'music','entity':'song','country':pais,'limit':40})
    for k in range(4):
        try: return json.load(urllib.request.urlopen(u,timeout=20))['results']
        except Exception as e: time.sleep(5+k*10)
    return []
def mejor(t,a,res):
    nt,na=n(t),n(a); r=[]
    for x in res:
        if not x.get('previewUrl'): continue
        tn,an=n(x['trackName']),n(x['artistName']); p=0
        p+= 10 if tn==nt else 6 if (nt in tn or tn in nt) else 0
        p+= 6 if (na in an or an in na) else 2 if set(na.split())&set(an.split()) else 0
        p-= 8 if MALAS.search(x['trackName']+' '+x.get('collectionName','')) else 0
        r.append((p,x.get('releaseDate','9'),x))
    r.sort(key=lambda z:(-z[0],z[1])); return r[0] if r else None
fuera=[]; dudas=[]
# Lo ya resuelto en la pasada anterior se reutiliza (Apple corta si se le pregunta mucho seguido)
try: ANTES={(c['titulo'],c['artista']):c for c in json.load(open('musica/assets/canciones.json'))['canciones']}
except Exception: ANTES={}
for fam in ORDEN:
    f=f'herramientas/canciones/{fam}.txt'
    if not os.path.exists(f): continue
    for l in open(f,encoding='utf-8'):
        l=l.strip()
        if not l or l.startswith('#'): continue
        p=[x.strip() for x in l.split('|')]; t,a=p[0],p[1]; alias=[x.strip() for x in p[2].split(';')] if len(p)>2 and p[2] else []
        fijo=next((x[3:] for x in p[2:] if x.startswith('id:')),None); alias=[x for x in alias if not x.startswith('id:')]
        if len(p)>3 and not p[3].startswith('id:') or (len(p)>2 and p[2].startswith('id:')): alias=[]
        v=ANTES.get((t,a))
        if v and (not fijo or str(v['id'])==fijo): v=dict(v); v['alias']=alias; v['familia']=fam; fuera.append(v); continue
        if fijo:
            for k in range(4):
                try: r=json.load(urllib.request.urlopen('https://itunes.apple.com/lookup?id='+fijo+'&country=es',timeout=20))['results']; break
                except Exception: r=[]; time.sleep(5+k*10)
            if r and r[0].get('previewUrl'): fuera.append({'id':r[0]['trackId'],'familia':fam,'titulo':t,'artista':a,'alias':alias,'apple':[r[0]['trackName'],r[0]['artistName']]}); continue
            dudas.append(f'ID SIN AUDIO  {fam}: {t}'); continue
        m=mejor(t,a,busca(t+' '+a))
        if not m: dudas.append(f'NO ENCONTRADA  {fam}: {t} — {a}'); continue
        pt,_,x=m
        if pt<14: dudas.append(f'DUDOSA ({pt})  {fam}: {t} — {a}  →  {x["trackName"]} — {x["artistName"]} [{x.get("collectionName","")}]')
        fuera.append({'id':x['trackId'],'familia':fam,'titulo':t,'artista':a,'alias':alias,'apple':[x['trackName'],x['artistName']]})
        time.sleep(1.5)
os.makedirs('musica/assets',exist_ok=True)
json.dump({'familias':[{'id':k,'nombre':NOMBRES[k]} for k in ORDEN if any(c['familia']==k for c in fuera)],'canciones':fuera},open('musica/assets/canciones.json','w'),ensure_ascii=False,indent=0)
print(len(fuera),'canciones'); print('\n'.join(dudas))
