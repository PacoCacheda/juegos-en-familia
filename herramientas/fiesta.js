/* Celebración final común a los juegos: confeti y sonido (petardo, fanfarria y aplausos), todo hecho en el navegador,
   sin archivos de sonido. Se copia igual en app/, musica/ y trivial/ (herramientas/fiesta.js es el original). */
(function () {
  'use strict';
  var ctx = null, css = false;
  function audio() { try { ctx = ctx || new (window.AudioContext || window.webkitAudioContext)(); if (ctx.state === 'suspended') ctx.resume(); return ctx; } catch (_) { return null; } }
  function ruido(a, seg) { var n = Math.floor(a.sampleRate * seg), b = a.createBuffer(1, n, a.sampleRate), d = b.getChannelData(0); for (var i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; return b; }

  // Petardo de confeti: un golpe de ruido corto y brillante
  function petardo(a, t, sal) {
    var s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain(); s.buffer = ruido(a, .25);
    f.type = 'bandpass'; f.frequency.value = 1800; f.Q.value = .8;
    g.gain.setValueAtTime(.9, t); g.gain.exponentialRampToValueAtTime(.001, t + .18);
    s.connect(f); f.connect(g); g.connect(sal); s.start(t); s.stop(t + .25);
  }
  // Una nota de «trompeta»: diente de sierra suave, con un pelín de vibrato
  function nota(a, t, hz, dura, vol, sal) {
    var o = a.createOscillator(), o2 = a.createOscillator(), f = a.createBiquadFilter(), g = a.createGain(), lfo = a.createOscillator(), lg = a.createGain();
    o.type = 'sawtooth'; o2.type = 'square'; o.frequency.value = hz; o2.frequency.value = hz * 1.003;
    lfo.frequency.value = 5.5; lg.gain.value = hz * .006; lfo.connect(lg); lg.connect(o.frequency); lg.connect(o2.frequency);
    f.type = 'lowpass'; f.frequency.setValueAtTime(900, t); f.frequency.linearRampToValueAtTime(2600, t + .06); f.Q.value = 1.2;
    g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(vol, t + .03); g.gain.setValueAtTime(vol * .8, t + Math.max(.05, dura - .08)); g.gain.exponentialRampToValueAtTime(.0001, t + dura + .25);
    o.connect(f); o2.connect(f); f.connect(g); g.connect(sal);
    [o, o2, lfo].forEach(function (x) { x.start(t); x.stop(t + dura + .3); });
  }
  // Aplausos: muchas palmadas sueltas de ruido filtrado, que suben y se apagan
  function aplausos(a, t, seg, sal) {
    var palma = ruido(a, .05), n = Math.floor(seg * 55);
    for (var i = 0; i < n; i++) {
      var x = Math.random(), cuando = t + x * seg, fuerza = Math.sin(Math.PI * Math.min(1, x * 1.6)) * (1 - x * .55);
      var s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain(); s.buffer = palma; s.playbackRate.value = .8 + Math.random() * .5;
      f.type = 'bandpass'; f.frequency.value = 900 + Math.random() * 1800; f.Q.value = 1.4;
      g.gain.setValueAtTime(.0001, cuando); g.gain.linearRampToValueAtTime(.35 * fuerza * (.5 + Math.random() * .5), cuando + .002); g.gain.exponentialRampToValueAtTime(.0001, cuando + .045);
      s.connect(f); f.connect(g); g.connect(sal); s.start(cuando); s.stop(cuando + .06);
    }
  }
  function sonar(otro) {
    var a = otro || audio(); if (!a) return; var t = a.currentTime + .05, sal = a.createGain(); sal.gain.value = .55; sal.connect(a.destination);
    petardo(a, t, sal); petardo(a, t + .12, sal);
    // fanfarria: sol-do-mi-sol … do (acorde final)
    var G4 = 392, C5 = 523.25, E5 = 659.25, G5 = 784, C6 = 1046.5;
    [[G4, 0, .14], [C5, .16, .14], [E5, .32, .14], [G5, .48, .3], [E5, .82, .14], [G5, 1.0, .9]].forEach(function (k) { nota(a, t + .25 + k[1], k[0], k[2], .16, sal); });
    [C5, E5, C6].forEach(function (hz) { nota(a, t + 1.25, hz, .9, .09, sal); });
    aplausos(a, t + .9, 3.6, sal);
  }
  function confeti() {
    if (!css) { css = true; var s = document.createElement('style'); s.textContent = '@keyframes fiestaCae{to{transform:translate(var(--x),820px) rotate(var(--g))}}'; document.head.appendChild(s); }
    var c = document.createElement('div'), col = ['#FFC94A', '#FF7A45', '#6BC670', '#5BB8F0', '#C58BF2', '#ffffff'];
    c.setAttribute('aria-hidden', 'true'); c.style.cssText = 'position:absolute;inset:0;overflow:hidden;pointer-events:none;z-index:5';
    for (var i = 0; i < 110; i++) { var w = 10 + Math.random() * 12, e = document.createElement('i');
      e.style.cssText = 'position:absolute;top:-40px;left:' + (Math.random() * 100) + '%;width:' + w + 'px;height:' + (w * .45) + 'px;background:' + col[i % col.length] + ';border-radius:2px;animation:fiestaCae ' + (3 + Math.random() * 3.5) + 's linear ' + (Math.random() * 2.5) + 's infinite;--g:' + (Math.random() * 720 - 360) + 'deg;--x:' + (Math.random() * 160 - 80) + 'px';
      c.appendChild(e); }
    return c;
  }
  // Podio común: 2º · 1º · 3º. lista = [{ nombre, puntos }] ya ordenada de más a menos. Los empatados comparten puesto.
  // o: { escala (1 = alto completo), color (fondo de los cajones), oro, tinta }
  function podio(lista, o) {
    o = o || {}; var k = o.escala || 1, d = document.createElement('div'), orden = [1, 0, 2], alto = [290, 200, 150], ancho = [250, 210, 210];
    d.style.cssText = 'display:flex;align-items:flex-end;justify-content:center;gap:' + Math.round(22 * k) + 'px';
    orden.forEach(function (i) {
      var j = lista[i], c = document.createElement('div'); c.style.cssText = 'text-align:center;width:' + Math.round(ancho[i] * k) + 'px';
      if (j) {
        var puesto = 1 + lista.filter(function (x) { return x.puntos > j.puntos; }).length, oro = puesto === 1;
        c.innerHTML = '<p style="font-size:' + Math.round((oro ? 42 : 32) * k) + 'px;line-height:1.1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"></p>' +
          '<p style="font-size:' + Math.round(26 * k) + 'px;color:#FFC94A">' + j.puntos + (j.puntos === 1 ? ' punto' : ' puntos') + '</p>' +
          '<div style="margin-top:' + Math.round(10 * k) + 'px;height:' + Math.round(alto[i] * k) + 'px;border-radius:' + Math.round(18 * k) + 'px ' + Math.round(18 * k) + 'px 0 0;display:grid;place-items:center;font:400 ' + Math.round(90 * k) + 'px Titulo,cursive;background:' + (oro ? (o.oro || '#E8B020') : (o.color || '#17503F')) + ';color:' + (oro ? (o.tinta || '#10302A') : '#fff') + '">' + puesto + '</div>';
        c.firstChild.textContent = j.nombre;
      }
      d.appendChild(c);
    });
    return d;
  }
  window.Fiesta = { sonar: sonar, confeti: confeti, podio: podio };
})();
