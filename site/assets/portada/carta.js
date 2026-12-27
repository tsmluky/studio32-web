/* Demostración de la carta en la portada. La carta en español está en el HTML (se lee sin JavaScript);
   aquí van las traducciones, las preguntas y la barra de antes y después. Local y platos inventados. */
(() => {
  'use strict';
  const caja = document.querySelector('.carta');
  if (!caja) return;
  const $ = (s) => caja.querySelector(s), $$ = (s) => [...caja.querySelectorAll(s)];
  const QUIETO = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const pantalla = $('.carta__pantalla'), lista = $('.cl'), respuesta = $('.carta__respuesta');

  const T = {
    es: null,   // se copia del HTML
    en: { sub: 'Rice dishes and seafood · Prices include VAT', mas: ['Meat', 'Fish', 'Drinks and wine'], cab: ['To start', 'Rice, per person', 'Dessert'], platos: [
      ['Patatas bravas', 'Fried potatoes, spicy sauce and garlic mayo'], ['Fried squid', 'Andalusian style, with lemon'], ['Esgarraet', 'Roasted red pepper, salt cod and olive oil'],
      ['Valencian paella', 'Chicken, rabbit, green beans and butter beans'], ['Arroz del senyoret', 'Seafood rice, everything already peeled'], ['Vegetable paella', 'Artichoke, beans, pepper and tomato'],
      ['Baked cheesecake', 'Homemade, creamy in the middle']],
      preg: ['Which rice dishes are under €17?', 'What can I order as a vegetarian?', 'Do you have seafood?'] },
    it: { sub: 'Riso e pesce · Prezzi IVA inclusa', mas: ['Carne', 'Pesce', 'Bevande e vini'], cab: ['Per iniziare', 'Riso, a persona', 'Dolce'], platos: [
      ['Patatas bravas', 'Patate fritte, salsa piccante e maionese all’aglio'], ['Calamari fritti', 'All’andalusa, con limone'], ['Esgarraet', 'Peperone arrosto, baccalà e olio d’oliva'],
      ['Paella valenciana', 'Pollo, coniglio, fagiolini e fagioli bianchi'], ['Arroz del senyoret', 'Riso ai frutti di mare, già sgusciati'], ['Paella di verdure', 'Carciofo, fagiolini, peperone e pomodoro'],
      ['Cheesecake al forno', 'Fatta in casa, cremosa al centro']],
      preg: ['Quali piatti di riso costano meno di 17 €?', 'Cosa posso ordinare se sono vegetariano?', 'Avete frutti di mare?'] },
    fr: { sub: 'Riz et fruits de mer · Prix TTC', mas: ['Viandes', 'Poissons', 'Boissons et vins'], cab: ['Pour commencer', 'Riz, par personne', 'Dessert'], platos: [
      ['Patatas bravas', 'Pommes de terre frites, sauce piquante et aïoli'], ['Calamars frits', 'À l’andalouse, avec du citron'], ['Esgarraet', 'Poivron rôti, morue et huile d’olive'],
      ['Paella valencienne', 'Poulet, lapin, haricots verts et haricots blancs'], ['Arroz del senyoret', 'Riz aux fruits de mer, déjà décortiqués'], ['Paella aux légumes', 'Artichaut, haricots, poivron et tomate'],
      ['Cheesecake au four', 'Fait maison, crémeux au centre']],
      preg: ['Quels riz sont à moins de 17 € ?', 'Que puis-je commander si je suis végétarien ?', 'Avez-vous des fruits de mer ?'] },
  };
  const li = $$('.cl li'), cab = $$('.cl h4'), preg = $$('[data-pregunta]'), mas = $$('.cl__mas b');
  T.es = { sub: $('.cl__sub').textContent, cab: cab.map((c) => c.textContent), mas: mas.map((m) => m.textContent),
    platos: li.map((l) => [l.querySelector('b').textContent, l.querySelector('span').textContent]), preg: preg.map((p) => p.textContent) };
  const FILTRO = {
    arroz: (l) => l.dataset.t.includes('arroz') && +l.dataset.p < 17,
    vegetal: (l) => l.dataset.t.includes('vegetal'),
    marisco: (l) => l.dataset.t.includes('marisco'),
  };
  let idioma = 'es', activa = null, x = 0, anim = 0;

  // ---------------------------------------------------------------- la hoja en PDF, con los mismos platos y alguno más
  const MAS = [['Entrecot de vaca', '22,00'], ['Secreto ibérico', '17,50'], ['Chuletas de cordero', '18,00'], ['Pollo de corral asado', '14,00'], ['Carrillera al vino tinto', '16,50'], ['Solomillo de cerdo', '15,00']];
  const MAS2 = [['Lubina a la espalda', '21,00'], ['Merluza en salsa verde', '18,00'], ['Bacalao al pilpil', '19,00'], ['Dorada a la sal', '20,00'], ['Rape a la marinera', '22,50'], ['Atún rojo a la plancha', '23,00']];
  const MAS3 = [['Agua', '2,50'], ['Refresco', '2,80'], ['Cerveza', '3,00'], ['Agua de Valencia', '7,00'], ['Copa de vino blanco', '3,80'], ['Copa de vino tinto', '3,80'], ['Botella de vino blanco', '18,00'], ['Botella de vino tinto', '19,00'], ['Cava brut nature', '21,00'], ['Café', '1,80'], ['Infusión', '2,00']];
  const linea = (n, p) => `<p class="pdf__plato"><span>${n} ${'. '.repeat(60)}</span><span>${p} €</span></p>`;
  const precio = (l) => l.querySelector('i').textContent.replace(/\s*€/, '');
  const grupo = (i, a, b) => `<p class="pdf__cab">${T.es.cab[i]}</p>` + li.slice(a, b).map((l, k) => linea(T.es.platos[a + k][0], precio(l))).join('');
  const aparte = (i, platos) => `<p class="pdf__cab">${T.es.mas[i]}</p>` + platos.map((e) => linea(...e)).join('');
  $('.carta__antes').innerHTML = '<div class="pdf__barra"><span>carta_2020_ok_FINAL.pdf</span><span>1 / 1</span></div><div class="pdf__hoja"><p class="pdf__titulo">Nuestra carta</p><div class="pdf__cols">'
    + grupo(0, 0, 3) + grupo(1, 3, 6) + aparte(0, MAS) + aparte(1, MAS2) + grupo(2, 6, 7) + aparte(2, MAS3) + '</div></div>';

  // ---------------------------------------------------------------- antes y después
  function poner(v) {
    x = Math.max(0, Math.min(100, v));
    pantalla.style.setProperty('--x', x + '%');
    pantalla.classList.toggle('con-barra', x > 0 && x < 100);
    $('[data-vista="antes"]').setAttribute('aria-pressed', x > 50);
    $('[data-vista="despues"]').setAttribute('aria-pressed', x <= 50);
  }
  function llevar(fin, dura = 700) {
    cancelAnimationFrame(anim);
    if (QUIETO) { poner(fin); return; }
    const ini = x, t0 = performance.now();
    const paso = (t) => {
      const k = Math.min(1, (t - t0) / dura), s = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      poner(ini + (fin - ini) * s);
      if (k < 1) anim = requestAnimationFrame(paso);
    };
    anim = requestAnimationFrame(paso);
  }
  let tocado = false, arrastra = false;
  const donde = (e) => { const r = pantalla.getBoundingClientRect(); return (e.clientX - r.left) / r.width * 100; };
  pantalla.addEventListener('pointerdown', (e) => { tocado = arrastra = true; cancelAnimationFrame(anim); pantalla.setPointerCapture(e.pointerId); if (e.pointerType === 'mouse') poner(donde(e)); });
  pantalla.addEventListener('pointermove', (e) => { if (arrastra) poner(donde(e)); });
  ['pointerup', 'pointercancel'].forEach((n) => pantalla.addEventListener(n, () => {
    if (!arrastra) return;
    arrastra = false;
    if (x < 12) llevar(0, 200); else if (x > 88) llevar(100, 200);
  }));
  $$('[data-vista]').forEach((b) => b.addEventListener('click', () => { tocado = true; llevar(b.dataset.vista === 'antes' ? 100 : 0); }));

  // ---------------------------------------------------------------- idiomas y preguntas
  function escribir() {
    const t = T[idioma];
    lista.lang = idioma;
    $('.cl__sub').textContent = t.sub;
    cab.forEach((c, i) => { c.textContent = t.cab[i]; });
    mas.forEach((m, i) => { m.textContent = t.mas[i]; });
    li.forEach((l, i) => { l.querySelector('b').textContent = t.platos[i][0]; l.querySelector('span').textContent = t.platos[i][1]; });
    preg.forEach((p, i) => { p.textContent = t.preg[i]; p.lang = idioma; });
    $$('[data-idioma]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.idioma === idioma));
    responder();
  }
  function responder() {
    lista.classList.toggle('filtrada', !!activa);
    preg.forEach((p) => p.setAttribute('aria-pressed', p.dataset.pregunta === activa));
    li.forEach((l) => l.classList.toggle('si', !!activa && FILTRO[activa](l)));
    if (!activa) return;
    const si = li.filter(FILTRO[activa]);
    respuesta.innerHTML = '<b>Está escrito en la carta:</b> ';
    respuesta.append(si.map((l) => `${l.querySelector('b').textContent} (${l.querySelector('i').textContent})`).join(', ') + '. Si la carta es una foto, ahí no hay texto que buscar.');
  }
  $$('[data-idioma]').forEach((b) => b.addEventListener('click', () => { tocado = true; idioma = b.dataset.idioma; escribir(); llevar(0); }));
  preg.forEach((p) => p.addEventListener('click', () => {
    tocado = true;
    activa = activa === p.dataset.pregunta ? null : p.dataset.pregunta;
    if (!activa) respuesta.textContent = respuesta.dataset.inicio;
    responder(); llevar(0);
    const r = pantalla.getBoundingClientRect();
    if (r.bottom < 260) pantalla.scrollIntoView({ block: 'center', behavior: QUIETO ? 'auto' : 'smooth' });
  }));
  respuesta.dataset.inicio = respuesta.textContent;

  // primero se ve la carta de hoy; al llegar a ella, la barra la va destapando sola una vez
  caja.classList.add('lista');
  if (QUIETO) { poner(50); return; }
  poner(100);
  const mirar = () => {
    const r = pantalla.getBoundingClientRect();
    if (r.top > window.innerHeight * .6 || r.bottom < 0) return;
    window.removeEventListener('scroll', mirar);
    setTimeout(() => { if (!tocado) llevar(0, 2200); }, 1300);
  };
  window.addEventListener('scroll', mirar, { passive: true });
  mirar();
})();
