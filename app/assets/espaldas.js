// Reglas de De espaldas: uno no ve la tele y adivina las palabras que los demás le describen.
(function (raiz) {
  var J = raiz.Juego || require('./juego.js'), EXTRA_PEQUE = 30;
  var desde = { empezar: ['jugadores'], nivel: ['pasar'], ya: ['listo'], acierto: ['adivinar'], pasa: ['adivinar'], fin: ['adivinar'], cambiar: ['repaso'], guardar: ['repaso'], corregir: ['pasar', 'final'], terminar: ['pasar'] };
  function pon(S, a) { S.palabra = a.palabra; S.familia = a.familia || null; S.imagen = a.imagen || null; }
  function paso(antes, a) {
    if (!desde[a.t]) return J.comun(antes, a);
    if (desde[a.t].indexOf(antes.fase) < 0) return antes;
    var S = JSON.parse(JSON.stringify(antes)), d = S.jugadores.length ? J.dibujante(S) : 0;
    switch (a.t) {
      case 'empezar': // quien marca «Mira» no entra en los turnos
        var v = a.jugadores.map(function (n, i) { return { n: n, t: (a.tipos || [])[i] || 'mayor' }; }).filter(function (x) { return x.t !== 'artista'; });
        if (v.length < J.MIN || v.length > J.MAX) return antes;
        S.jugadores = v.map(function (x) { return x.n; }); S.tipos = v.map(function (x) { return x.t; }); S.puntos = v.map(function () { return 0; });
        S.tiempo = a.tiempo; S.rondas = a.rondas; S.listas = a.listas.slice(); S.turno = 0; S.ultimo = S.previo = S.nivel = S.palabra = null; S.palabras = []; S.fase = 'pasar'; break;
      case 'nivel': if ((a.nivel === 'peque') !== (J.tipo(S, d) === 'peque')) return antes; S.nivel = a.nivel; S.previo = null; S.palabras = []; S.fase = 'listo'; break;
      case 'ya': pon(S, a); S.palabras = []; S.quedan = (S.tiempo + (S.nivel === 'peque' ? EXTRA_PEQUE : 0)) * 1000; S.fase = 'adivinar'; break;
      case 'acierto': case 'pasa': S.palabras.push({ p: S.palabra, ok: a.t === 'acierto' }); S.quedan = Math.max(0, Math.round(a.quedan)); pon(S, a); break;
      case 'fin': S.palabras.push({ p: S.palabra, ok: false }); pon(S, { palabra: null }); S.quedan = 0; S.fase = 'repaso'; break;
      case 'cambiar': if (!S.palabras[a.i]) return antes; S.palabras[a.i].ok = !S.palabras[a.i].ok; break;
      case 'guardar':
        var previo = JSON.parse(JSON.stringify(S)); previo.previo = null;
        var n = S.palabras.filter(function (x) { return x.ok; }).length, p = n * J.PUNTOS[S.nivel];
        S.puntos[d] += p; S.ultimo = { juega: d, nivel: S.nivel, aciertos: n, puntos: p, palabras: S.palabras, ronda: Math.floor(S.turno / S.jugadores.length) + 1 };
        S.previo = previo; S.palabras = []; J.avanza(S); break;
      case 'corregir': if (!S.previo) return antes; S = S.previo; break;
      case 'terminar': S.fase = 'final'; break;
    }
    S.rev = antes.rev + 1; return S;
  }
  // Aquí la tele sí enseña la palabra: es el juego. Solo mientras se adivina.
  function publico(S) { var r = J.publico(S); if (S.fase === 'adivinar') { r.palabra = S.palabra; r.imagen = S.imagen; } else r.familia = null; r.palabras = S.palabras || []; return r; }
  var E = { paso: paso, publico: publico };
  if (typeof module !== 'undefined') module.exports = E; else raiz.Espaldas = E;
})(this);
