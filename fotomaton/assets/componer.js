// Monta la foto dentro del marco, en el propio móvil. El hueco es 4:3; si la foto tiene otra forma se llena y se recorta lo justo.
var Componer = (function () {
  var M = { h: [920, 784, 760, 570], v: [730, 974, 570, 760] }, E = 2.5, marcos = {};
  function imagen(url) { return new Promise(function (si, no) { var i = new Image(); i.onload = function () { si(i); }; i.onerror = no; i.src = url; }); }
  function marco(n, v) { var k = n + (v ? '-v' : '-h'); return marcos[k] || (marcos[k] = imagen('/marco-' + k + '.png').catch(function (e) { delete marcos[k]; throw e; })); }
  function lienzo(w, h) { var c = document.createElement('canvas'); c.width = Math.round(w); c.height = Math.round(h); return c; }
  function jpg(c, q) { return new Promise(function (si, no) { c.toBlob(function (b) { b ? si(b) : no(new Error('sin memoria')); }, 'image/jpeg', q); }); }
  // Fecha de la foto, para que la fototeca la ordene bien.
  function conFecha(b, d) {
    return b.arrayBuffer().then(function (a) {
      var p = function (n) { return ('0' + n).slice(-2); }, t = d.getFullYear() + ':' + p(d.getMonth() + 1) + ':' + p(d.getDate()) + ' ' + p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds()) + '\0';
      var x = [0xFF, 0xE1, 0, 72, 69, 120, 105, 102, 0, 0, 73, 73, 42, 0, 8, 0, 0, 0, 1, 0, 0x69, 0x87, 4, 0, 1, 0, 0, 0, 26, 0, 0, 0, 0, 0, 0, 0, 1, 0, 3, 0x90, 2, 0, 20, 0, 0, 0, 44, 0, 0, 0, 0, 0, 0, 0];
      for (var i = 0; i < 20; i++) x.push(t.charCodeAt(i)); x[3] = x.length - 2;
      return new Blob([new Uint8Array([0xFF, 0xD8]), new Uint8Array(x), new Uint8Array(a, 2)], { type: 'image/jpeg' });
    });
  }
  function montar(img, nombre) {
    var w = img.naturalWidth, h = img.naturalHeight, v = h > w, m = M[v ? 'v' : 'h'];
    return marco(nombre, v).then(function (f) {
      var c = lienzo(m[0] * E, m[1] * E), x = c.getContext('2d'), a = m[2] * E, b = m[3] * E, k = Math.max(a / w, b / h), sw = a / k, sh = b / k;
      x.fillStyle = '#16161B'; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = 'high'; x.drawImage(img, (w - sw) / 2, (h - sh) * .4, sw, sh, 80 * E, 104 * E, a, b); x.drawImage(f, 0, 0, c.width, c.height); return { lienzo: c, v: v };
    });
  }
  function mini(c) { var k = 760 / Math.max(c.width, c.height), m = lienzo(c.width * k, c.height * k), x = m.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(c, 0, 0, m.width, m.height); return jpg(m, .85); }
  // La limpia se manda tal cual sale de la cámara; solo se convierte si no es JPG.
  function limpia(archivo, img) { if (archivo.type === 'image/jpeg') return Promise.resolve(archivo); var k = Math.min(1, 4000 / Math.max(img.naturalWidth, img.naturalHeight)), c = lienzo(img.naturalWidth * k, img.naturalHeight * k); c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); return jpg(c, .93); }
  return { imagen: imagen, montar: montar, mini: mini, limpia: limpia, jpg: jpg, conFecha: conFecha, precargar: function (n) { marco(n, 0).catch(function () {}); marco(n, 1).catch(function () {}); } };
})();
