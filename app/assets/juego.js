// Reglas de Garabatos, sin pantalla: cada acción recibe una partida y devuelve la siguiente.
(function (raiz) {
  // Tipos de jugador: mayor; peque (la palabra lleva imagen y tiene más tiempo); artista (pinta libre, sin puntos, y entre todos le ponen título).
  var PUNTOS = { peque: 1, facil: 1, media: 2, dificil: 3 };
  var NIVEL = { peque: 'fácil', facil: 'fácil', media: 'media', dificil: 'difícil' };
  var MIN = 2, MAX = 10, EXTRA_PEQUE = 30, TIEMPO_ARTISTA = 30;
  function copia(o) { return JSON.parse(JSON.stringify(o)); }
  function nueva() { return { juego: 'garabatos', fase: 'inicio', id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), rev: 0, jugadores: [], tipos: [], puntos: [], turno: 0, rondas: 3, tiempo: 60, listas: ['todo'], nivel: null, palabra: null, quedan: 0, ultimo: null, previo: null }; }
  function dibujante(S) { return S.turno % S.jugadores.length; }
  function tipo(S, i) { return (S.tipos || [])[i] || 'mayor'; }
  function avanza(S) { S.turno++; S.nivel = S.palabra = null; S.fase = S.turno >= S.jugadores.length * S.rondas ? 'final' : 'pasar'; }

  var desde = { // fases desde las que vale cada acción
    preparar: ['inicio', 'final'], empezar: ['jugadores'], nivel: ['pasar'], otra: ['palabra'], dibujar: ['palabra'],
    acertado: ['dibujar'], seguir: ['acertado'], resolver: ['acertado'], corregir: ['pasar', 'final'], terminar: ['pasar'],
    pintar: ['pasar'], titular: ['titulo'], pizarra: ['inicio', 'jugadores'], salir: ['pizarra'], menu: ['jugadores', 'final']
  };
  function paso(antes, a) {
    if (!desde[a.t] || desde[a.t].indexOf(antes.fase) < 0) return antes;
    var S = copia(antes);
    switch (a.t) {
      case 'preparar': if (a.juego) S.juego = a.juego; S.fase = 'jugadores'; S.previo = null; break;
      case 'empezar':
        var t = a.jugadores.map(function (_, i) { return (a.tipos || [])[i] || 'mayor'; });
        if (a.jugadores.length > MAX || t.filter(function (x) { return x !== 'artista'; }).length < MIN) return antes;
        S.tipos = t;
        S.jugadores = a.jugadores.slice(); S.puntos = S.jugadores.map(function () { return 0; });
        S.tiempo = a.tiempo; S.rondas = a.rondas; S.listas = a.listas.slice();
        S.turno = 0; S.ultimo = S.previo = S.nivel = S.palabra = null; S.fase = 'pasar'; break;
      case 'nivel': if (tipo(S, dibujante(S)) === 'artista' || (a.nivel === 'peque') !== (tipo(S, dibujante(S)) === 'peque')) return antes; S.nivel = a.nivel; S.palabra = a.palabra; S.familia = a.familia || null; S.previo = null; S.fase = 'palabra'; break;
      case 'otra': S.palabra = a.palabra; S.familia = a.familia || null; break;
      case 'dibujar': S.quedan = (S.tiempo + (S.nivel === 'peque' ? EXTRA_PEQUE : 0)) * 1000; S.fase = 'dibujar'; break;
      case 'acertado': S.quedan = Math.max(0, Math.round(a.quedan)); S.fase = S.nivel === 'artista' ? 'titulo' : 'acertado'; break;
      case 'seguir': if (S.quedan <= 0) return antes; S.fase = 'dibujar'; break;
      case 'resolver':
        var d = dibujante(S), q = a.quien, p = PUNTOS[S.nivel];
        if (q !== null && (q === d || !(q in S.jugadores) || tipo(S, q) === 'artista')) return antes;
        var previo = copia(S); previo.previo = null;
        if (q !== null) { S.puntos[q] += p; S.puntos[d] += p; }
        S.ultimo = { palabra: S.palabra, nivel: S.nivel, dibuja: d, acierta: q, puntos: q === null ? 0 : p, ronda: Math.floor(S.turno / S.jugadores.length) + 1 };
        S.previo = previo; avanza(S); break;
      case 'pintar': if (tipo(S, dibujante(S)) !== 'artista') return antes; S.nivel = 'artista'; S.palabra = S.previo = null; S.quedan = TIEMPO_ARTISTA * 1000; S.fase = 'dibujar'; break;
      case 'titular': S.ultimo = { palabra: a.titulo, nivel: 'artista', dibuja: dibujante(S), acierta: null, puntos: 0, ronda: Math.floor(S.turno / S.jugadores.length) + 1 }; avanza(S); break;
      case 'pizarra': S.fase = 'pizarra'; break;
      case 'salir': case 'menu': S.fase = 'inicio'; S.previo = null; break;
      case 'corregir': if (!S.previo) return antes; S = S.previo; break;
      case 'terminar': S.fase = 'final'; break;
    }
    S.rev = antes.rev + 1;
    return S;
  }
  // Lo que vale en cualquier juego: menú, pizarra y preparar.
  function comun(S, a) { return ['preparar', 'pizarra', 'salir', 'menu'].indexOf(a.t) >= 0 ? paso(S, a) : S; }
  // Lo que puede ver la tele: nunca la palabra en juego.
  function publico(S) {
    var n = S.jugadores.length;
    return { juego: S.juego || 'garabatos', fase: S.fase, jugadores: S.jugadores, tipos: S.tipos, puntos: S.puntos, dibuja: n ? dibujante(S) : 0, orden: n ? S.turno % n + 1 : 0, ronda: n ? Math.floor(S.turno / n) + 1 : 0,
      rondas: S.rondas, tiempo: S.tiempo, nivel: S.nivel, familia: S.nivel && S.nivel !== 'artista' ? S.familia : null, quedan: S.quedan, ultimo: S.ultimo };
  }
  function clasificacion(S) { return S.jugadores.map(function (n, i) { return { i: i, nombre: n, puntos: S.puntos[i] }; }).filter(function (x) { return tipo(S, x.i) !== 'artista'; }).sort(function (a, b) { return b.puntos - a.puntos || a.i - b.i; }); }
  function ganadores(S) { var c = clasificacion(S); return !c.length || !c[0].puntos ? [] : c.filter(function (x) { return x.puntos === c[0].puntos; }); }
  function candidatas(listas, todas, nivel) {
    var r = []; listas.forEach(function (l) { ((todas[l] || {})[nivel] || []).forEach(function (p) { if (r.indexOf(p) < 0) r.push(p); }); }); return r;
  }
  // De qué familia sale una palabra: es la pista que ve todo el mundo.
  function familia(listas, todas, p) { for (var i = 0; i < listas.length; i++) { var l = todas[listas[i]] || {}; if (['facil', 'media', 'dificil'].some(function (n) { return (l[n] || []).indexOf(p) >= 0; })) return l.nombre; } return null; }
  // Evita las ya usadas hasta que se acaban todas las de ese nivel.
  function sortear(c, usadas, azar) {
    if (!c.length) return null;
    var l = c.filter(function (p) { return usadas.indexOf(p) < 0; });
    if (!l.length) { c.forEach(function (p) { usadas.splice(usadas.indexOf(p), 1); }); l = c; }
    var p = l[Math.floor((azar || Math.random)() * l.length)]; usadas.push(p); return p;
  }
  // Aligera un dibujo para el álbum: quita puntos casi repetidos hasta que quepa en un mensaje.
  function aligerar(trazos, tope) {
    for (var min = .002; ; min *= 1.6) {
      var r = trazos.map(function (t) {
        var p = t.p, o = p.slice(0, 2), n = p.length;
        for (var i = 2; i < n; i += 2) { var x = p[i] - o[o.length - 2], y = p[i + 1] - o[o.length - 1]; if (i === n - 2 || x * x + y * y >= min * min) o.push(p[i], p[i + 1]); }
        return { c: t.c, w: t.w, p: o };
      });
      if (JSON.stringify(r).length <= tope || min > .2) return r;
    }
  }
  var J = { aligerar: aligerar, PUNTOS: PUNTOS, NIVEL: NIVEL, MIN: MIN, MAX: MAX, nueva: nueva, paso: paso, publico: publico, clasificacion: clasificacion, ganadores: ganadores, candidatas: candidatas, sortear: sortear, familia: familia, tipo: tipo, avanza: avanza, comun: comun, dibujante: dibujante };
  if (typeof module !== 'undefined') module.exports = J; else raiz.Juego = J;
})(this);
