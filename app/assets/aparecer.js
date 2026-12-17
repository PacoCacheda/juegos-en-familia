// Pinta una imagen a medio aparecer. «t» va de 0 (casi nada) a 1 (entera). La misma semilla da siempre el mismo resultado,
// así que si la tele se recarga a mitad, sigue por donde iba.
function Aparecer(c) {
  var x = c.getContext('2d'), mini = document.createElement('canvas'), mx = mini.getContext('2d'), COLS = 8, FILAS = 6, peq = document.createElement('canvas'), de = null, ult = '';
  mini.width = peq.width = 240; mini.height = peq.height = 180;
  function azar(s) { return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function entera(ctx, i, w, h) { var k = Math.min(w / i.width, h / i.height), a = i.width * k, b = i.height * k; ctx.fillStyle = '#17503F'; ctx.fillRect(0, 0, w, h); ctx.drawImage(i, (w - a) / 2, (h - b) / 2, a, b); }
  this.pinta = function (img, forma, semilla, t) {
    var W = c.width, H = c.height, r = azar(semilla), i; t = Math.max(0, Math.min(1, t));
    if (t >= 1) return entera(x, img, W, H);
    if (forma === 'piezas') { // se destapan primero las del borde, que dicen menos
      var orden = []; for (i = 0; i < COLS * FILAS; i++) { var cx = i % COLS - (COLS - 1) / 2, cy = Math.floor(i / COLS) - (FILAS - 1) / 2; orden.push({ i: i, p: r() - Math.sqrt(cx * cx / 16 + cy * cy / 9) * .35 }); }
      orden.sort(function (a, b) { return a.p - b.p; }); entera(x, img, W, H); var n = Math.round(2 + t * (COLS * FILAS - 6)), w = W / COLS, h = H / FILAS;
      orden.slice(n).forEach(function (o) { var a = o.i % COLS * w, b = Math.floor(o.i / COLS) * h; x.fillStyle = '#0E3B34'; x.fillRect(a, b, w + .5, h + .5); x.fillStyle = '#17503F'; x.fillRect(a + 2, b + 2, w - 4, h - 4); });
    } else if (forma === 'borrosa') { // reducir y volver a ampliar sale mucho más barato que desenfocar
      // En el Mi Box lo caro es reducir la imagen grande y cambiar el tamaño del lienzo: se reduce una sola vez y se trabaja con esa copia.
      if (de !== img) { entera(peq.getContext('2d'), img, 240, 180); de = img; ult = ''; }
      var m = Math.round(5 * Math.pow(26, Math.pow(t, 1.5))), n2 = Math.max(3, Math.round(m * 3 / 4)); if (ult === m) return; ult = m;
      mx.imageSmoothingQuality = 'medium'; mx.drawImage(peq, 0, 0, m, n2); x.drawImage(mini, .5, .5, m - 1, n2 - 1, 0, 0, W, H);
    } else { // desde un detalle que se aleja
      var z = Math.pow(9, 1 - t), fx = .38 + r() * .24, fy = .3 + r() * .25, a = W * z, b = H * z; x.save(); x.beginPath(); x.rect(0, 0, W, H); x.clip();
      x.translate(-(a - W) * fx, -(b - H) * fy); entera(x, img, a, b); x.restore();
    }
  };
}
