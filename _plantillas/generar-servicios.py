"""site/informe/ (cómo se hace y cómo es el análisis) y site/servicios/ (todo lo que hacemos, con una prueba de cada cosa).
    python _plantillas/generar-servicios.py
La lectura del restaurante inventado sale de site/informe/datos.json, que escribe el lector de verdad (Visibilidad-IA/herramientas/ejemplo_entero.sh).
Aquí no se escribe ninguna nota a mano, y cada respuesta marcada se comprueba: si no está en el texto, el generador se para."""
import html, importlib.util, json, re
from pathlib import Path
A = Path(__file__).resolve().parent; sp = importlib.util.spec_from_file_location('indice', A / 'generar-indice.py'); I = importlib.util.module_from_spec(sp); sp.loader.exec_module(I)
SITE, HOST, e = I.SITE, I.HOST, html.escape; D = json.loads((SITE / 'informe' / 'datos.json').read_text(encoding='utf-8')); HOY, ARR = D['hoy'], D['arreglada']; VS='20261227-3'
WA = lambda t: 'https://wa.me/34657695181?text=' + __import__('urllib.parse').parse.quote(t)
CSS = f'\n    <link rel="stylesheet" href="{{pre}}assets/portada/sistema.css?v={VS}">'
# (pregunta, idioma, {versión: (página, trozo exacto que la contesta)})
PREG = [('¿Abre los lunes?', 'es', {'arreglada': ('/', 'Lunes y martes Cerrado')}), ('¿Cuánto cuesta la paella valenciana?', 'es', {'arreglada': ('/carta/', 'Paella valenciana 16,00 €')}),
        ('Is there a terrace?', 'en', {'arreglada': ('/en/', 'Yes, with sea views. You can ask for it when you book.')}), ('¿Se puede ir con niños?', 'es', {'arreglada': ('/', 'Sí. Hay tronas y medias raciones.')}),
        ('Gibt es vegetarische Gerichte?', 'de', {'arreglada': ('/de/', 'Ja. Die Gemüse-Paella enthält Artischocke, Bohnen, Paprika und Tomate, auch die Brühe ist aus Gemüse.')}),
        ('¿Dónde está?', 'es', {'hoy': ('/contacto.html', "Passeig de l'Exemple, 1 46011 València"), 'arreglada': ('/', "Passeig de l'Exemple, 1 46011 València")})]

def lectura(v, paginas, idioma={}):
    out = ''
    for x in D[v]['lee']:
        if x['url'] not in paginas: continue
        t = e(x['texto'], quote=False)
        for n, (_, _, r) in enumerate(PREG):
            if v in r and r[v][0] == x['url']:
                trozo = e(r[v][1], quote=False); assert trozo in t, (v, r[v]); t = t.replace(trozo, f'<mark data-q="{n}">{trozo}</mark>', 1)
        la = next((l for l in ('en', 'it', 'fr', 'de', 'nl') if x['url'].startswith(f'/{l}/')), 'es')
        out += f'<p class="robot__url">la-muestra.example{x["url"]}</p><p class="robot__texto"{"" if la == "es" else f""" lang="{la}" """}>{t}</p>'
    return out

def informe():
    ruta = 'informe/'; nh, na = HOY['nota'], ARR['nota']; ids = [c['id'] for b in ARR['bloques'] for c in b['checks']]
    titulo = 'Cómo es el análisis de tu restaurante, con un ejemplo entero · Studio32'
    desc = f'La misma web de restaurante, vista por una persona y leída por un robot, antes y después de arreglarla: de {nh} a {na} puntos. Con el informe completo para descargar.'
    qs = [('¿La Muestra existe?', 'No. Es un restaurante inventado para poder enseñarlo todo sin señalar a nadie. Las notas sí son de verdad: las ha puesto el mismo lector que usamos con las webs del índice.'),
          ('¿Una nota alta garantiza que ChatGPT me recomiende?', 'No, y nadie puede garantizarlo. Mide si una IA puede entrar en tu web y qué entiende. Es la parte que depende de ti.'),
          ('¿Tengo que cambiar el diseño de mi web?', 'Casi nunca. En el ejemplo, las dos webs se ven igual. Cambia lo que está escrito y cómo está escrito.'),
          ('¿Qué necesitáis de mí?', 'Para el análisis, solo la dirección de tu web. Para el arreglo, que nos confirmes los datos: horario, carta con precios y alérgenos.'),
          ('¿Puedo dárselo a quien me lleva la web?', 'Sí. Lleva un anexo técnico pensado para esa persona. El informe es tuyo.'),
          ('¿Y si lo pago y no me sirve?', 'Si no encontramos nada útil que arreglar, no se cobra, y si ya lo habías pagado te lo devolvemos. Y si después nos encargas el arreglo, te descontamos los 49 €.')]
    pre, h = I.cabeza(ruta, titulo, desc, [I.migas(('El informe', ruta)), I.articulo(ruta, titulo, desc), I.faq(qs)], CSS)
    eh = {c['id']: c for b in HOY['bloques'] for c in b['checks']}; filas = ''; SIN = {'velocidad', 'https', 'web_viva'}   # las dos webs están en nuestro servidor: eso no se compara
    P = {'ok': ('bien', 'Bien'), 'aviso': ('medio', 'A medias'), 'mal': ('mal', 'Mal'), None: ('na', 'No aplica')}
    for bh, ba in zip(HOY['bloques'], ARR['bloques']):
        c = ''.join((lambda x, y: f'<li><b>{e(y["titulo"])}</b><span><i class="p p--{P[x.get("estado")][0]}"></i>{P[x.get("estado")][1]}</span><span><i class="p p--{P[y["estado"]][0]}"></i>{P[y["estado"]][1]}</span></li>')(eh.get(y['id'], {}), y) for y in ba['checks'] if y['id'] not in SIN)
        filas += f'<section class="bloque-c"><h3>{e(ba["titulo"])}</h3><p class="bloque-c__n"><span>{round(bh["puntos"])}</span> → <b>{round(ba["puntos"])}</b></p><ul><li class="bloque-c__cab"><i></i><i>Antes</i><i>Después</i></li>{c}</ul></section>'
    n_checks = len(ids); botones = ''.join(f'<button type="button" data-q="{n}" lang="{l}">{e(q)}</button>' for n, (q, l, _) in enumerate(PREG))
    pags = len(list((SITE / 'informe' / 'paginas').glob('*.webp'))); pdf = 'analisis-de-ejemplo-studio32.pdf'; nombres = ['La nota y lo que te cuesta', 'Cada fallo, con su arreglo', 'Lo que lee el robot', 'Fuera de tu web y el plan', 'Anexo para quien te lleva la web']
    assert pags == len(nombres), pags
    hojas = ''.join(f'<li><a href="{pdf}" target="_blank" rel="noopener"><img src="paginas/{i}.webp" width="1075" height="1520" loading="lazy" alt="Página {i} del análisis de ejemplo: {n.lower()}"></a><span>{n}</span></li>' for i, n in enumerate(nombres, 1))
    I.escribir(ruta, h + f'''
<header class="hero hero--corto hero--sis">
    <div class="contenedor">
        <h1 class="hero__titulo hero__titulo--corto">Tú ves una paella. <em>El robot lee «Inicio».</em></h1>
        <p class="hero__entradilla">Esta es la web de un restaurante inventado. Cambia entre la de siempre y la arreglada: <strong>por fuera son iguales. Por dentro, de {nh} a {na} puntos.</strong></p>
    </div>
</header>

<main id="contenido">
<section class="sis" data-v="hoy">
    <div class="contenedor">
        <div class="sis__barra">
            <div class="sis__cambio" role="group" aria-label="Versión de la web"><button type="button" data-ver="hoy" aria-pressed="true">Su web de siempre</button><button type="button" data-ver="arreglada" aria-pressed="false">Arreglada</button></div>
            <p class="sis__nota" aria-live="polite"><b data-nota data-hoy="{nh}" data-arreglada="{na}">{nh}</b><span>de 100, con el lector del índice</span></p>
        </div>
        <div class="sis__par">
            <figure class="movil"><figcaption>Lo que ve una persona</figcaption>
                <div class="movil__caja"><iframe src="../ejemplo/hoy/" title="Web de ejemplo de La Muestra, restaurante inventado" loading="lazy" data-marco></iframe></div></figure>
            <div class="robot"><p class="robot__cab">Lo que lee un robot</p>
                <div class="robot__hoja" tabindex="0" data-hoja>
                    <div class="solo-hoy">{lectura('hoy', ('/', '/contacto.html'))}<p class="robot__url">la-muestra.example/docs/carta_2023_DEF_ok.pdf</p><p class="robot__nada">Un PDF escaneado. No hay texto que leer.</p><p class="robot__nada">No hay más páginas. {HOY['palabras']} palabras en total.</p></div>
                    <div class="solo-arreglada">{lectura('arreglada', ('/', '/carta/', '/en/', '/de/'))}<p class="robot__nada">Y {ARR['paginas'] - 4} páginas más, con la carta en cada idioma. {I.miles(ARR['palabras'])} palabras en total.</p></div>
                </div>
                <div class="robot__preguntas"><p>Pregunta lo que preguntaría un cliente:</p><div>{botones}</div><p class="robot__resp" data-resp aria-live="polite"></p></div>
            </div>
        </div>
        <p class="sis__pie">No contesta una IA: buscamos la respuesta en el texto exacto que ha leído el lector. Si no está escrita, no aparece.</p>
    </div>
</section>

<section class="seccion">
    <div class="contenedor">
        <h2 class="titulo">Las {n_checks} cosas <em>que miramos en tu web.</em></h2>
        <p class="entradilla entradilla--osc">En la web de siempre y en la arreglada. Queda un rojo, y es de verdad: La Muestra no enlaza a Google ni a TripAdvisor porque no existe.</p>
        <div class="bloques-c">{filas}</div>
        <p class="nota-pie">Faltan en la tabla la velocidad, la conexión segura y que la web responda: las dos están en nuestro servidor y no sería una comparación justa. Las reglas y los pesos están en la <a href="../metodologia/">metodología</a>.</p>
    </div>
</section>

<section class="seccion seccion--papel">
    <div class="contenedor">
        <h2 class="titulo">El informe <em>que te llega.</em></h2>
        <p class="entradilla entradilla--osc">El de La Muestra, entero. El tuyo lleva tus datos, tu zona y las pruebas de cada cosa.</p>
        <ol class="hojas">{hojas}</ol>
        <a class="boton boton--tinta" href="{pdf}" target="_blank" rel="noopener">Abrir el informe de ejemplo (PDF)</a>
    </div>
</section>

<section class="seccion">
    <div class="contenedor">
        <h2 class="titulo">Habla de tu local. <em>De ningún otro.</em></h2>
        <ul class="suyo">
            <li><b>Tus palabras</b><span>El texto exacto que lee un robot en tu portada, copiado tal cual. Lo compruebas en un minuto.</span></li>
            <li><b>Tus platos</b><span>Las preguntas se hacen sobre lo que tú cocinas y el barrio en el que estás.</span></li>
            <li><b>Tu calle</b><span>Tu nota al lado de la media de las webs que tienes cerca, sin señalar a nadie.</span></li>
            <li><b>Tus fichas</b><span>Lo que Google, TripAdvisor y TheFork dicen de ti hoy, con la fecha y la captura.</span></li>
        </ul>
    </div>
</section>

<section class="seccion seccion--papel">
    <div class="contenedor contenedor--estrecho">
        <h2 class="titulo">De tu mensaje <em>al informe, en 48 horas.</em></h2>
        <ol class="camino">
            <li><b>Nos mandas la dirección de tu web</b><span>Por WhatsApp o por correo. No pedimos contraseñas.</span></li>
            <li><b>La lee nuestro programa</b><span>Entra como entraría un robot: sin ver fotos ni abrir archivos escaneados. Es el mismo que ha leído {I.miles(I.C['viva'])} webs de la Comunitat, así que tu nota se puede comparar.</span></li>
            <li><b>Miramos a mano lo que dicen de ti fuera</b><span>Google, TripAdvisor y TheFork. Cada diferencia se guarda con su fecha y su captura.</span></li>
            <li><b>Una persona lo repasa</b><span>Lo que no podemos demostrar no entra. Si algo depende de un dato tuyo, te lo preguntamos.</span></li>
            <li><b>Te llega el PDF, con el plan en orden</b><span>Qué va primero, quién lo hace y cómo compruebas tú que está hecho.</span></li>
        </ol>
        <p class="acciones"><a class="boton boton--oro" href="{WA('Hola, quiero el análisis completo de mi restaurante.')}" target="_blank" rel="noopener">Pedir el análisis</a><a class="boton boton--linea-osc" href="../#precio">Ver precios</a></p>
        <h2 class="titulo titulo--sep">Preguntas</h2>
        {I.faq_html(qs)}
    </div>
</section>
{I.buscador(pre, 'Empieza por ver <em>la nota de tu web.</em>')}
</main>
<script src="{pre}assets/portada/sistema.js?v={VS}" defer></script>''' + I.pie(pre))
    return ruta

def servicios():
    ruta = 'servicios/'; titulo = 'Servicios para restaurantes: visibilidad en IA, carta en idiomas, web y WhatsApp · Studio32'
    desc = 'Lo que hacemos y cuánto cuesta: análisis de visibilidad en IA, arreglo desde 290 €, carta en seis idiomas, web nueva desde 900 € y agente de WhatsApp. Con un ejemplo de cada uno.'
    qs = [('¿Tengo que contratarlo todo?', 'No. Cada cosa se contrata por separado. El orden que recomendamos es empezar por el diagnóstico gratis y arreglar solo lo que falle.'),
          ('¿De dónde salen las fotos de una web nueva?', 'De tu restaurante. Te decimos qué fotos hacen falta y cómo hacerlas con un buen móvil, o usamos las que ya tengas. No ponemos platos que no sirves.'),
          ('¿Quién hace las traducciones?', 'Las preparamos nosotros y te las enseñamos antes de publicarlas. Los platos de aquí no se traducen palabra por palabra: se explican.'),
          ('¿Trabajáis con negocios que no son restaurantes?', 'Sí, sobre todo con el agente de WhatsApp: clínicas, centros de estética y servicios locales. El índice y el análisis, de momento, son para restaurantes.')]
    ofertas = [('Análisis completo de visibilidad en IA', 49, None), ('Arreglo de visibilidad en IA', 290, 'desde'), ('Web nueva para restaurante', 900, 'desde')]
    grafo = [{"@type": "Service", "name": n, "provider": I.ORG, "areaServed": "Comunitat Valenciana", "offers": {"@type": "Offer", "priceCurrency": "EUR", **({"priceSpecification": {"@type": "PriceSpecification", "minPrice": p, "priceCurrency": "EUR", "valueAddedTaxIncluded": False}} if d else {"price": p})}} for n, p, d in ofertas]
    pre, h = I.cabeza(ruta, titulo, desc, [I.migas(('Servicios', ruta)), *grafo, I.faq(qs)], CSS)
    cartas = [('es', 'Español', ''), ('en', 'English', 'en/menu/'), ('it', 'Italiano', 'it/menu/'), ('fr', 'Français', 'fr/carte/'), ('de', 'Deutsch', 'de/speisekarte/'), ('nl', 'Nederlands', 'nl/menukaart/')]
    bot = ''.join(f'<button type="button" lang="{l}" data-src="../ejemplo/arreglada/{r or "carta/"}" aria-pressed="{"true" if l == "es" else "false"}">{n}</button>' for l, n, r in cartas)
    webs = [('rescoldo', 'Rescoldo', 'Brasería. Las chispas suben de verdad sobre la brasa', '../ejemplo/rescoldo/'), ('arrossar', "L'Arrossar", 'Hotel. Mueve la hora y cae la tarde sobre el lago', '../ejemplo/arrossar/'), ('tereseta', 'Bar Tereseta', 'Vermut y tapas. Te dice si está abierto ahora', '../ejemplo/tereseta/')]
    galeria = ''.join(f'<a href="{u}" target="_blank" rel="noopener"><img src="../assets/portada/webs/{i}.webp" width="960" height="600" loading="lazy" alt="Portada de la web de ejemplo {e(n)}"><b>{e(n)}</b><span>{t}</span></a>' for i, n, t, u in webs)
    I.escribir(ruta, h + f'''
<header class="hero hero--corto hero--sis">
    <div class="contenedor">
        <h1 class="hero__titulo hero__titulo--corto">Que te encuentren, te entiendan <em>y puedan reservar.</em></h1>
        <p class="hero__entradilla">Esto es todo lo que hacemos. <strong>Cada cosa, con un ejemplo que puedes tocar y su precio.</strong></p>
        <nav class="saltos" aria-label="Servicios"><a href="#visibilidad">Visibilidad en IA</a><a href="#carta">Carta en idiomas</a><a href="#web">Web nueva</a><a href="#whatsapp">Agente de WhatsApp</a><a href="#medida">A medida</a></nav>
    </div>
</header>

<main id="contenido">
<section class="serv" id="visibilidad">
    <div class="contenedor serv__dentro">
        <div class="serv__texto">
            <h2 class="titulo">Que una IA <em>lea bien tu web</em></h2>
            <p>Un turista pregunta en inglés dónde comer paella. Si tu web es una foto, un PDF y «Bienvenidos a nuestra casa», no hay nada que leer. Te decimos qué falla y lo arreglamos.</p>
            <ul class="lleva"><li>Análisis con cada fallo, su prueba y su arreglo</li><li>Horario igual en tu web, en Google y en TripAdvisor</li><li>Tu ficha de Google completa y la ficha para máquinas de tu web</li><li>Volvemos a medir a los 45 días</li></ul>
            <p class="precio"><b>49 €</b> el análisis <span>Los cinco primeros restaurantes, gratis. Si no hay nada útil que arreglar, no se cobra; y si nos encargas el arreglo, se descuenta</span></p><p class="precio"><b>Desde 290 €</b> el arreglo</p>
            <p class="acciones"><a class="boton boton--tinta" href="../informe/">Ver un informe entero</a><a class="boton boton--linea-osc" href="../auditoria/">Buscar mi restaurante</a></p>
        </div>
        <a class="serv__prueba salto-nota" href="../informe/" aria-label="Ver el ejemplo: de {HOY['nota']} a {ARR['nota']} puntos">
            <span class="salto-nota__fila"><img src="../ejemplo/hoy/img/portada-1280.webp" width="1280" height="828" alt="" loading="lazy"><b>{HOY['nota']}</b><i>Su web de siempre</i></span>
            <span class="salto-nota__fila salto-nota__fila--bien"><img src="../ejemplo/hoy/img/portada-1280.webp" width="1280" height="828" alt="" loading="lazy"><b>{ARR['nota']}</b><i>Arreglada. Se ve igual</i></span></a>
    </div>
</section>

<section class="serv serv--papel" id="carta">
    <div class="contenedor serv__dentro serv__dentro--inv">
        <div class="serv__texto">
            <h2 class="titulo">Tu carta, <em>en seis idiomas</em></h2>
            <p>En texto, con precios y alérgenos, y con un QR que no cambia nunca. Cuando sube un plato, corriges un número y ya está en todos los idiomas.</p>
            <ul class="lleva"><li>Español, inglés, italiano, francés, alemán y neerlandés</li><li>Se lee en el móvil sin ampliar</li><li>La alojamos nosotros: funciona aunque no toques tu web</li></ul>
            <p class="precio"><b>Va dentro del arreglo</b> <span>Desde 290 €</span></p>
            <p class="acciones"><a class="boton boton--tinta" href="{WA('Hola, quiero mi carta en texto y en idiomas.')}" target="_blank" rel="noopener">Quiero mi carta así</a><a class="boton boton--linea-osc" href="../guias/carta-pdf-o-texto/">¿PDF, foto o texto?</a></p>
        </div>
        <div class="serv__prueba"><div class="lenguas" role="group" aria-label="Idioma de la carta" data-lenguas>{bot}</div>
            <div class="movil__caja movil__caja--serv"><iframe src="../ejemplo/arreglada/carta/" title="Carta de ejemplo de La Muestra, restaurante inventado" loading="lazy"></iframe></div></div>
    </div>
</section>

<section class="serv" id="web">
    <div class="contenedor">
        <div class="serv__dentro serv__dentro--alto">
            <div class="serv__texto"><h2 class="titulo">Una web <em>que no se parece a las demás</em></h2>
                <p>Diseñada para tu local, no sacada de una plantilla. Rápida, en seis idiomas, y escrita para que la lean igual de bien tu cliente y una IA.</p></div>
            <div class="serv__texto"><ul class="lleva"><li>Todo lo del arreglo y la carta en idiomas, incluido</li><li>Con tus fotos. Te decimos cuáles hacen falta</li><li>Botón de reservar, llamar y cómo llegar</li></ul>
                <p class="precio"><b>Desde 900 €</b> <span>+ IVA, con el precio cerrado antes de empezar</span></p>
                <p class="acciones"><a class="boton boton--tinta" href="{WA('Hola, quiero información sobre una web nueva para mi restaurante.')}" target="_blank" rel="noopener">Pedir presupuesto</a></p></div>
        </div>
        <a class="web-grande" href="../ejemplo/arreglada/" target="_blank" rel="noopener"><i><img src="../assets/portada/webs/muestra.webp" width="1600" height="900" loading="lazy" alt="Portada de la web de ejemplo La Muestra, arrocería inventada"></i><b>La Muestra</b><span>Arrocería. Ábrela y muévete por ella</span></a>
        <div class="webs">{galeria}</div>
        <p class="nota-pie">Son diseños nuestros para negocios inventados, no trabajos para clientes. Las fotos son reales, de licencia libre. En la tuya irían las de tus platos y tu local.</p>
    </div>
</section>

<section class="serv serv--osc" id="whatsapp">
    <div class="contenedor serv__dentro serv__dentro--inv">
        <div class="serv__texto">
            <h2 class="titulo titulo--claro">Alguien que contesta <em>en pleno servicio</em></h2>
            <p>Un agente que responde en tu WhatsApp con la información de tu negocio: horario, carta, alérgenos y mesas. Si no sabe algo, no se lo inventa: te pasa la conversación.</p>
            <ul class="lleva"><li>Contesta en el idioma de quien escribe</li><li>Tú ves cada conversación y entras cuando quieras</li><li>También para clínicas, estética y servicios locales</li></ul>
            <p class="precio"><b>Precio a medida</b> <span>Puesta en marcha y cuota mensual, por escrito antes de empezar</span></p>
            <p class="acciones"><a class="boton boton--oro" href="{WA('Hola, quiero ver el agente de WhatsApp con los datos de mi negocio.')}" target="_blank" rel="noopener">Verlo con mis datos</a><a class="boton boton--linea" href="../agente-whatsapp/">Cómo funciona</a></p>
        </div>
        <figure class="serv__prueba charla"><ol>
            <li class="el" lang="en">Hi! Table for 4 tomorrow at 2 pm? One of us is coeliac.</li><li class="yo" lang="en">Hi! Yes, there is a table for 4 tomorrow at 2 pm. I will note that one guest is coeliac, and the kitchen will confirm which dishes are safe. What name is it under?</li>
            <li class="el" lang="en">Anna. Can we order a paella in advance?</li><li class="yo" lang="en">Booked, Anna: tomorrow, 2 pm, 4 people. I am passing the paella and the gluten question to the kitchen. They will write to you here.</li><li class="aviso">Pasa a una persona: encargo de paella y una comensal celíaca, mañana a las 14:00</li></ol>
            <figcaption>Conversación de ejemplo, con datos inventados.</figcaption></figure>
    </div>
</section>

<section class="serv" id="medida">
    <div class="contenedor serv__dentro serv__dentro--alto">
        <div class="serv__texto"><h2 class="titulo">Y lo que te quita <em>una hora cada día</em></h2>
            <p>Pasar reservas de un sitio a otro, juntar los encargos de la semana, saber qué te piden y no tienes. Si es siempre igual, se puede automatizar.</p>
            <p class="acciones"><a class="boton boton--tinta" href="{WA('Hola, hay una tarea de mi negocio que me gustaría automatizar.')}" target="_blank" rel="noopener">Contar mi caso</a></p></div>
        <div class="serv__texto"><ul class="lleva lleva--grande"><li><b>Paneles</b>Lo que pasa en tu negocio, en una pantalla. <a href="../panel-de-control/">Ver uno de ejemplo</a></li><li><b>Avisos y tareas automáticas</b>Entre tu correo, tu agenda, tus hojas de cálculo y tu WhatsApp.</li><li><b>Herramientas propias</b>El lector que ha medido {I.miles(I.C['viva'])} webs y el mapa del índice los hemos hecho nosotros. <a href="../auditoria/">Abrir el mapa</a></li></ul></div>
    </div>
</section>

<section class="seccion seccion--papel">
    <div class="contenedor contenedor--estrecho"><h2 class="titulo">Antes de escribirnos</h2>{I.faq_html(qs)}</div>
</section>
{I.buscador(pre, 'Lo primero es gratis: <em>mira cómo está tu web.</em>')}
</main>
<script src="{pre}assets/portada/sistema.js?v={VS}" defer></script>''' + I.pie(pre))
    return ruta

if __name__ == '__main__':
    R = [informe(), servicios()]; f = SITE / 'sitemap.xml'; s = f.read_text(encoding='utf-8')
    for r in R: s = re.sub(rf'\s*<url>\s*<loc>{re.escape(HOST + r)}</loc>.*?</url>', '', s, flags=re.S)
    s = s.rstrip().removesuffix('</urlset>').rstrip() + '\n' + ''.join(f'  <url>\n    <loc>{HOST}{r}</loc>\n    <lastmod>2026-12-27</lastmod>\n  </url>\n' for r in R) + '</urlset>\n'
    f.write_text(s, encoding='utf-8', newline='\n'); print('escritas', R)
