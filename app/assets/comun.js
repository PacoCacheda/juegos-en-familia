// Lo que comparten la tele y el iPad: crear elementos, pintar trazos y mantener la conexión.
function $(i) { return document.getElementById(i); }
function el(tag, props) {
  var e = document.createElement(tag); props = props || {};
  Object.keys(props).forEach(function (k) {
    var v = props[k]; if (v === undefined || v === null || v === false) return;
    if (k === 'class') e.className = v; else if (k === 'style') e.style.cssText = v;
    else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), v); else if (k === 'value') e.value = v;
    else if (k === 'disabled') e.disabled = true; else e.setAttribute(k, v === true ? '' : v);
  });
  for (var i = 2; i < arguments.length; i++) [].concat(arguments[i]).forEach(function (h) { if (h !== null && h !== undefined && h !== false) e.appendChild(typeof h === 'object' ? h : document.createTextNode(h)); });
  return e;
}
function svg(v, w, h, color, dib) { var s = document.createElement('span'); s.className = 'svg'; s.innerHTML = '<svg aria-hidden="true" viewBox="' + v + '" width="' + w + '" height="' + h + '" fill="none" stroke="' + color + '" stroke-linecap="round" stroke-linejoin="round">' + dib + '</svg>'; return s; }
function encaja(e, ancho) { var f = parseFloat(getComputedStyle(e).fontSize), w = e.scrollWidth; if (w > ancho) e.style.fontSize = Math.floor(f * ancho / w) + 'px'; }

// Lienzo con coordenadas de 0 a 1. Une los puntos medios para que el trazo salga suave.
function Lienzo(c) {
  var x = c.getContext('2d'), vivos = {};
  function estilo(m) { x.strokeStyle = x.fillStyle = m.c; x.lineWidth = m.w * c.width; x.lineCap = x.lineJoin = 'round'; }
  this.limpiar = function () { x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); vivos = {}; };
  this.trazo = function (m) {
    var u = vivos[m.s], p = m.p, i = 0, X, Y, a, b; estilo(m);
    if (!u && p.length) { X = p[0] * c.width; Y = p[1] * c.height; x.beginPath(); x.arc(X, Y, x.lineWidth / 2, 0, 7); x.fill(); u = { x: X, y: Y, a: X, b: Y }; i = 2; }
    if (!u) return;
    x.beginPath(); x.moveTo(u.a, u.b); // un solo trazado por tanda: en el Mi Box es mucho más rápido
    for (; i < p.length; i += 2) {
      X = p[i] * c.width; Y = p[i + 1] * c.height; a = (u.x + X) / 2; b = (u.y + Y) / 2;
      x.quadraticCurveTo(u.x, u.y, a, b); u = { x: X, y: Y, a: a, b: b };
    }
    if (m.f) x.lineTo(u.x, u.y);
    x.stroke();
    if (m.f) { delete vivos[m.s]; return; }
    vivos[m.s] = u;
  };
  this.limpiar();
}

// Conexión que se recupera sola si la wifi falla o el iPad se duerme.
function Enlace(ruta, recibe, cambia) {
  var ws, visto, parado = false, yo = this;
  function conectar() {
    if (parado) return; var w = ws = new WebSocket('ws://' + location.host + ruta); visto = Date.now();
    w.onmessage = function (e) { if (w !== ws) return; visto = Date.now(); var m = JSON.parse(e.data); if (m.t === 'v') return; if (m.t === 'x') { parado = true; w.close(); } recibe(m); };
    w.onclose = function () { if (w !== ws) return; cambia(false); if (!parado) setTimeout(function () { if (w === ws) conectar(); }, 700); };
    w.onopen = function () { if (w === ws) cambia(true); };
  }
  function vigila() { if (parado) return; if (Date.now() - visto > 8000) { var v = ws; conectar(); cambia(false); try { v.close(); } catch (_) {} } else yo.enviar({ t: 'v' }); }
  setInterval(vigila, 2500);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) vigila(); });
  this.enviar = function (o) { if (ws && ws.readyState === 1) { ws.send(typeof o === 'string' ? o : JSON.stringify(o)); return true; } return false; };
  this.reanudar = function () { parado = false; conectar(); };
  conectar();
}
