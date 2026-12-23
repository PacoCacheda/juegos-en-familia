// Reglas de «¿Qué suena?» que no dependen de la pantalla: entender lo que se ha dicho y los tramos de la canción.
(function (raiz) {
  'use strict';
  var VACIAS = 'the a an el la los las lo de del en y e and of to is it i you me mi my un una uno o oh on in for with que por con al su your'.split(' ');
  var TRAMOS = [1, 3, 7, 30]; // segundos que suena cada vez, siempre desde el principio
  var VALOR = [4, 3, 2, 1]; // puntos por acertar el título o el cantante, según el trozo que había sonado al pulsar
  /** Título o cantante: 4, 3, 2 o 1 según el trozo; los dos, uno más. */
  function puntos(tramo, titulo, artista) { if (!titulo && !artista) return 0; return VALOR[Math.max(0, Math.min(VALOR.length - 1, tramo | 0))] + (titulo && artista ? 1 : 0); }
  function norm(s) {
    return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\(.*?\)|\[.*?\]/g, ' ')
      .replace(/&/g, ' y ').replace(/[^a-z0-9ñ]+/g, ' ').replace(/\s+/g, ' ').trim();
  }
  function cifras(s) { return s.replace(/\b(\d+)\b/g, function (n) { return ({ 1: 'uno', 2: 'dos', 3: 'tres', 4: 'cuatro', 5: 'cinco', 10: 'diez' })[n] || n; }); }
  function palabras(s) { // sin las palabras de relleno, salvo que casi no quede nada («Take On Me»)
    var t = cifras(norm(s)).split(' ').filter(Boolean), f = t.filter(function (p) { return VACIAS.indexOf(p) < 0; });
    return f.length < 2 && t.length > f.length ? t : f;
  }
  function fon(p) { // cómo suena, más o menos: «billie» y «billy», «queen» y «quin»
    return p.replace(/ph/g, 'f').replace(/qu/g, 'k').replace(/c([aou])/g, 'k$1').replace(/ck/g, 'k').replace(/h/g, '').replace(/y/g, 'i').replace(/z/g, 's').replace(/v/g, 'b').replace(/w/g, 'u').replace(/(.)\1+/g, '$1').replace(/ie$/, 'i');
  }
  function distancia(a, b) {
    var m = a.length, n = b.length, d = [], i, j; for (i = 0; i <= m; i++) d[i] = [i];
    for (j = 1; j <= n; j++) d[0][j] = j;
    for (i = 1; i <= m; i++) for (j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[m][n];
  }
  function parecida(p, q) {
    if (p === q) return true; if (p.length < 3 || q.length < 3) return false; var a = fon(p), b = fon(q); if (a === b) return true;
    var t = Math.max(a.length, b.length); return t >= 5 && a[0] === b[0] && distancia(a, b) <= (t >= 9 ? 2 : 1);
  }
  /** ¿Lo dicho contiene este nombre? Vale con casi todas sus palabras, aunque el iPad entienda alguna un poco mal. */
  function contiene(dicho, nombre) {
    var n = palabras(nombre), d = cifras(norm(dicho)).split(' ').filter(Boolean); // lo dicho, con todas sus palabras if (!n.length || !d.length) return false;
    var junto = palabras(dicho).join(''), nj = n.join(''); if (nj.length >= 5 && (junto.indexOf(nj) >= 0 || parecidaLarga(junto, nj))) return true;
    var ok = n.filter(function (p) { return d.some(function (q) { return parecida(p, q); }); }), bien = ok.length;
    if (n.length <= 2 ? bien === n.length : bien / n.length >= 0.66) return true;
    // De dos palabras, con la más rara basta («Barbie» por «Barbie Girl»), si ninguna otra canción la lleva en el título
    return n.length === 2 && bien === 1 && unicas && ok[0].length >= 5 && unicas[ok[0]] === 1 && d.some(function (q) { return fon(q) === fon(ok[0]); });
  }
  var unicas = null;
  function catalogo(l) { unicas = {}; l.forEach(function (c) { var v = {}; [c.titulo].concat(c.alias || []).forEach(function (t) { palabras(t).forEach(function (p) { if (!v[p]) { v[p] = 1; unicas[p] = (unicas[p] || 0) + 1; } }); }); }); }
  function parecidaLarga(junto, nj) { // «billy jean» y «billiejean»: se compara sin espacios, por trozos del mismo largo
    if (nj.length < 6) return false; var tope = Math.floor(nj.length / 8);
    for (var i = 0; i + nj.length <= junto.length + 1; i++) if (distancia(junto.substr(i, nj.length), nj) <= tope) return true;
    return false;
  }
  function deInterprete(c, x) { // un «alias» es del intérprete si sus palabras salen en el nombre del intérprete
    var a = palabras(c.artista + ' ' + (c.apple ? c.apple[1] : '')), j = norm(c.artista).replace(/ /g, ''); return norm(x).replace(/ /g, '') === j || palabras(x).every(function (p) { return a.indexOf(p) >= 0; });
  }
  function interpretes(c) { // «Carlos Vives y Shakira» vale como «Shakira»
    var l = [c.artista].concat(norm(c.artista).split(/ y |, /)).concat((c.alias || []).filter(function (x) { return deInterprete(c, x); }));
    if (c.apple && c.apple[1]) l.push(c.apple[1]);
    return l.filter(function (x) { return palabras(x).length; });
  }
  /** textos: lo que ha entendido el iPad (varias versiones). Devuelve qué se ha acertado y los puntos. */
  function juzgar(c, textos) {
    var titulos = [c.titulo].concat((c.alias || []).filter(function (x) { return !deInterprete(c, x); })), t = false, a = false;
    if (c.apple && c.apple[0]) titulos.push(c.apple[0]);
    (textos || []).forEach(function (x) {
      if (!t && titulos.some(function (y) { return contiene(x, y); })) t = true;
      if (!a && interpretes(c).some(function (y) { return contiene(x, y); })) a = true;
    });
    return { titulo: t, artista: a, puntos: (t ? 1 : 0) + (a ? 1 : 0) };
  }
  function vacio(textos) { return !(textos || []).some(function (x) { return norm(x).split(' ').some(function (p) { return p && VACIAS.indexOf(p) < 0; }); }); }
  /** Orden de juego: no repite canciones de partidas recientes mientras queden otras. */
  function elegir(lista, familias, cuantas, usadas, azar) {
    azar = azar || Math.random; var l = lista.filter(function (c) { return familias.indexOf(c.familia) >= 0; }), vistos = {};
    l = l.filter(function (c) { if (vistos[c.id]) return false; vistos[c.id] = 1; return true; });
    for (var i = l.length - 1; i > 0; i--) { var j = Math.floor(azar() * (i + 1)), x = l[i]; l[i] = l[j]; l[j] = x; }
    l.sort(function (x, y) { return (usadas.indexOf(x.id) >= 0) - (usadas.indexOf(y.id) >= 0); });
    return l.slice(0, cuantas);
  }
  var R = { catalogo: catalogo, puntos: puntos, VALOR: VALOR, TRAMOS: TRAMOS, norm: norm, contiene: contiene, juzgar: juzgar, vacio: vacio, elegir: elegir };
  if (typeof module !== 'undefined') module.exports = R; else raiz.Reglas = R;
})(this);
