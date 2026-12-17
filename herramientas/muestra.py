"""Tres familias de muestra con las ilustraciones libres de Noto Emoji (Google, licencia Apache 2.0).  Uso: python3 muestra.py <icons.json> <carpeta>"""
import json,os,sys
from playwright.sync_api import sync_playwright
I=json.load(open(sys.argv[1]))['icons']
F={'Animales':dict(León='lion',Tigre='tiger-face',Elefante='elephant',Jirafa='giraffe',Cebra='zebra',Panda='panda',Koala='koala',Pingüino='penguin',Búho='owl',Loro='parrot',Pulpo='octopus',Tiburón='shark',Delfín='dolphin',Tortuga='turtle',Cocodrilo='crocodile',Rana='frog',Zorro='fox',Erizo='hedgehog',Canguro='kangaroo',Mariposa='butterfly'),
'Comida':dict(Pizza='pizza',Hamburguesa='hamburger',Sandía='watermelon',Fresa='strawberry',Plátano='banana',Piña='pineapple',Uvas='grapes',Helado='soft-ice-cream',Dónut='doughnut',Galleta='cookie',Palomitas='popcorn',Queso='cheese-wedge',Zanahoria='carrot',Brócoli='broccoli',Aguacate='avocado',Cruasán='croissant',Paella='shallow-pan-of-food',Espaguetis='spaghetti',Limón='lemon',Cerezas='cherries'),
'Fantásticos':{'Sirena':'mermaid','Vampiro':'vampire','Zombi':'zombie','Genio':'genie','Hada':'fairy','Elfo':'elf','Mago':'mage','Superhéroe':'superhero','Fantasma':'ghost','Robot':'robot','Extraterrestre':'alien','Payaso':'clown-face','Dragón':'dragon','Unicornio':'unicorn','Ogro':'ogre','Muñeco de nieve':'snowman','Ninja':'ninja','Astronauta':'astronaut','Princesa':'princess','Dinosaurio':'t-rex','Detective':'detective','Calabaza de Halloween':'jack-o-lantern'}}
C=['#F2C94C','#8FD3C1','#F4A27A','#A9C7F0','#F3B6C8','#CDE38A']
with sync_playwright() as p:
    g=p.chromium.launch(executable_path='/usr/bin/google-chrome').new_page(viewport={'width':1200,'height':900})
    for f,d in F.items():
        os.makedirs(f'{sys.argv[2]}/{f}',exist_ok=True)
        for k,(n,i) in enumerate(d.items()):
            if i not in I: print('falta',n,i,[x for x in I if i.split('-')[0] in x][:6]); continue
            g.set_content(f'<body style="margin:0;background:{C[k*5%6]};display:grid;place-items:center;height:100vh"><svg width=800 height=800 viewBox="0 0 128 128">{I[i]["body"]}</svg>'); g.screenshot(path=f'{sys.argv[2]}/{f}/{n}.png')
