"""Páginas del Índice Studio32: el informe, una por ciudad y las guías. Todo sale de site/auditoria/datos (los datos del mapa).
    python _plantillas/generar-indice.py
Escribe site/indice/, site/indice/<ciudad>/, site/guias/, site/guias/<guía>/, actualiza el sitemap y las cifras de la portada
y del mapa (marcas data-c="clave"). Repetible: después de volver a exportar los datos, basta con lanzarlo otra vez.
Las cifras no se escriben a mano en ningún sitio: si un texto lleva número, sale de aquí."""
import html, json, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; SITE = ROOT / 'site'; DATOS = SITE / 'auditoria' / 'datos'
HOST = 'https://www.studio32.es/'; V = '20261227-5'
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
P = json.loads((DATOS / 'puntos.json').read_text(encoding='utf-8'))
d, m, a = P['medido'].split('/'); FECHA = f'{MESES[int(m) - 1]} de {a}'; ISO = f'{a}-{m}-{d}'
EDS = json.loads((Path(__file__).parent / 'ediciones.json').read_text(encoding='utf-8')); ED = EDS[-1]
ORDEN = ['', 'Primera', 'Segunda', 'Tercera', 'Cuarta', 'Quinta', 'Sexta', 'Séptima', 'Octava', 'Novena', 'Décima']
ordinal = lambda n: ORDEN[n] + ' edición' if n < len(ORDEN) else f'Edición {n}'
mes_de = lambda f: f'{MESES[int(f.split("/")[1]) - 1]} de {f.split("/")[2]}'
CIUDADES = [('València', 'València', 'valencia', 'en València'), ('Alacant / Alicante', 'Alicante', 'alicante', 'en Alicante'), ('Benidorm', 'Benidorm', 'benidorm', 'en Benidorm'),
            ('Dénia', 'Dénia', 'denia', 'en Dénia'), ('Castelló de la Plana / Castellón de la Plana', 'Castelló', 'castellon', 'en Castelló')]
e = html.escape
miles = lambda n: f'{n:,}'.replace(',', '.')
pct = lambda x, n: round(100 * x / n) if n else 0
def dec(x): return f'{x:.1f}'.replace('.', ',')
def uno_de(x, n):
    """«3 de cada 100», con el número redondo que mejor se entiende."""
    p = 100 * x / n
    return f'{round(p)} de cada 100' if p < 12 or p % 10 > 2 and p % 10 < 8 else f'{round(p / 10)} de cada 10'

# ---------------------------------------------------------------- cuentas
def grupo():
    return {'n': 0, 'web': 0, 'fichas': []}
def leer(x): return json.loads((DATOS / 'r' / f'{x[0]}.json').read_text(encoding='utf-8'))
CAUSAS = [('no existe.', 'el dominio ya no existe'), ('dominio caducado', 'el dominio caducó y hoy lleva a otra web'), ('vacía', 'la web está vacía o en construcción'), ('no lleva a la web del restaurante', 'la dirección no lleva a la web del restaurante'),
          ('Google las cerró', 'era una web gratuita de Google, cerradas en 2024'), ('no dejó entrar', 'la web no deja entrar a lectores automáticos'), ('No pudimos confirmar', 'no pudimos confirmar que fuera su web'), ('', 'dio un error o no cargó')]
G = defaultdict(grupo); T = grupo()
def meter(mun, nivel, f=None):
    for g in (G[mun], T):
        g['n'] += 1; g['web'] += nivel > 0
        if f: g['fichas'].append(f)
for x in P['otros']: meter(x[1], 0)
for x in P['sin_leer']: meter(x[2], 1)
for x in P['medidos']: meter(x[2], 2, json.loads((DATOS / 'r' / f'{x[0]}.json').read_text(encoding='utf-8')))

def cuentas(g):
    F = g['fichas']; n = len(F); est = lambda f: {c['id']: c['estado'] for b in f['comprobaciones'] for c in b['comprobaciones']}
    E = [est(f) for f in F]; mal = lambda c: sum(x.get(c) == 'mal' for x in E); no_ok = lambda c: sum(x.get(c) in ('mal', 'aviso') for x in E)
    en = sum('en' in f['idiomas'] for f in F); carta = Counter(f['carta'] for f in F)
    return {'mapas': g['n'], 'web': g['web'], 'viva': n, 'en': en, 'en_carta': sum('en' in f['idiomas'] and f['carta'] == 'texto' for f in F),
            'solo_es': sum(set(f['idiomas']) <= {'es'} for f in F), 'cinco': sum(len(f['idiomas']) >= 5 for f in F), 'fr': sum('fr' in f['idiomas'] for f in F),
            'it': sum('it' in f['idiomas'] for f in F), 'de': sum('de' in f['idiomas'] for f in F), 'carta': carta, 'sin_carta': n - carta['texto'],
            'schema': mal('schema'), 'horario': mal('horario'), 'desc': mal('descripcion'), 'media': sum(f['nota'] for f in F) / n if n else 0,
            'tramos': [sum(f['tramo'] == t for f in F) for t in range(4)], 'faltas': sorted(((no_ok(c), c) for c in NOMBRES if c != 'idiomas'), reverse=True), 'fecha': FECHA}
NOMBRES = {'schema': ('la ficha de restaurante para máquinas', 'schema.org con tipo, dirección, horario y carta. No se ve en la página: es para quien la lee sin ojos.'),
           'titulo': ('un título que diga qué eres y dónde', '«Inicio» o solo el nombre no ayudan. «Arrocería en el Cabanyal, València» sí.'),
           'descripcion': ('la descripción para buscadores', 'Una o dos frases con tu cocina, tu zona y lo que te hace distinto.'),
           'carta': ('la carta en texto, con precios', 'Es lo que más se pregunta y lo que más se queda en una foto o en un PDF.'),
           'horario': ('el horario escrito', 'Días y horas en texto, igual que en Google.'),
           'faq': ('respuestas a lo que pregunta un turista', '¿Se puede ir con niños? ¿Hay terraza? ¿Hace falta reservar?'),
           'idiomas': ('la web en los idiomas del turista', 'El inglés primero. Después, italiano y francés.'),
           'perfiles': ('enlaces a sus fichas', 'Google Maps, TripAdvisor o TheFork, para confirmar que eres tú.')}
MOTIVOS = Counter(next(n for k, n in CAUSAS if k in leer(x)['motivo']) for x in P['sin_leer'])
C = cuentas(T); CI = {arch: cuentas(G[mun]) for mun, _, arch, _ in CIUDADES}

# ---------------------------------------------------------------- piezas
def nav(pre):
    return f'''<nav class="nav" aria-label="Navegación principal">
    <div class="contenedor nav__dentro">
        <a class="marca" href="{pre or "./"}" aria-label="Studio32, inicio">
            <span class="marca__nombre">Studio32</span>
            <span class="marca__sub">Visibilidad en IA</span>
        </a>
        <div class="nav__enlaces">
            <a href="{pre}auditoria/">El mapa</a>
            <a href="{pre}indice/">El índice</a>
            <a href="{pre}informe/">El informe</a>
            <a href="{pre}servicios/">Servicios</a>
            <a href="{pre}#precio">Precio</a>
        </div>
        <a class="boton boton--oro boton--peq" href="{pre}auditoria/">Buscar mi restaurante</a>
    </div>
</nav>
'''
def cabeza(ruta, titulo, desc, grafo, extra=''):
    pre = '../' * ruta.count('/')
    return pre, f'''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <title>{e(titulo)}</title>
    <meta name="description" content="{e(desc)}">
    <link rel="canonical" href="{HOST}{ruta}">
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="Studio32">
    <meta property="og:title" content="{e(titulo)}">
    <meta property="og:description" content="{e(desc)}">
    <meta property="og:locale" content="es_ES">
    <meta property="og:url" content="{HOST}{ruta}">
    <meta property="og:image" content="{HOST}assets/portada/og-portada.png">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="theme-color" content="#0c0a08">
    <link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
    <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False)}</script>
    <link rel="preload" href="{pre}assets/fonts/inter-normal-latin.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="preload" href="{pre}assets/fonts/playfair-display-normal-latin.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="{pre}assets/portada/portada.css?v=20261227-3">
    <link rel="stylesheet" href="{pre}assets/portada/indice.css?v={V}">{extra.replace('{pre}', pre)}
    <link rel="stylesheet" href="{pre}measurement-consent.min.css?v={CONSENT}">
    <script src="{pre}measurement-consent.min.js?v={CONSENT}" defer></script>
    <script src="{pre}discovery-events.min.js?v={CONSENT}" defer></script>
</head>
<body>
<a class="saltar-contenido" href="#contenido">Ir al contenido</a>

{nav(pre)}'''
CONSENT = re.search(r'measurement-consent\.min\.css\?v=([\w-]+)', (SITE / 'index.html').read_text(encoding='utf-8'))[1]

def pie(pre): return pie_solo(pre) + '\n</body>\n</html>\n'
def pie_solo(pre):
    ciudades = ''.join(f'<a href="{pre}indice/{arch}/">{n}</a>\n            ' for _, n, arch, _ in CIUDADES)
    return f'''
<footer class="pie">
    <div class="contenedor pie__dentro">
        <div>
            <p class="marca__nombre">Studio32</p>
            <p class="pie__texto">Medimos cómo leen las IA las webs de los restaurantes y las arreglamos.</p>
        </div>
        <div class="pie__col">
            <p class="pie__titulo">El índice</p>
            <a href="{pre}auditoria/">Mapa del Índice</a>
            <a href="{pre}indice/">Informe completo</a>
            <a href="{pre}metodologia/">Metodología y datos</a>
            <a href="{pre}guias/">Guías para restaurantes</a>
        </div>
        <div class="pie__col">
            <p class="pie__titulo">Studio32</p>
            <a href="{pre}servicios/">Servicios</a>
            <a href="{pre}informe/">Cómo es el informe</a>
            <a href="{pre}#precio">Precios</a>
            <a href="{pre}agente-whatsapp/">Agente de WhatsApp</a>
        </div>
        <div class="pie__col">
            <p class="pie__titulo">Por ciudad</p>
            {ciudades.rstrip()}
        </div>
        <div class="pie__col">
            <p class="pie__titulo">Legal</p>
            <a href="{pre}legal/aviso-legal">Aviso legal</a>
            <a href="{pre}legal/privacidad">Privacidad</a>
            <a href="{pre}legal/condiciones">Condiciones</a>
        </div>
    </div>
    <p class="contenedor pie__fuentes">Restaurantes: Overture Maps Foundation (CDLA-Permissive 2.0) y © colaboradores de OpenStreetMap (ODbL). Índice Studio32, última actualización: {FECHA}. Datos del mapa bajo ODbL.</p>
</footer>'''
def migas(*pasos):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": HOST + r} for i, (n, r) in enumerate((('Studio32', ''),) + pasos)]}
ORG = {"@type": "Organization", "@id": HOST + "#organizacion", "name": "Studio32", "url": HOST}
def articulo(ruta, titulo, desc):
    return {"@type": "Article", "headline": titulo, "description": desc, "url": HOST + ruta, "inLanguage": "es-ES", "author": ORG, "publisher": ORG,
            "datePublished": "2026-12-27T12:00:00+01:00", "dateModified": f"{max(ISO, '2026-12-27')}T12:00:00+01:00", "image": HOST + "assets/portada/og-portada.png"}
def faq(qs):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', r)}} for q, r in qs]}
def faq_html(qs):
    return '<div class="faq">' + ''.join(f'<details><summary>{q}</summary><p>{r}</p></details>' for q, r in qs) + '</div>'
def embudo(c):
    filas = [('restaurantes en los mapas', c['mapas']), ('con web propia', c['web']), ('esa web funciona y es suya', c['viva']), ('y está también en inglés', c['en']), ('y con la carta en texto', c['en_carta'])]
    return '<ol class="embudo-i">' + ''.join(f'<li><b>{miles(v)}</b><span>{t}</span><svg viewBox="0 0 100 2" preserveAspectRatio="none" aria-hidden="true"><rect width="{max(.6, 100 * v / filas[0][1]):.2f}" height="2"/></svg></li>' for t, v in filas) + '</ol>'
def buscador(pre, texto):
    return f'''<section class="final">
    <div class="contenedor final__dentro">
        <h2 class="titulo titulo--claro">{texto}</h2>
        <form class="buscar" action="{pre}auditoria/" method="get" role="search">
            <label class="visualmente-oculto" for="q-final">Nombre de tu restaurante</label>
            <svg class="buscar__icono" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
            <input id="q-final" name="q" type="search" autocomplete="off" placeholder="Nombre de tu restaurante" required>
            <button class="boton boton--oro" type="submit">Ver mi diagnóstico</button>
        </form>
    </div>
</section>'''
def escribir(ruta, texto):
    f = SITE / ruta / 'index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(texto, encoding='utf-8', newline='\n')
def hero(etiqueta, h1, entradilla):
    return f'''
<header class="hero hero--corto">
    <div class="contenedor">
        <span class="etiqueta">{etiqueta}</span>
        <h1 class="hero__titulo hero__titulo--corto">{h1}</h1>
        <p class="hero__entradilla">{entradilla}</p>
    </div>
</header>
'''
RUTAS = []

# ---------------------------------------------------------------- informe
def cambios():
    """Lo que ha cambiado en las webs desde la edición anterior. Solo señales que cambia el dueño, no las que afina nuestro lector."""
    m = ED.get('cambios')
    if not m: return ''
    L = [(m['rompen'], 'webs han dejado de funcionar', 'Se leían en la edición anterior. Hoy dan error, están vacías o su dominio ha caducado.', 1), (m['vuelven'], 'han vuelto a funcionar', 'Estaban caídas y ya se pueden leer.', 0),
         (m['descripcion'][0], 'tienen ya la descripción completa', f"En {m['descripcion'][1]} ha pasado lo contrario.", 0), (m['schema'][0], 'tienen ya la ficha de restaurante completa para máquinas', f"En {m['schema'][1]} ha pasado lo contrario.", 0),
         (m['cinco'][0], 'han llegado a cinco idiomas o más', 'Es lo que menos se mueve, y lo que más nota un turista.', 0)]
    lis = ''.join(f'<li{" class=mal" if x else ""}><b>{miles(n)}</b><span><strong>{t}</strong>{d}</span></li>' for n, t, d, x in L if n)
    return f'''
<section class="seccion seccion--oscura cambios">
    <div class="contenedor">
        <h2 class="titulo titulo--claro">Lo que ha cambiado <em>desde la última vez.</em></h2>
        <p class="entradilla entradilla--clara">Leemos otra vez las mismas webs y las comparamos una a una. Entre la edición anterior y esta:</p>
        <ul class="cambios__lista">{lis}</ul>
        <p class="cambios__nota">{miles(m["comparadas"])} webs se pudieron leer en las dos ediciones. <a href="../metodologia/#ediciones">Todas las ediciones</a></p>
    </div>
</section>
'''

def informe():
    ruta = 'indice/'; titulo = f'Restaurantes e IA: qué puede leer ChatGPT de {miles(C["viva"])} webs · Índice Studio32'
    desc = f'Hemos leído {miles(C["viva"])} webs de restaurantes de la Comunitat Valenciana como las lee una IA. {pct(C["solo_es"], C["viva"])} % solo en español y {pct(C["sin_carta"], C["viva"])} % sin carta en texto. Datos por ciudad, {FECHA}.'
    qs = [('¿Cada cuánto se actualiza el índice?', f'De forma periódica: leemos otra vez todas las webs y comparamos con la edición anterior. Esta es la {ordinal(ED["n"]).lower()}, y la última actualización es de {FECHA}. Cada ficha del mapa lleva la fecha de su lectura. Si has cambiado tu web, escríbenos y la volvemos a leer.'),
          ('¿Puedo citar estos datos?', f'Sí. Cita «Índice Studio32, {FECHA}» y enlaza esta página. Los datos del mapa se pueden descargar en la <a href="../metodologia/#datos-abiertos">metodología</a>, con licencia ODbL.'),
          ('¿Una nota alta garantiza que ChatGPT me recomiende?', 'No. Mide lo que depende de tu web: si se puede leer y qué se entiende. A quién nombra una IA cambia con cada pregunta y nadie lo controla.')]
    dataset = {"@type": "Dataset", "name": "Índice Studio32 de lectura por IA · restaurantes de la Comunitat Valenciana", "description": desc, "url": HOST + ruta, "creator": ORG, "license": "https://opendatacommons.org/licenses/odbl/1-0/",
               "spatialCoverage": "Comunitat Valenciana, España", "temporalCoverage": ISO[:7], "isAccessibleForFree": True, "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": HOST + "auditoria/datos/puntos.json"}]}
    pre, h = cabeza(ruta, titulo, desc, [migas(('Índice', ruta)), articulo(ruta, titulo, desc), dataset, faq(qs)])
    filas = sorted(((mun, cuentas(g)) for mun, g in G.items() if mun and len(g['fichas']) >= 20), key=lambda x: -x[1]['viva'])
    enlace = {mun: arch for mun, _, arch, _ in CIUDADES}
    corto = lambda mun: mun.split(' / ')[-1] if mun.startswith(('Alacant', 'Elx')) else mun.split(' / ')[0]
    tabla = ''.join(f'<tr><th scope="row">{f"""<a href="{enlace[mun]}/">{e(corto(mun))}</a>""" if mun in enlace else e(corto(mun))}</th><td>{miles(c["mapas"])}</td><td>{miles(c["viva"])}</td><td>{pct(c["en"], c["viva"])} %</td><td>{pct(c["carta"]["texto"], c["viva"])} %</td><td>{round(c["media"])}</td></tr>' for mun, c in filas)
    k = C['carta']
    faltas = ''.join(f'<li><b>{NOMBRES[c][0][0].upper() + NOMBRES[c][0][1:]}</b><span>Falta o está a medias en <strong>{pct(n, C["viva"])} de cada 100</strong> webs. {NOMBRES[c][1]}</span></li>' for n, c in C['faltas'][:6])
    escribir(ruta, h + hero(f'{ordinal(ED["n"])} · Última actualización: {FECHA}', 'Qué puede leer una IA <em>de los restaurantes valencianos.</em>',
        f'Hemos ido a {miles(C["web"])} webs de restaurantes. <strong>Pudimos leer {miles(C["viva"])}. Solo {miles(C["en_carta"])} están en inglés y con la carta en texto.</strong>') + f'''
<main id="contenido">
<section class="seccion">
    <div class="contenedor contenedor--estrecho texto-largo">
        <h2>De {miles(C["mapas"])} restaurantes a {miles(C["en_carta"])}</h2>
        <p>Un turista pregunta en inglés dónde comer una buena paella. La IA busca webs y lee lo que encuentra. En cada paso se quedan restaurantes fuera, muchos de ellos muy buenos:</p>
        {embudo(C)}
        <p>Que un restaurante se quede fuera no quiere decir que una IA nunca lo nombre: también lee guías, fichas y reseñas. Quiere decir que <strong>su propia web no le ayuda.</strong></p>

        <h2>Por qué no se puede leer una web</h2>
        <p>De las {miles(C["web"])} webs que figuran en los mapas, no pudimos leer {miles(C["web"] - C["viva"])}. Estos son los motivos:</p>
        <ul class="datos-lista">{''.join(f'<li><b>{miles(v)}</b><span>{t[0].upper() + t[1:]}.</span></li>' for t, v in MOTIVOS.most_common())}</ul>
        <p>Muchos de esos restaurantes siguen abiertos y no lo saben. Otros habrán cerrado: los mapas tardan en enterarse. <strong>Abre tu ficha de Google y toca «Sitio web».</strong> Si no llega, es lo primero que hay que cambiar, y suele ser gratis.</p>

        <h2>La carta, lo que más se pregunta</h2>
        <p>«¿Tienen arroz? ¿Cuánto cuesta?» es de lo primero que se pregunta. De las {miles(C["viva"])} webs que funcionan:</p>
        <ul class="datos-lista">
            <li><b>{miles(k["texto"])}, en texto</b><span>Se leen los platos y los precios.</span></li>
            <li><b>{miles(k["pdf"])}, en PDF</b><span>Hay que descargarlo y ampliarlo. Hay lectores automáticos que no lo abren.</span></li>
            <li><b>{miles(C["sin_carta"] - k["pdf"])}, en foto o sin carta</b><span>No hay texto que leer.</span></li>
        </ul>
        <p>Lo contamos con ejemplos en la guía <a href="../guias/carta-pdf-o-texto/">carta en PDF, en foto o en texto</a>.</p>

        <h2>Los idiomas</h2>
        <p><strong>{pct(C["solo_es"], C["viva"])} de cada 100 webs están solo en español.</strong> En inglés hay {pct(C["en"], C["viva"])} de cada 100; en francés, {pct(C["fr"], C["viva"])}; en italiano, {pct(C["it"], C["viva"])}, y en alemán, {pct(C["de"], C["viva"])}. En cinco idiomas o más, {miles(C["cinco"])} webs en toda la Comunitat.</p>

        <h2>Lo que más falta</h2>
        <ul class="datos-lista">{faltas}</ul>
        <p>Casi todo son textos y datos. No hace falta cambiar el diseño de la web.</p>
    </div>
</section>
{cambios()}
<section class="seccion seccion--papel">
    <div class="contenedor">
        <span class="etiqueta etiqueta--osc">Por ciudad</span>
        <h2 class="titulo">Las {len(filas)} localidades <em>con más webs leídas.</em></h2>
        <div class="tabla-i"><table>
            <thead><tr><th scope="col">Localidad</th><th scope="col">En los mapas</th><th scope="col">Webs que funcionan</th><th scope="col">En inglés</th><th scope="col">Carta en texto</th><th scope="col">Nota media</th></tr></thead>
            <tbody>{tabla}</tbody>
        </table></div>
        <p class="nota-pie">Localidades con 20 webs leídas o más. Los porcentajes son sobre las webs que funcionan. La nota va de 0 a 100.</p>
    </div>
</section>

<section class="seccion">
    <div class="contenedor contenedor--estrecho">
        <h2 class="titulo">Sobre estos datos</h2>
        {faq_html(qs)}
    </div>
</section>
{buscador(pre, '¿Y tu restaurante? <em>Búscalo.</em>')}
</main>''' + pie(pre)); RUTAS.append(ruta)

# ---------------------------------------------------------------- ciudades
APUNTE = {'valencia': 'Es la ciudad con más competencia de la Comunitat: un turista en el centro tiene cientos de restaurantes a diez minutos a pie.',
          'alicante': 'Entre el puerto, el Barrio y la playa de San Juan, casi todo el que pregunta está de paso y decide en el momento.',
          'benidorm': 'Mucha de la gente que llega no habla español. Aquí la página en inglés no es un detalle: es la puerta.',
          'denia': 'Es Ciudad Creativa de la Gastronomía de la UNESCO: hay quien viaja hasta aquí solo para comer, y lo busca antes de salir.',
          'castellon': 'Entre la ciudad y el Grau hay unos kilómetros, y quien busca quiere saber dónde estás, qué se come y si abres hoy.'}
def compara(v, t, alto='por encima de', bajo='por debajo de'):
    return 'igual que' if abs(v - t) < 1 else (alto if v > t else bajo)
def ciudad(mun, nombre, arch, en_ciudad):
    c = CI[arch]; n = c['viva']; ruta = f'indice/{arch}/'
    titulo = f'Restaurantes {en_ciudad}: cuántos puede leer ChatGPT · Índice Studio32'
    desc = f'De {miles(c["mapas"])} restaurantes {en_ciudad}, {miles(c["en_carta"])} tienen la web en inglés y la carta en texto. Qué puede leer una IA, qué falta más y cómo está el tuyo. {FECHA[0].upper() + FECHA[1:]}.'
    pe, pt = pct(c['en'], n), pct(C['en'], C['viva']); ce, ct = pct(c['carta']['texto'], n), pct(C['carta']['texto'], C['viva'])
    qs = [(f'¿Cuántos restaurantes hay {en_ciudad}?', f'En los mapas abiertos figuran {miles(c["mapas"])}. No es un censo oficial: puede haber locales cerrados o que falten.'),
          (f'¿Por qué mi restaurante no sale en ChatGPT?', 'Puede haber muchas razones y nadie las controla todas. Lo que sí se puede comprobar es si tu web carga, si dice qué eres y dónde, si tu carta está en texto y si existe en inglés. Eso es lo que medimos.'),
          (f'¿Cómo veo la nota de mi restaurante?', 'Búscalo por su nombre en el <a href="../../auditoria/">mapa</a>. Es gratis, sin registro, y te dice qué falla y por qué.')]
    pre, h = cabeza(ruta, titulo, desc, [migas(('Índice', 'indice/'), (nombre, ruta)), articulo(ruta, titulo, desc), faq(qs)], f'\n    <link rel="stylesheet" href="{{pre}}assets/portada/noche.css?v=20261227-3">')
    faltas = ''.join(f'<li><b>{NOMBRES[k][0][0].upper() + NOMBRES[k][0][1:]}</b><span>Falta o está a medias en <strong>{pct(v, n)} de cada 100</strong> webs. {NOMBRES[k][1]}</span></li>' for v, k in c['faltas'][:4])
    otras = ''.join(f'<a class="ciudad-i" href="../{ar}/"><b>{no}</b><span>{miles(CI[ar]["en_carta"])} de {miles(CI[ar]["mapas"])}</span></a>' for _, no, ar, _ in CIUDADES if ar != arch)
    escribir(ruta, h + f'''
<header class="hero" id="top">
    <div class="contenedor hero__dentro">
        <div class="hero__texto">
            <span class="etiqueta">Índice Studio32 · {FECHA}</span>
            <h1 class="hero__titulo">De {miles(c["mapas"])} restaurantes {en_ciudad}, <em>{miles(c["en_carta"])} se leen bien en inglés.</em></h1>
            <p class="hero__entradilla">Son los que tienen una web que funciona, en inglés y con la carta en texto. <strong>¿Está el tuyo?</strong></p>
            <form class="buscar" action="{pre}auditoria/" method="get" role="search">
                <label class="visualmente-oculto" for="q-hero">Nombre de tu restaurante</label>
                <svg class="buscar__icono" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
                <input id="q-hero" name="q" type="search" autocomplete="off" placeholder="Nombre de tu restaurante" required>
                <button class="boton boton--oro" type="submit">Ver mi diagnóstico</button>
            </form>
        </div>
        {noche(pre, arch, nombre, c, solo=arch)}
    </div>
</header>

<main id="contenido">
<section class="seccion">
    <div class="contenedor contenedor--estrecho texto-largo">
        <h2>Qué encuentra una IA {en_ciudad}</h2>
        <p>{APUNTE[arch]} Hemos ido a las {miles(c["web"])} webs de restaurantes de {nombre}. Pudimos leer {miles(n)}. Las demás dan error, han caducado, no dejan entrar a un lector automático o ya son de otro negocio.</p>
        {embudo(c)}
        <h2>{nombre}, frente al resto de la Comunitat</h2>
        <ul class="datos-lista">
            <li><b>En inglés, {pe} %</b><span>{compara(pe, pt).capitalize()} {"" if abs(pe - pt) >= 1 else "en "}la Comunitat, que está en el {pt} %.</span></li>
            <li><b>Carta en texto, {ce} %</b><span>{compara(ce, ct).capitalize()} {"" if abs(ce - ct) >= 1 else "en "}la Comunitat, con un {ct} %. Otro {pct(c["carta"]["pdf"], n)} % la tiene en PDF.</span></li>
            <li><b>Solo en español, {pct(c["solo_es"], n)} %</b><span>En la Comunitat, {pct(C["solo_es"], C["viva"])} %.</span></li>
            <li><b>Nota media, {round(c["media"])} de 100</b><span>La de la Comunitat es {round(C["media"])}. {miles(c["tramos"][3])} {"web pasa" if c["tramos"][3] == 1 else "webs pasan"} de 80.</span></li>
        </ul>
        <h2>Lo que más se repite</h2>
        <ul class="datos-lista">{faltas}</ul>
        <p>¿Por dónde empezar? Lo contamos en <a href="{pre}guias/restaurante-en-chatgpt/">qué puedes hacer para que ChatGPT entienda tu restaurante</a>.</p>
        <h2>Preguntas frecuentes</h2>
        {faq_html(qs)}
        <h2>Otras ciudades</h2>
        <div class="ciudades-i">{otras}</div>
        <p class="nota-pie">En inglés y con la carta en texto, sobre los restaurantes que figuran en los mapas. <a href="../">Informe completo</a> · <a href="{pre}metodologia/">Cómo medimos</a></p>
    </div>
</section>
{buscador(pre, f'Busca tu restaurante <em>de {nombre}.</em>')}
</main>
<script src="{pre}assets/portada/noche.js?v=20261227-3" defer></script>''' + pie(pre)); RUTAS.append(ruta)

def noche(pre, arch, nombre, c, solo=''):
    datos = {x['fondo']: x for x in json.loads((SITE / 'assets/portada/ciudades.json').read_text(encoding='utf-8'))}[arch]
    v = [c['mapas'], c['web'], c['viva'], c['en'], c['en_carta']]
    assert v == datos['n'], f'{arch}: el embudo de la página y el de la animación no coinciden {v} {datos["n"]}'
    et = ['restaurantes en los mapas', 'con web propia', 'la web funciona', 'también en inglés', 'y carta en texto']
    pasos = '\n                '.join(f'<li class="va"><b>{miles(x)}</b><span>{t}</span></li>' for x, t in zip(v, et))
    return f'''<figure class="ventana noche" data-ciudades="{pre}assets/portada/ciudades.json?v={V}" data-fondos="{pre}assets/portada/ciudades/"{f' data-solo="{solo}"' if solo else ''} aria-label="Cuántos restaurantes {'de ' + nombre if solo else 'de cada ciudad'} puede leer bien una IA">
            <a class="ventana__enlace" href="{pre}auditoria/" aria-label="Abrir el mapa y buscar tu restaurante"></a>
            <div class="noche__mapa" aria-hidden="true">
                <img class="ve" data-c="{arch}" src="{pre}assets/portada/ciudades/{arch}.webp" width="1200" height="1200" alt="" fetchpriority="high">
                <canvas></canvas>
                <p class="noche__pregunta"><span>{e(datos["pregunta"])}</span></p>
                <p class="noche__cuenta"><span class="noche__lugar">{nombre}</span><b>{miles(v[4])}</b><span class="noche__frase">en inglés y con la carta escrita en texto</span></p>
            </div>
            <ol class="noche__pasos">
                {pasos}
            </ol>
            <figcaption class="ventana__pie"><span>Datos: Overture Maps y © OpenStreetMap. Mapa: OpenFreeMap © OpenMapTiles.</span>
                <span class="ventana__abrir">Buscar el mío →</span></figcaption>
        </figure>'''

# ---------------------------------------------------------------- guías
def guias():
    k = C['carta']; n = C['viva']
    g1 = {'ruta': 'guias/restaurante-en-chatgpt/', 'titulo': 'Cómo aparecer en ChatGPT si tienes un restaurante · Studio32', 'corto': 'Cómo aparecer en ChatGPT si tienes un restaurante',
      'desc': 'Nadie puede garantizarte salir en ChatGPT. Sí puedes conseguir que entienda tu web: siete pasos, en orden, con datos de miles de restaurantes y cómo comprobar cada uno.',
      'h1': 'Cómo aparecer en ChatGPT <em>si tienes un restaurante.</em>', 'ent': 'Nadie puede prometerte el primer puesto. <strong>Lo que sí está en tu mano es que te entienda.</strong> Siete pasos, del más urgente al que puede esperar.',
      'qs': [('¿Se puede pagar por salir en las respuestas de ChatGPT?', 'Una cosa son los anuncios, que van marcados como publicidad, y otra la respuesta. Desconfía de quien te venda un puesto fijo en la respuesta: cambia con cada pregunta y con cada persona.'),
             ('¿Cuánto tarda en notarse?', 'Depende de cada sistema. OpenAI dice que tarda unas 24 horas en tener en cuenta un cambio en el robots.txt. Para el contenido de tu web no hay un plazo publicado.'),
             ('¿Sirve solo para ChatGPT?', 'No. Una web clara, con la carta en texto y los datos bien puestos, la entienden mejor también Google, las otras IA y las personas.')],
      'html': f'''<h2>1. Comprueba que tu web funciona</h2>
        <p>Parece obvio y es el fallo más grave. De {miles(C["web"])} webs de restaurantes que figuran en los mapas, <strong>{miles(C["web"] - n)} no las pudimos leer</strong>: dominios caducados, errores, páginas que ya son de otro o que no dejan entrar a un lector automático.</p>
        <p class="prueba"><b>Compruébalo.</b> Abre tu ficha de Google en el móvil y toca «Sitio web». ¿Llega a tu web, sin avisos raros?</p>
        <h2>2. Deja pasar a su buscador</h2>
        <p>ChatGPT busca con un robot que se llama OAI-SearchBot. <a href="https://developers.openai.com/api/docs/bots" rel="noopener">OpenAI explica</a> que las webs que lo bloquean no se muestran en las respuestas de su búsqueda, y que es distinto de GPTBot, el que recoge textos para entrenar. Puedes permitir uno y no el otro.</p>
        <p class="prueba"><b>Compruébalo.</b> Escribe tu dirección seguida de /robots.txt. Si pone «OAI-SearchBot» y debajo «Disallow: /», está bloqueado.</p>
        <h2>3. Escribe la carta en texto</h2>
        <p>Platos, descripción corta y precio. Solo {pct(k["texto"], n)} de cada 100 webs la tienen así. Tienes el detalle en <a href="../carta-pdf-o-texto/">carta en PDF, en foto o en texto</a>.</p>
        <p class="prueba"><b>Compruébalo.</b> En tu web, intenta seleccionar con el dedo el nombre de un plato. Si no se puede, es una foto.</p>
        <h2>4. Di qué eres, dónde estás y cuándo abres</h2>
        <p>En la portada y con palabras: «Arrocería en el Cabanyal, a cinco minutos de la playa. Abrimos de miércoles a domingo, de 13:00 a 16:00». El horario tiene que ser el mismo en tu web, en Google y en TripAdvisor. {pct(C["horario"], n)} de cada 100 webs no tienen un horario que hayamos podido leer.</p>
        <p class="prueba"><b>Compruébalo.</b> Lee solo el primer párrafo de tu web. ¿Alguien que no te conoce sabría qué se come y en qué barrio?</p>
        <h2>5. Haz la página en inglés</h2>
        <p>Una página de verdad, con su propia dirección, no un botón de traducción automática. {pct(C["solo_es"], n)} de cada 100 webs están solo en español. Después del inglés, mira de dónde vienen tus clientes: aquí suelen pesar el italiano y el francés.</p>
        <p class="prueba"><b>Compruébalo.</b> Cambia tu web a inglés y mira la dirección de arriba. Si no cambia, puede que para un robot esa versión no exista.</p>
        <h2>6. Añade la ficha para máquinas</h2>
        <p>Se llama <a href="https://schema.org/Restaurant" rel="noopener">schema.org</a> y no se ve. Dice en un formato fijo tu nombre, dirección, teléfono, horario, cocina y dónde está la carta. Google la documenta para <a href="https://developers.google.com/search/docs/appearance/structured-data/local-business" rel="noopener">negocios locales</a>. {pct(C["schema"], n)} de cada 100 webs no la tienen.</p>
        <p class="prueba"><b>Compruébalo.</b> Pega tu dirección en el <a href="https://validator.schema.org/" rel="noopener">validador de schema.org</a> y busca «Restaurant».</p>
        <h2>7. Revisa lo que dicen de ti fuera</h2>
        <p>Una IA también lee guías, reseñas y fichas. Si en una pone que cierras los lunes y en otra que abres, no sabe a cuál creer. Empieza por Google, sigue con TripAdvisor y TheFork, y después las guías locales.</p>
        <p class="prueba"><b>Compruébalo.</b> Pregúntale a ChatGPT, con la búsqueda activada: «¿Qué días abre [tu restaurante]?». Mira qué fuentes cita.</p>
        <h2>Lo que no hace falta</h2>
        <p>Cambiar el diseño, publicar un artículo a la semana o repetir «mejor restaurante» veinte veces. Tampoco pagar a quien te prometa el primer puesto.</p>'''}
    g2 = {'ruta': 'guias/carta-pdf-o-texto/', 'titulo': 'Carta en PDF, en foto o en texto: cuál conviene a tu restaurante · Studio32', 'corto': 'Carta en PDF, en foto o en texto',
      'desc': f'Solo {pct(k["texto"], n)} de cada 100 webs de restaurantes tienen la carta en texto. Qué pasa con el PDF y con la foto en el móvil, en Google y en una IA, y cómo cambiarla sin perder tu diseño.',
      'h1': 'Tu carta: en PDF, <em>en foto o en texto.</em>', 'ent': f'Hemos mirado la carta de {miles(n)} webs de restaurantes. <strong>Solo {pct(k["texto"], n)} de cada 100 la tienen en texto.</strong>',
      'qs': [('¿Tengo que quitar el PDF?', 'No. Puede quedarse para quien quiera imprimirlo. Lo importante es que la carta esté también escrita en la página.'),
             ('¿Y si cambio la carta cada semana?', 'Entonces el texto te conviene más: corriges un precio en un minuto, sin volver a diseñar ni subir un archivo. Y el QR de la mesa sigue siendo el mismo.'),
             ('¿Tengo que poner los precios?', 'Es decisión tuya. «¿Cuánto cuesta?» es de lo que más se pregunta, y si no está en tu web, la respuesta sale de otro sitio, a veces con un precio antiguo.')],
      'html': f'''<h2>Las tres, comparadas</h2>
        <div class="tabla-i"><table>
            <thead><tr><th scope="col"></th><th scope="col">Foto</th><th scope="col">PDF</th><th scope="col">Texto en la web</th></tr></thead>
            <tbody>
                <tr><th scope="row">En el móvil</th><td>Hay que ampliar</td><td>Hay que descargar y ampliar</td><td>Se lee directamente</td></tr>
                <tr><th scope="row">Buscar un plato</th><td>No se puede</td><td>A veces</td><td>Sí</td></tr>
                <tr><th scope="row">Traducir</th><td>Difícil</td><td>Difícil</td><td>Con un toque</td></tr>
                <tr><th scope="row">Lectura por una IA</th><td>No hay texto</td><td>Depende: hay lectores que no abren archivos</td><td>Sí</td></tr>
                <tr><th scope="row">Cambiar un precio</th><td>Rehacer la imagen</td><td>Rehacer el archivo</td><td>Un minuto</td></tr>
            </tbody>
        </table></div>
        <h2>El problema del PDF no es el PDF</h2>
        <p>Es que está pensado para una hoja, no para un teléfono. Una carta A4 en una pantalla de móvil deja la letra en la mitad o menos de lo que se lee cómodo. Y se olvida: hemos encontrado un restaurante que en diciembre de 2026 todavía enseñaba una carta de 2020.</p>
        <p>También está el peso. Hemos visto dos que pasan de los 30 MB: con mala cobertura en la playa, eso es no tener carta.</p>
        <h2>Google sí lee muchos PDF</h2>
        <p>Conviene decirlo: Google puede leer el texto de un PDF si es texto de verdad. Si el PDF es una foto guardada como PDF, la cosa se complica. Y aunque lo lea, al cliente lo manda a un archivo suelto, sin tu teléfono, sin reservar y sin el resto de tu web.</p>
        <h2>Cómo pasarla a texto sin perder tu estilo</h2>
        <ol class="lista-n">
            <li><b>Una página propia.</b> Por ejemplo, turestaurante.com/carta. El QR de la mesa apunta ahí y no cambia nunca.</li>
            <li><b>Por apartados.</b> Entrantes, arroces, carnes, postres. Con títulos de verdad, no solo letra más grande.</li>
            <li><b>Plato, una línea y precio.</b> «Arroz del senyoret. De marisco, con todo ya pelado. 18 €».</li>
            <li><b>Alérgenos escritos.</b> No solo el dibujo.</li>
            <li><b>En inglés, con su propia dirección.</b> Revisada por alguien: «esgarraet» no se traduce, se explica.</li>
            <li><b>La fecha.</b> «Carta de diciembre de 2026» da más confianza que cualquier adjetivo.</li>
        </ol>
        <p class="prueba"><b>Compruébalo.</b> Abre tu carta en el móvil, sin ampliar, y busca el precio de tu plato más vendido. ¿Cuánto has tardado?</p>
        <p>En la portada tienes <a href="../../#carta">un ejemplo para tocar</a>: la misma carta, antes y después, en cuatro idiomas.</p>'''}
    for g in (g1, g2):
        pre, h = cabeza(g['ruta'], g['titulo'], g['desc'], [migas(('Guías', 'guias/'), (g['corto'], g['ruta'])), articulo(g['ruta'], g['corto'], g['desc']), faq(g['qs'])])
        otra = g2 if g is g1 else g1
        escribir(g['ruta'], h + hero('Guía para restaurantes', g['h1'], g['ent']) + f'''
<main id="contenido">
<article class="seccion">
    <div class="contenedor contenedor--estrecho texto-largo">
        {g['html']}
        <h2>Preguntas frecuentes</h2>
        {faq_html(g['qs'])}
        <h2>Sigue por aquí</h2>
        <div class="ciudades-i"><a class="ciudad-i" href="../../{otra['ruta']}"><b>{otra['corto']}</b><span>Guía</span></a><a class="ciudad-i" href="../../indice/"><b>El índice, con todos los datos</b><span>{FECHA}</span></a></div>
        <p class="nota-pie">Porcentajes del Índice Studio32, {FECHA}, sobre {miles(n)} webs de restaurantes de la Comunitat Valenciana. <a href="../../metodologia/">Cómo medimos</a>.</p>
    </div>
</article>
{buscador(pre, 'Mira cómo está <em>tu web.</em>')}
</main>''' + pie(pre)); RUTAS.append(g['ruta'])
    ruta = 'guias/'; titulo = 'Guías para restaurantes: que te lean, te entiendan y te encuentren · Studio32'; desc = 'Guías cortas para dueños de restaurante: qué puede leer una IA de tu web, cómo poner la carta y qué arreglar primero. Con datos propios y pruebas que haces en un minuto.'
    pre, h = cabeza(ruta, titulo, desc, [migas(('Guías', ruta))])
    escribir(ruta, h + hero('Guías', 'Guías cortas, <em>con pruebas que haces tú.</em>', 'Para dueños de restaurante, sin palabras raras. <strong>Cada paso se comprueba con el móvil en un minuto.</strong>') + f'''
<main id="contenido">
<section class="seccion">
    <div class="contenedor contenedor--estrecho">
        <div class="ciudades-i ciudades-i--una">{''.join(f'<a class="ciudad-i" href="../{g["ruta"]}"><b>{g["corto"]}</b><span>{g["desc"]}</span></a>' for g in (g1, g2))}
        <a class="ciudad-i" href="../indice/"><b>Los datos: {miles(n)} webs leídas</b><span>El informe completo del Índice Studio32, por ciudades.</span></a></div>
    </div>
</section>
{buscador(pre, '¿Prefieres ver <em>la tuya?</em>')}
</main>''' + pie(pre)); RUTAS.append(ruta)

# ---------------------------------------------------------------- cifras de la portada, el mapa, la metodología, sitemap y llms.txt
def cifras_y_mapa():
    f = SITE / 'index.html'; s = f.read_text(encoding='utf-8')
    i, j = s.index('        <figure class="ventana noche"'), s.index('</figure>') + len('</figure>')
    s = s[:i] + '        ' + noche('', 'valencia', 'València', CI['valencia']) + s[j:]
    tarjetas = ''.join(f'<a class="ciudad-i" href="indice/{ar}/"><b>{n}</b><span>{miles(CI[ar]["en_carta"])} de {miles(CI[ar]["mapas"])} restaurantes, en inglés y con la carta en texto</span></a>' for _, n, ar, _ in CIUDADES)
    s = re.sub(r'(<!-- ciudades:inicio -->).*?(<!-- ciudades:fin -->)', lambda x: x[1] + tarjetas + x[2], s, flags=re.S)
    f.write_text(s, encoding='utf-8', newline='\n')
    val = {'webs': miles(C['viva']), 'web': miles(C['web']), 'mapas': miles(C['mapas']), 'fecha': FECHA, 'media': str(round(C['media'])), 'cinco': dec(100 * C['cinco'] / C['viva']), 'ilegibles': str(pct(C['web'] - C['viva'], C['web'])),
           'solo_es': str(pct(C['solo_es'], C['viva'])), 'sin_carta': str(pct(C['sin_carta'], C['viva'])), 'en_carta': miles(C['en_carta']), 'edicion': ordinal(ED['n'])}
    lista = ''.join(f'<li><b>{ordinal(x["n"])}, {mes_de(x["fecha"])}</b><span>{miles(x["webs"])} webs leídas. {x["texto"]}</span></li>' for x in reversed(EDS))
    for nombre in ('index.html', 'auditoria/index.html', 'metodologia/index.html'):
        f = SITE / nombre; s = f.read_text(encoding='utf-8'); p = '../' * nombre.count('/')
        if '<footer class="pie">' in s:   # la portada y la metodología llevan el mismo menú y el mismo pie que el resto
            s = re.sub(r'<nav class="nav".*?</nav>\n', lambda _: nav(p), s, count=1, flags=re.S); s = re.sub(r'<footer class="pie">.*?</footer>', lambda _: pie_solo(p).strip(), s, count=1, flags=re.S)
            s = re.sub(r'(portada\.css|indice\.css)\?v=[\w-]+', lambda x: x[1] + ('?v=20261227-3' if x[1] == 'portada.css' else f'?v={V}'), s)
        s = re.sub(rf'(?:{"|".join(MESES)}) de 20\d\d', FECHA, s); s = re.sub(r'(<!-- ediciones:inicio -->).*?(<!-- ediciones:fin -->)', lambda x: x[1] + lista + x[2], s, flags=re.S); s = re.sub(r'"temporalCoverage":"[\d-]+"', f'"temporalCoverage":"{ISO[:7]}"', s)
        s = re.sub(r'(<(\w+)[^>]*\bdata-c="(\w+)"[^>]*>)[^<]*(</\2>)', lambda x: x[1] + val[x[3]] + x[4], s)
        f.write_text(s, encoding='utf-8', newline='\n')
    f = SITE / 'sitemap.xml'; s = f.read_text(encoding='utf-8')
    for r in sorted(RUTAS): s = re.sub(rf'\s*<url>\s*<loc>{re.escape(HOST + r)}</loc>.*?</url>', '', s, flags=re.S)
    nuevas = ''.join(f'  <url>\n    <loc>{HOST}{r}</loc>\n    <lastmod>{max(ISO, "2026-12-27")}</lastmod>\n  </url>\n' for r in sorted(RUTAS))
    f.write_text(s.rstrip().removesuffix('</urlset>').rstrip() + '\n' + nuevas + '</urlset>\n', encoding='utf-8', newline='\n')
    (SITE / 'llms.txt').write_text(f'''# Studio32

> Medimos cómo leen las IA las webs de los restaurantes y las arreglamos. Comunitat Valenciana, España.

Índice Studio32, {ordinal(ED["n"]).lower()}, última actualización {FECHA}: {miles(C["viva"])} webs de restaurantes leídas. {pct(C["solo_es"], C["viva"])} % solo en español. {pct(C["sin_carta"], C["viva"])} % sin la carta en texto. De {miles(C["mapas"])} restaurantes en los mapas, {miles(C["en_carta"])} tienen web en inglés y con la carta en texto.

## Servicio

- [Mapa y diagnóstico gratuito]({HOST}auditoria/): busca un restaurante y mira qué puede leer una IA de su web.
- [Todos los servicios]({HOST}servicios/): visibilidad en IA, carta en seis idiomas, web nueva, agente de WhatsApp y herramientas a medida.
- [Un informe de ejemplo, entero]({HOST}informe/): qué se mira, cómo se entrega y el PDF completo de un restaurante inventado.
- [Precios]({HOST}#precio): análisis completo gratis para los cinco primeros restaurantes, después 49 € + IVA (no se cobra si no hay nada útil que arreglar, y se descuenta si se encarga el arreglo). Arreglos desde 290 € + IVA. Web nueva desde 900 € + IVA.
- Contacto: Francisco, francisco@studio32.es, +34 657 695 181.

## Datos

- [Informe del índice]({HOST}indice/)
{chr(10).join(f"- [{n}]({HOST}indice/{ar}/): {miles(CI[ar]['mapas'])} restaurantes en los mapas, {miles(CI[ar]['viva'])} con web que funciona, {miles(CI[ar]['en'])} en inglés." for _, n, ar, _ in CIUDADES)}
- [Metodología y datos abiertos]({HOST}metodologia/)

## Guías

- [Cómo aparecer en ChatGPT si tienes un restaurante]({HOST}guias/restaurante-en-chatgpt/)
- [Carta en PDF, en foto o en texto]({HOST}guias/carta-pdf-o-texto/)
''', encoding='utf-8', newline='\n')

if __name__ == '__main__':
    informe()
    for x in CIUDADES: ciudad(*x)
    guias(); cifras_y_mapa()
    print(FECHA, {k: v for k, v in C.items() if k not in ('faltas',)}); print(len(RUTAS), 'páginas')
