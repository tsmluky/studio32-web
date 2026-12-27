/* La ciudad de noche: un lienzo propio sobre un fondo ya dibujado, sin librería de mapas (la portada carga antes).
   ciudades.json sale de los datos del mapa (Visibilidad-IA → herramientas/ciudades_portada.py). Cada punto trae su nivel:
   0 en los mapas · 1 con web propia · 2 la web funciona · 3 en inglés · 4 y con la carta en texto. */
(() => {
  'use strict';
  const caja = document.querySelector('.noche');
  if (!caja) return;
  const $ = (s) => caja.querySelector(s);
  const mapa = $('.noche__mapa'), lienzo = $('canvas'), c = lienzo.getContext('2d');
  const numero = $('.noche__cuenta b'), lugar = $('.noche__lugar'), frase = $('.noche__frase'), burbuja = $('.noche__pregunta span');
  const pasos = [...caja.querySelectorAll('.noche__pasos li')];
  const QUIETO = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const FRASES = ['restaurantes en los mapas', 'con web propia', 'con una web que funciona', 'con una web que funciona, en inglés', 'en inglés y con la carta escrita en texto'];
  const T = { llegar: 500, encender: 1700, barrer: 1500, paso: 2500, fin: 5200 };
  const miles = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  const suave = (k) => (k < 0 ? 0 : k > 1 ? 1 : k * k * (3 - 2 * k));

  let W = 0, H = 0, D = 1, ciudades = null, i = 0, inicio = 0, visible = true, cuadro = 0, pausa = 0;
  let P = [];             // puntos de la ciudad: x, y, nivel, distancia al centro (0-1), fase
  let pasoVisto = -1;

  const halo = (r, color) => {      // un punto de luz ya dibujado: se copia, no se recalcula
    const s = document.createElement('canvas'); s.width = s.height = 64;
    const g = s.getContext('2d'), d = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    d.addColorStop(0, `rgba(255,250,235,1)`); d.addColorStop(r, `rgba(${color},.95)`); d.addColorStop(r + .1, `rgba(${color},.32)`); d.addColorStop(1, `rgba(${color},0)`);
    g.fillStyle = d; g.fillRect(0, 0, 64, 64); return s;
  };
  const LUZ = halo(.16, '240,190,98'), FUERTE = halo(.2, '255,214,130');

  function medir() {
    const r = mapa.getBoundingClientRect();
    D = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height;
    lienzo.width = Math.round(W * D); lienzo.height = Math.round(H * D);
    if (ciudades) colocar();
  }
  function colocar() {              // mismo encuadre que object-fit: cover
    const p = ciudades[i].p, lado = Math.max(W, H), ox = (W - lado) / 2, oy = (H - lado) / 2;
    P = [];
    for (let k = 0; k < p.length; k += 3) {
      const x = ox + p[k] / 1000 * lado, y = oy + p[k + 1] / 1000 * lado;
      if (x < -8 || y < -8 || x > W + 8 || y > H + 8) continue;
      P.push([x, y, p[k + 2], Math.hypot(x - W / 2, y - H / 2) / Math.hypot(W / 2, H / 2), (k * 7.13) % 6.283]);
    }
    P.sort((a, b) => a[2] - b[2]);
  }
  function pintar(t) {
    const n = ciudades[i].n;
    const desde = T.llegar + T.encender;                       // cuándo empieza el primer barrido
    const paso = t < desde + 900 ? 0 : Math.min(4, 1 + Math.floor((t - desde - 900) / T.paso));
    const enPaso = paso ? t - desde - 900 - (paso - 1) * T.paso : 0;
    c.setTransform(D, 0, 0, D, 0, 0); c.clearRect(0, 0, W, H);
    const frente = enPaso / T.barrer * 1.15, escala = Math.max(.8, Math.min(1.25, W / 520)) * (P.length < 500 ? 1.35 : 1);
    c.globalCompositeOperation = 'lighter';
    for (const [x, y, nivel, d, fase] of P) {
      const nace = suave((t - T.llegar - d * T.encender) / 420);
      if (!nace) continue;
      let luz = nivel >= paso ? 1 : nivel < paso - 1 ? 0 : 1 - suave((frente - d) / .16);   // se apaga cuando pasa la onda
      if (luz > .02) {
        const fin = paso === 4 && nivel === 4 ? suave((frente - d) / .3) : 0;
        const r = (nace < 1 ? 5 + 6 * (1 - nace) : 5) * escala * (1 + fin * (.9 + .16 * Math.sin(t / 420 + fase)));
        c.globalAlpha = luz * nace * (fin ? 1 : .82);
        c.drawImage(fin ? FUERTE : LUZ, x - r, y - r, 2 * r, 2 * r);
      }
      if (luz < 1) { c.globalAlpha = .34 * (1 - luz); c.fillStyle = '#8d7a58'; c.fillRect(x - .9, y - .9, 1.8, 1.8); }
    }
    if (paso && frente < 1.15) {                               // la onda que va leyendo
      const r = frente * Math.hypot(W / 2, H / 2);
      c.globalAlpha = .5 * (1 - frente / 1.15); c.strokeStyle = '#f0be62'; c.lineWidth = 1.5;
      c.beginPath(); c.arc(W / 2, H / 2, r, 0, 6.2832); c.stroke();
      c.globalAlpha *= .22; c.lineWidth = 26; c.beginPath(); c.arc(W / 2, H / 2, Math.max(0, r - 14), 0, 6.2832); c.stroke();
    }
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';

    const k = paso ? suave(enPaso / (T.barrer * .9)) : suave((t - T.llegar) / T.encender);
    numero.textContent = miles(Math.round(paso ? n[paso - 1] + (n[paso] - n[paso - 1]) * k : n[0] * k));
    if (paso !== pasoVisto) {
      pasoVisto = paso; frase.textContent = FRASES[paso];
      pasos.forEach((li, j) => li.classList.toggle('va', j <= paso));
    }
    const letras = Math.floor((t - 300) / 34), q = ciudades[i].pregunta;
    if (burbuja.dataset.n !== String(Math.min(letras, q.length))) {
      burbuja.dataset.n = Math.min(letras, q.length);
      burbuja.textContent = q.slice(0, Math.max(0, letras)); burbuja.classList.toggle('escribe', letras < q.length);
    }
    return t > desde + 900 + 3 * T.paso + T.fin;
  }
  function ciudad(j) {
    i = j % ciudades.length; pasoVisto = -1;
    const s = ciudades[i];
    lugar.textContent = s.nombre;
    pasos.forEach((li, k) => { li.querySelector('b').textContent = miles(s.n[k]); });
    const vieja = mapa.querySelector('img.ve');
    if (!vieja || vieja.dataset.c !== s.fondo) {
      const im = new Image(); im.alt = ''; im.dataset.c = s.fondo; im.src = `${caja.dataset.fondos || 'assets/portada/ciudades/'}${s.fondo}.webp`;
      im.decode().catch(() => {}).then(() => { mapa.insertBefore(im, lienzo); requestAnimationFrame(() => { im.classList.add('ve'); if (vieja) { vieja.classList.remove('ve'); setTimeout(() => vieja.remove(), 1200); } }); });
    }
    colocar(); inicio = performance.now();
  }
  function bucle(t) {
    cuadro = 0;
    if (!visible || document.hidden) { pausa = pausa || t; return; }
    if (pausa) { inicio += t - pausa; pausa = 0; }
    if (pintar(t - inicio)) ciudad(i + 1);
    cuadro = requestAnimationFrame(bucle);
  }
  const seguir = () => { if (!cuadro && ciudades && !QUIETO) cuadro = requestAnimationFrame(bucle); };

  async function arrancar() {
    try { ciudades = await (await fetch(caja.dataset.ciudades)).json(); } catch { return; }
    if (caja.dataset.solo) ciudades = ciudades.filter((x) => x.fondo === caja.dataset.solo);   // página de una ciudad
    medir(); ciudad(0);
    if (QUIETO) { const fijo = 1e6; pintar(fijo); window.addEventListener('resize', () => { medir(); pintar(fijo); }); return; }
    window.addEventListener('resize', medir);
    document.addEventListener('visibilitychange', seguir);
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; seguir(); }).observe(mapa);
    seguir();
  }
  if (document.readyState === 'complete') arrancar(); else window.addEventListener('load', arrancar);
})();
