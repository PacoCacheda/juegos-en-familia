"""Tiempos de la ruleta en la tele: giro, resultado, reto y cuenta atrás."""
import subprocess,time,shutil
from playwright.sync_api import sync_playwright
D='out/fotosr'; shutil.rmtree(D,ignore_errors=True); S=subprocess.Popen(['java','-cp','out/pcf','LocalFotos',D],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.3)
try:
  with sync_playwright() as p:
    t=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']).new_page(viewport={'width':1280,'height':720}); t.goto('http://localhost:8081/tele'); t.wait_for_timeout(900)
    t.evaluate("""()=>{window.h=[];let a='',z=performance.now();setInterval(()=>{let n=document.getElementById('num'),q=document.getElementById('que'),s=n?(n.style.visibility?'reto':'cuenta '+n.textContent):q?(q.textContent=='¿Qué os toca?'?'gira':'sale '+q.textContent):'espera';if(s!=a){a=s;h.push([Math.round((performance.now()-z)/100)/10,s])}},50)}""")
    t.request.post('http://localhost:8081/ruleta?de=a',data='')
    for k,w in enumerate((3000,3700,3000,4500)): t.wait_for_timeout(w); t.screenshot(path=f'out/f/r{k}.png')
    t.wait_for_timeout(9500); print(*t.evaluate('h'),sep='\n')
finally: S.kill()
