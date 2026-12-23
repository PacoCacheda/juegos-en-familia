// Reglas de «¿Quién sabe más?» que no dependen de la pantalla: puntos, orden de preguntas y respuestas.
(function (raiz) {
  'use strict';
  var TIEMPO = 10000; // milisegundos para contestar
  /** 4, 3, 2 o 1 según lo pronto que se conteste; el doble en la última pregunta. */
  function puntos(ms, doble) { var p = ms < 3000 ? 4 : ms < 6000 ? 3 : ms < 8000 ? 2 : ms <= TIEMPO + 600 ? 1 : 0; return doble ? p * 2 : p; }
  /** Cuánto se deja la pregunta sola en la tele antes de las respuestas, si no hay iPad que la lea. */
  function lectura(texto) { return Math.max(3500, Math.min(8000, 2200 + 55 * String(texto).length)); }
  function mezcla(l, azar) { l = l.slice(); for (var i = l.length - 1; i > 0; i--) { var j = Math.floor(azar() * (i + 1)), x = l[i]; l[i] = l[j]; l[j] = x; } return l; }
  /** Preguntas de las categorías elegidas, turnándose entre ellas, y primero las que no han salido hace poco. */
  function elegir(lista, cats, total, usadas, azar) {
    azar = azar || Math.random; var montones = cats.map(function (c) {
      var m = mezcla(lista.filter(function (p) { return p.cat === c; }), azar);
      return m.sort(function (a, b) { return (usadas.indexOf(a.id) >= 0) - (usadas.indexOf(b.id) >= 0); });
    }).filter(function (m) { return m.length; });
    var orden = mezcla(montones.map(function (_, i) { return i; }), azar), fuera = [], k = 0;
    while (fuera.length < total && montones.some(function (m) { return m.length; })) { var m = montones[orden[k++ % orden.length]]; if (m.length) fuera.push(m.shift()); }
    return fuera;
  }
  /** Las cuatro respuestas en un orden al azar; devuelve los textos y dónde ha quedado la buena. */
  function respuestas(p, azar) { var l = mezcla([p.ok].concat(p.mal.slice(0, 3)), azar || Math.random); return { op: l, buena: l.indexOf(p.ok) }; }
  var R = { TIEMPO: TIEMPO, puntos: puntos, lectura: lectura, elegir: elegir, respuestas: respuestas };
  if (typeof module !== 'undefined') module.exports = R; else raiz.Reglas = R;
})(this);
