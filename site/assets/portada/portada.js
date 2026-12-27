/* Portada · Visibilidad en IA: aparición al bajar y la demo del mapa. El mapa del hero está en noche.js. */
(() => {
  'use strict';

  const QUIETO = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s) => document.querySelector(s);

  // ---------------------------------------------------------------- aparecer al hacer scroll
  const ver = (el) => {
    el.classList.add('visto');
    el.querySelectorAll('[data-v]').forEach((b) => b.style.setProperty('--v', b.dataset.v));
    el.querySelectorAll('[data-cuenta]').forEach(contar);
  };
  function contar(b) {
    const fin = +b.dataset.cuenta;
    if (QUIETO) { b.textContent = fin; return; }
    const t0 = performance.now(), dura = 1100;
    const paso = (t) => {
      const x = Math.min(1, (t - t0) / dura);
      b.textContent = Math.round(fin * (1 - Math.pow(1 - x, 3)));
      if (x < 1) requestAnimationFrame(paso);
    };
    requestAnimationFrame(paso);
  }
  const vistos = [...document.querySelectorAll('.aparece, .validez, .maqueta')];
  if (QUIETO) vistos.forEach(ver);
  else {
    // sin IntersectionObserver a propósito: se mira la posición al cargar y al hacer scroll (funciona siempre)
    document.documentElement.classList.add('anim');
    let pendiente = false;
    const revisar = () => {
      pendiente = false;
      const alto = window.innerHeight;
      vistos.forEach((el) => { if (!el.classList.contains('visto') && el.getBoundingClientRect().top < alto * .92) ver(el); });
    };
    const pedir = () => { if (!pendiente) { pendiente = true; requestAnimationFrame(revisar); } };
    window.addEventListener('scroll', pedir, { passive: true });
    window.addEventListener('resize', pedir);
    revisar();
    setTimeout(revisar, 400);                     // por si se llega con un #ancla
  }

  // ---------------------------------------------------------------- la demo dentro de la portada
  // Se carga sola al acercarse, también en el móvil: el mapa real, que se mueve y se amplía, es la mejor invitación.
  const marco = $('#demo-marco'), boton = $('#demo-cargar');
  let puesta = false;
  const poner = () => {
    if (puesta) return;
    puesta = true;
    const f = document.createElement('iframe');
    f.src = 'auditoria/?embed=1';
    f.title = 'Mapa del Índice Studio32';
    f.loading = 'lazy';
    f.setAttribute('allow', 'fullscreen');
    marco.appendChild(f);
    f.addEventListener('load', () => boton.remove());
  };
  boton.addEventListener('click', poner);
  {
    const cerca = () => { if (marco.getBoundingClientRect().top < window.innerHeight + 500) { poner(); window.removeEventListener('scroll', cerca); } };
    window.addEventListener('scroll', cerca, { passive: true });
    window.addEventListener('load', cerca);
  }
})();
