// Reglas de Borrones: una imagen aparece poco a poco y puntúa quien antes reconoce al personaje.
(function (raiz) {
  var J = raiz.Juego || require('./juego.js'), FORMAS = ['piezas', 'borrosa', 'detalle'];
  var desde = { empezar: ['jugadores'], otro: ['pasar'], aparecer: ['pasar'], acertado: ['aparece'], seguir: ['quien'], resolver: ['quien'], corregir: ['pasar', 'final'], terminar: ['pasar'] };
  // 3 puntos en el primer tercio del tiempo, 2 en el segundo y 1 al final.
  function valor(quedan, tiempo) { var t = tiempo * 1000; return quedan > t * 2 / 3 ? 3 : quedan > t / 3 ? 2 : 1; }
  // Reparte las formas como una baraja: cada tres imágenes salen las tres, y nunca dos iguales seguidas. «pila» se modifica.
  function reparte(pila, ultima, azar) {
    azar = azar || Math.random;
    if (!pila.length) {
      FORMAS.forEach(function (f) { pila.splice(Math.floor(azar() * (pila.length + 1)), 0, f); });
      if (pila[0] === ultima) pila.push(pila.shift());
    }
    return pila.shift();
  }
  function paso(antes, a) {
    if (!desde[a.t]) return J.comun(antes, a);
    if (desde[a.t].indexOf(antes.fase) < 0) return antes;
    var S = JSON.parse(JSON.stringify(antes));
    switch (a.t) {
      case 'empezar': // quien marca «Mira» no presenta ni puntúa
        var v = a.jugadores.map(function (n, i) { return { n: n, t: (a.tipos || [])[i] || 'mayor' }; }).filter(function (x) { return x.t !== 'artista'; });
        if (v.length < J.MIN || v.length > J.MAX || !a.personaje) return antes;
        S.jugadores = v.map(function (x) { return x.n; }); S.tipos = v.map(function (x) { return x.t; }); S.puntos = v.map(function () { return 0; });
        S.tiempo = a.tiempo; S.rondas = a.rondas; S.listas = a.listas.slice(); S.turno = 0; S.ultimo = S.previo = S.nivel = S.palabra = null; S.personaje = a.personaje; S.fase = 'pasar'; break;
      case 'otro': S.personaje = a.personaje; break;
      case 'aparecer': S.previo = null; S.quedan = S.tiempo * 1000; S.fase = 'aparece'; break;
      case 'acertado': S.quedan = Math.max(0, Math.round(a.quedan)); S.fase = 'quien'; break;
      case 'seguir': if (S.quedan <= 0) return antes; S.fase = 'aparece'; break;
      case 'resolver':
        var d = J.dibujante(S), q = a.quien; if (q !== null && (q === d || !(q in S.jugadores))) return antes;
        var previo = JSON.parse(JSON.stringify(S)); previo.previo = null;
        var p = q === null ? 0 : valor(S.quedan, S.tiempo) + (J.tipo(S, q) === 'peque' ? 1 : 0); if (q !== null) S.puntos[q] += p;
        S.ultimo = { personaje: S.personaje, presenta: d, acierta: q, puntos: p, ronda: Math.floor(S.turno / S.jugadores.length) + 1 };
        S.previo = previo; S.personaje = a.personaje; J.avanza(S); break;
      case 'corregir': if (!S.previo) return antes; S = S.previo; break;
      case 'terminar': S.fase = 'final'; break;
    }
    S.rev = antes.rev + 1; return S;
  }
  // La tele recibe la imagen para ir enseñándola, pero no el nombre hasta que se resuelve.
  function publico(S) {
    var r = J.publico(S), p = S.personaje; r.familia = null;
    if (p && S.fase !== 'final') r.img = { id: p.id, familia: p.familia, forma: p.forma, semilla: p.semilla };
    return r;
  }
  var B = { FORMAS: FORMAS, valor: valor, reparte: reparte, paso: paso, publico: publico };
  if (typeof module !== 'undefined') module.exports = B; else raiz.Borrones = B;
})(this);
