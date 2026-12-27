/* /informe/ y /servicios/: cambiar de web, preguntar al texto y cambiar el idioma de la carta. Nada sale de la página. */
(() => {
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches, marcar = (bs, b) => bs.forEach(x => x.setAttribute('aria-pressed', x === b));
  const poner = (marco, src) => { marco.classList.add('cambia'); marco.addEventListener('load', () => marco.classList.remove('cambia'), { once: true }); marco.src = src; setTimeout(() => marco.classList.remove('cambia'), 2500); };
  const lenguas = document.querySelector('[data-lenguas]');
  if (lenguas) { const bs = [...lenguas.children], m = lenguas.parentElement.querySelector('iframe'); bs.forEach(b => b.addEventListener('click', () => { marcar(bs, b); poner(m, b.dataset.src); })); }
  const s = document.querySelector('.sis'); if (!s) return;
  const vs = [...s.querySelectorAll('[data-ver]')], qs = [...s.querySelectorAll('button[data-q]')], nota = s.querySelector('[data-nota]'), resp = s.querySelector('[data-resp]'), hoja = s.querySelector('[data-hoja]'), marco = s.querySelector('[data-marco]');
  let q = null, cuenta = 0;
  const contar = a => { cancelAnimationFrame(cuenta); const de = +nota.textContent, t0 = performance.now(); if (quieto) { nota.textContent = a; return; }
    const paso = t => { const k = Math.min(1, (t - t0) / 900); nota.textContent = Math.round(de + (a - de) * (1 - (1 - k) ** 3)); if (k < 1) cuenta = requestAnimationFrame(paso); }; cuenta = requestAnimationFrame(paso); };
  const contestar = () => { s.querySelectorAll('mark.on').forEach(m => m.classList.remove('on')); if (q === null) return;
    const m = s.querySelector(`.solo-${s.dataset.v} mark[data-q="${q}"]`); resp.classList.toggle('no', !m);
    if (!m) { resp.textContent = 'No está escrito en ninguna página. Una IA lo buscaría en otro sitio, o no lo diría.'; resp.lang = 'es'; hoja.scrollTo({ top: 0, behavior: quieto ? 'auto' : 'smooth' }); return; }
    m.classList.add('on'); resp.textContent = `«${m.textContent}»`; resp.lang = m.closest('[lang]').lang; hoja.scrollTo({ top: m.getBoundingClientRect().top - hoja.getBoundingClientRect().top + hoja.scrollTop - hoja.clientHeight / 2.4, behavior: quieto ? 'auto' : 'smooth' }); };
  const version = v => { if (s.dataset.v === v) return; s.dataset.v = v; vs.forEach(b => b.setAttribute('aria-pressed', b.dataset.ver === v)); contar(+nota.dataset[v]); poner(marco, `../ejemplo/${v}/`); hoja.scrollTop = 0; contestar(); };
  vs.forEach(b => b.addEventListener('click', () => version(b.dataset.ver)));
  qs.forEach(b => b.addEventListener('click', () => { q = +b.dataset.q; marcar(qs, b); contestar(); }));
  if (location.hash === '#arreglada') version('arreglada');
})();
