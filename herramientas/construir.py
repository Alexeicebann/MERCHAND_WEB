#!/usr/bin/env python3
"""Genera las páginas HTML de la web. Uso: python3 herramientas/construir.py
Los textos pendientes se escriben en la carpeta contenido/ (ver contenido/LEEME.txt).
Con --final no se muestran los apartados que aún están vacíos."""
import html
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MAPA = (RAIZ / 'herramientas/mapa.svgfrag').read_text()
LOGO = re.sub(r' fill="#531f2e"| xmlns="[^"]+"', '', (RAIZ / 'assets/logo-merchand.svg').read_text())
CORREO = 'info@merchand.es'

MENU = [('index.html', 'Inicio'), ('empresa.html', 'La empresa'), ('africa.html', 'África'), ('coca-cola.html', 'Coca-Cola'),
        ('representadas.html', 'Representadas'), ('al-por-mayor.html', 'Al por mayor'), ('#ayuda', 'Ayuda'), ('#contacto', 'Contacto')]
FINAL = '--final' in sys.argv


def apartados(archivo, clase='blanco'):
    """Convierte contenido/<archivo>.txt en una sección; lo que está vacío sale como espacio reservado."""
    salida = []
    for trozo in re.split(r'^## ', (RAIZ / f'contenido/{archivo}.txt').read_text(), flags=re.M)[1:]:
        titulo, _, resto = trozo.partition('\n')
        ayuda = ' '.join(l[2:].strip() for l in resto.splitlines() if l.startswith('//'))
        texto = '\n'.join(l for l in resto.splitlines() if not l.startswith('//')).strip()
        if not texto:
            if not FINAL:
                salida.append(f'<article class="apartado hueco"><h3>{html.escape(titulo)}</h3><div><p class="rotulo punto">Espacio reservado</p><p>{html.escape(ayuda)}</p></div></article>')
            continue
        partes = []
        for parrafo in re.split(r'\n\s*\n', texto):
            foto = re.match(r'foto:\s*([^|]+?)\s*(?:\|\s*(.*))?$', parrafo)
            if foto:
                partes.append(f'<img src="assets/img/{html.escape(foto[1])}" alt="{html.escape(foto[2] or "")}" loading="lazy">')
            else:
                partes.append('<p>' + re.sub(r'\*(.+?)\*', r'<i>\1</i>', html.escape(parrafo)).replace('\n', '<br>') + '</p>')
        salida.append(f'<article class="apartado"><h3>{html.escape(titulo)}</h3><div>{"".join(partes)}</div></article>')
    return f'<section class="{clase}">{"".join(salida)}</section>' if salida else ''


def respuestas():
    """Pasa contenido/chat.txt a js/respuestas.js."""
    texto = '\n'.join(l for l in (RAIZ / 'contenido/chat.txt').read_text().splitlines() if not l.startswith('//'))
    lista = []
    for trozo in re.split(r'^## ', texto, flags=re.M)[1:]:
        pregunta, *lineas = trozo.strip().splitlines()
        dato = {'pregunta': pregunta, 'palabras': [], 'texto': ''}
        for l in filter(None, map(str.strip, lineas)):
            clave, _, valor = l.partition(':')
            if clave == 'palabras': dato['palabras'] = valor.split()
            elif clave == 'peso': dato['peso'] = int(valor)
            elif clave == 'portada': dato['portada'] = True
            elif clave == 'accion': dato['accion'] = valor.strip()
            elif clave == 'enlace': dato['enlace'] = [v.strip() for v in valor.split('|')]
            else: dato['texto'] = (dato['texto'] + ' ' + l).strip()
        lista.append(dato)
    (RAIZ / 'js/respuestas.js').write_text('// Generado desde contenido/chat.txt\nconst RESPUESTAS = ' + json.dumps(lista, ensure_ascii=False, indent=1) + ';\n')


def img(nombre, alt='', extra='loading="lazy"'):
    return f'<img src="assets/img/{nombre}.webp" alt="{alt}" {extra}>'


CONTACTO = f'''<section class="contacto negro" id="contacto">
  <h2>¿Hacemos trato?</h2>
  <div>
    <div><p class="rotulo punto">Escríbenos</p><a class="correo" href="mailto:{CORREO}">{CORREO}</a></div>
    <form>
      <label class="m">Nombre<input id="nombre" name="nombre" autocomplete="name" required></label>
      <label class="m">Empresa (opcional)<input id="empresa" name="empresa" autocomplete="organization"></label>
      <label class="m">Correo<input id="correo" name="correo" type="email" autocomplete="email" required></label>
      <label class="m">Tema<select id="tema" name="tema"><option>Exportación a África</option><option>Coca-Cola y venta al por mayor</option><option>Representar mi marca</option><option>Otra consulta</option></select></label>
      <label>Mensaje<textarea id="mensaje" name="mensaje" rows="4" required></textarea></label>
      <div><button class="boton">Preparar correo</button></div>
      <p id="aviso" role="status"></p>
    </form>
  </div>
</section>'''


def pagina(archivo, titulo, descripcion, cuerpo, clase=''):
    enlaces = ''.join('<li><button type="button" class="abrir-chat">Ayuda</button></li>' if h == '#ayuda' else f'<li><a href="{h}">{t}</a></li>' for h, t in MENU)
    (RAIZ / archivo).write_text(f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title>
<meta name="claude:search" content="{descripcion} Web de tipo portafolio en blanco y negro, con tipografía gigante y fichas de proyecto.">
<meta name="description" content="{descripcion}">
<meta name="theme-color" content="#0c0c0c">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="css/styles.css">
</head>
<body class="{clase}">
<a class="saltar" href="#contenido">Saltar al contenido</a>
<a class="logo" href="index.html" aria-label="Merchand, inicio">{LOGO}</a>
<div class="nav"><button id="abrir" type="button" aria-haspopup="dialog">Menú</button><a href="#contacto">Contacto</a></div>
<dialog id="menu" aria-label="Menú">
  <figure>{img('vendedor-bebidas')}</figure>
  <nav><ul>{enlaces}</ul><p class="rotulo punto"><a href="mailto:{CORREO}">{CORREO}</a></p></nav>
  <button class="cerrar" type="button">Cerrar</button>
</dialog>
<main id="contenido">
{cuerpo}
{CONTACTO}
</main>
<footer>
  <div class="pie rotulo"><span>© 2026 Merchand de Alimentación y Bebidas S.L.</span><ul><li><a href="legal.html">Aviso legal</a></li><li><a href="legal.html#privacidad">Privacidad y cookies</a></li></ul></div>
  <p class="credito">Grabados: conde de Caylus según Edme Bouchardon, «Los gritos de París», 1737–1746. The Metropolitan Museum of Art, acceso abierto (CC0). Coca-Cola, Mushbits y las demás marcas citadas pertenecen a sus titulares.</p>
</footer>
<button id="ayuda-boton" class="abrir-chat" type="button" aria-haspopup="dialog" aria-controls="chat"><span>Ayuda</span></button>
<div id="chat" role="dialog" aria-label="Ayuda de Merchand" hidden>
  <header><b>Ayuda</b><button type="button" class="cerrar-chat">Cerrar</button></header>
  <div class="hilo" role="log" aria-live="polite"></div>
  <form class="escribir"><label for="duda">Tu pregunta</label><input id="duda" name="duda" autocomplete="off" placeholder="Escribe tu pregunta" required><button class="boton" aria-label="Enviar"></button></form>
</div>
<script src="js/respuestas.js"></script>
<script src="js/main.js"></script>
<script src="js/chat.js"></script>
</body>
</html>
''')


def ficha(titulo, tam, datos):
    d = ''.join(f'<div><dt class="rotulo">{a}</dt><dd>{b}</dd></div>' for a, b in datos)
    return f'<h1 style="--t:{tam}">{titulo}</h1><dl class="ficha">{d}</dl>'


def siguiente(href, nombre):
    return f'<a class="siguiente" href="{href}"><span class="rotulo punto">Siguiente</span><b>{nombre}</b></a>'


# ---------- Inicio ----------
letras = ''.join(f'<b style="--i:{i}"{" class=hache" if i == 4 else ""}><span>{c}</span></b>' for i, c in enumerate('merchand'))
galeria = [('ostras', '1738', 'Ostras', 'Vendedora de ostras con un cesto a la espalda'), ('pasteles', '1738', 'Pasteles', 'Vendedor de pasteles con una bandeja'),
           ('carpa', '1738', 'Pescado', 'Pescadera con una carpa en la mano'), ('lena', '1738', 'Leña', 'Vendedora de leña cargada con un haz')]
marcas = ['Coca-Cola', 'Mushbits', 'Don Simón', 'Pata Negra', 'Antaño', 'Conde de Jauregui', 'Patio del Cura', 'Florium', 'Soliterra', 'Terra i Cel', 'Don Mendo', 'Elegido', 'Emparrado', 'Mayador', 'Greip']


def cinta(nombres):
    fila = ''.join(f'<li>{m}</li>' for m in nombres)
    return f'<div class="cinta"><ul>{fila}</ul><ul aria-hidden="true">{fila}</ul></div>'


def teja(href, marco, clase, nombre, tipo, extra='', tam='10.5vw'):
    return f'<a class="teja" href="{href}"{extra}><div class="marco {clase}">{marco}</div><span class="titulo" style="--t:{tam}" aria-hidden="true">{nombre}</span><span class="pie-teja"><b>{nombre}</b><span class="rotulo">{tipo}</span></span></a>'


MINI = '<svg viewBox="130 0 570 810" aria-hidden="true"><g id="continente">' + MAPA + '</g></svg>'
MINI2 = '<svg viewBox="130 0 570 810" aria-hidden="true"><use href="#continente"/></svg>'

pagina('index.html', 'Merchand Alimentación y Bebidas', 'Merchand de Alimentación y Bebidas S.L.: exportación a África, venta al por mayor de Coca-Cola, refrescos y cerveza, y representación de marcas.', f'''<section class="portada">
  <div class="escena">
    <div class="figura">{img('vendedor-cesta', 'Vendedor ambulante del siglo XVIII con una gran cesta', 'width="863" height="1500" fetchpriority="high"')}</div>
    <h1 class="palabra" aria-label="Merchand"><span aria-hidden="true">{letras}</span></h1>
    <p class="nota izq rotulo punto">Exportamos, distribuimos y representamos alimentación y bebidas.</p>
    <p class="nota der rotulo">Barcelona<br>Desde 2022</p>
  </div>
</section>

<section class="manifiesto negro">
  <p>no solo movemos cajas: salimos con la <i>mercancía a cuestas</i> y la <i>voz por delante</i>, como los <i>mercaderes</i> de siempre.</p>
  <p class="rotulo">Del puesto en la calle al contenedor en el puerto</p>
</section>

<section class="sobre" id="sobre">
  <div class="galeria">{''.join(f'<figure>{img(a, d + ", grabado del siglo XVIII")}<figcaption class="rotulo"><span>París, s. XVIII</span><span>{c}</span></figcaption></figure>' for a, b, c, d in galeria)}</div>
  <div class="fijo entra">
    <p class="cifra">'22</p>
    <h2 class="letras">Merchand<br>Alimentación<br>Bebidas<br>Barcelona</h2>
    <!-- PENDIENTE: texto de presentación definitivo (Francesc / Alexander). Este es un borrador. -->
    <p class="rotulo punto">Quiénes somos</p>
    <p>Compramos, vendemos y llevamos producto de un sitio a otro. Trabajamos en tres frentes que se ayudan entre sí: la exportación a África, la venta de bebidas al por mayor y la representación de marcas.</p>
    <p>Nuestro nombre viene de los antiguos <i lang="fr">marchands</i>, los mercaderes que vendían por las calles anunciándose a voces.</p>
    <a class="boton" href="empresa.html">La empresa</a>
  </div>
</section>

<section class="proyectos blanco" id="negocios">
  <h2>Tres negocios</h2>
  <div class="tejas">
    {teja('africa.html', MINI, 'mapa-teja', 'África', 'Exportación, desde 2022')}
    {teja('coca-cola.html', img('vendedor-bebidas'), 'recorte', 'Coca-Cola', 'Refrescos al por mayor', tam='6.4vw')}
    {teja('representadas.html', img('mushbits-original'), '', 'Representadas', 'Marcas que llevamos al mercado', tam='7vw')}
    {teja('#contacto', '+', 'vacio', 'Tu marca', 'La próxima representada', ' data-tema="Representar mi marca"', '6vw')}
  </div>
</section>

<section class="servicios" id="mayor">
  <h2>Al por mayor</h2>
  <div class="tarjetas">
    <a class="tarjeta pasa" href="coca-cola.html"><div class="marco recorte">{img('vendedor-bebidas')}</div><div><h3>Refrescos</h3><p>Coca-Cola y refrescos por cajas y palés para hostelería, tiendas y distribuidores.</p><span class="rotulo">Ver Coca-Cola</span></div></a>
    <a class="tarjeta pasa" href="al-por-mayor.html"><div class="marco botella">{img('catalogo/loco-barber')}</div><div><h3>Vino y cerveza</h3><p>Cerveza en volumen y vinos de mesa a crianza, con denominación de origen.</p><span class="rotulo">Ver la bodega</span></div></a>
    <a class="tarjeta pasa" href="africa.html"><div class="marco mapa-teja">{MINI2}</div><div><h3>Alimen&shy;tación</h3><p>Aceites, conservas, cereales, lácteos e higiene, por unidad, caja o palé, listos para exportar.</p><span class="rotulo">Ver África</span></div></a>
  </div>
</section>

<section class="blanco" id="marcas">
  <p class="rotulo punto" style="text-align:center">Marcas de nuestro catálogo</p>
  <div class="cintas">{cinta(marcas[:8])}{cinta(marcas[8:])}</div>
  <dl class="cifras">
    <div><dt class="rotulo">Año de inicio</dt><dd>2022</dd></div>
    <div><dt class="rotulo">Líneas de negocio</dt><dd>3</dd></div>
    <div><dt class="rotulo">Países en el mapa de África</dt><dd>12</dd></div>
    <div><dt class="rotulo">Idiomas en la futura tienda</dt><dd>4</dd></div>
  </dl>
</section>

<section class="ayuda" id="ayuda">
  <h2>¿Dudas?</h2>
  <div><p class="grande">Pregunta lo que quieras sobre la empresa o cuéntanos cómo te gustaría <i>colaborar.</i></p>
  <div class="preguntas"><button type="button" class="abrir-chat" data-pregunta="¿Exportáis a mi país?">¿Exportáis a mi país?</button><button type="button" class="abrir-chat" data-pregunta="¿Vendéis Coca-Cola y bebidas al por mayor?">¿Vendéis al por mayor?</button><button type="button" class="abrir-chat" data-pregunta="Quiero colaborar con vosotros">Quiero colaborar</button><button type="button" class="abrir-chat">Otra pregunta</button></div></div>
</section>''')

# ---------- África ----------
paises = ['Senegal', 'Costa de Marfil', 'Ghana', 'Nigeria', 'Mali', 'Burkina Faso', 'Camerún', 'Marruecos', 'Túnez', 'Egipto', 'Kenia', 'Tanzania']
pagina('africa.html', 'África · Merchand', 'Exportación de alimentación, bebidas e higiene a África al por mayor, por unidad, caja o palé.', f'''<section class="ficha-inicio negro">{ficha('África', '30vw', [('Negocio', 'Exportación al por mayor'), ('Qué hacemos', 'Compra, preparación, embarque y seguimiento'), ('Mercado', '12 países africanos'), ('Desde', '2022')])}</section>
<section class="negro" style="padding-top:0">
  <div class="dos">
    <div class="mapa pegado"><svg viewBox="130 0 570 810" role="img" aria-label="Mapa de África con rutas desde España hacia los países de la lista"><g id="continente">{MAPA}</g></svg></div>
    <div>
      <div class="bloque"><p class="grande">Cuatro años llevando producto español a <i>mercados africanos.</i> Compramos aquí, preparamos la carga y la acompañamos hasta destino.</p></div>
      <div class="bloque"><p class="rotulo punto titulillo">Países</p><ul class="paises">{''.join(f'<li>{p}</li>' for p in paises)}</ul></div>
      <div class="bloque"><p class="rotulo punto titulillo">Qué exportamos</p><ul class="surtido"><li>Aceites</li><li>Conservas</li><li>Cereales</li><li>Lácteos</li><li>Bebidas y zumos</li><li>Vinos y sangría</li><li>Espumosos sin alcohol</li><li>Higiene y limpieza</li></ul></div>
      <div class="bloque"><p class="rotulo punto titulillo">Cómo trabajamos</p><ol class="filas">
        <li><b>Pedido</b><span>Eliges producto y formato: unidad, caja o palé.</span></li>
        <li><b>Preparación</b><span>Reunimos la mercancía y la dejamos lista para el contenedor.</span></li>
        <li><b>Embarque</b><span>La carga sale por mar hacia el puerto de destino.</span></li>
        <li><b>Seguimiento</b><span>Sabes en qué punto está tu pedido hasta que llega.</span></li>
      </ol></div>
    </div>
  </div>
</section>
<section class="blanco"><div class="dos"><h2>La tienda está <br>en camino</h2><div><p class="grande">Estamos preparando un catálogo mayorista para comprar desde África, hacer el pedido y seguir el envío <i>desde el móvil.</i></p><p class="rotulo" style="margin-top:28px">En español, inglés, francés y portugués</p></div></div></section>
{apartados('africa', '')}
{siguiente('coca-cola.html', 'Coca-Cola')}''')

# ---------- Bebidas ----------
vinos = [('florium-merlot', 'Florium Merlot', 'D.O. Terra Alta'), ('soliterra', 'Soliterra Garnatxa', 'D.O. Catalunya'), ('terra-i-cel', 'Terra i Cel', 'D.O. Catalunya'), ('conde-de-jauregui', 'Conde de Jauregui', 'D.O. Rioja'),
         ('patio-del-cura', 'Patio del Cura Roble', 'D.O. Ribera del Duero'), ('antano', 'Antaño', 'D.O. Rioja'), ('gran-videva', 'Gran Videva Crianza', 'D.O. Rioja'), ('pata-negra', 'Pata Negra', 'D.O. Valdepeñas'),
         ('torreon-del-valle', 'Torreón del Valle', 'Merlot'), ('pasarela', 'Pasarela of Barcelona', 'Tempranillo y garnacha'), ('loco-barber', 'Loco Barber', 'Tinto'), ('finca-la-estanquera', 'Finca la Estanquera', 'Tinto'), ('don-simon-sangria', 'Don Simón', 'Sangría'), ('greip', 'Greip', 'Zumo de uva')]
pagina('coca-cola.html', 'Coca-Cola · Merchand', 'Venta al por mayor de Coca-Cola y refrescos para hostelería, tiendas y distribuidores.', f'''<section class="ficha-inicio negro">{ficha('Coca-Cola', '17.2vw', [('Negocio', 'Venta al por mayor'), ('Qué movemos', 'Coca-Cola y refrescos'), ('Para quién', 'Hostelería, tiendas y distribuidores'), ('Formato', 'Cajas y palés')])}</section>
<section class="negro burbujas" style="padding-top:0"><canvas aria-hidden="true"></canvas>
  <div class="dos">
    {img('vendedor-bebidas', 'Vendedor ambulante de bebidas con un depósito a la espalda, grabado de 1737', 'class="pegado" width="700" height="1500"')}
    <div>
      <div class="bloque"><h2 style="text-transform:none;font-size:clamp(40px,5.4vw,92px)">«¡Fresca y caliente! <i>¿Quién quiere beber?»</i></h2><p style="margin-top:28px;max-width:32em">Así anunciaba su bebida este vendedor de París en 1737, con el depósito a la espalda y la taza en la mano. Hoy la servimos por cajas y palés.</p></div>
      <div class="bloque"><ul class="filas">
        <li><b>Hostelería</b><span>Bares, restaurantes y hoteles.</span></li>
        <li><b>Tiendas</b><span>Colmados, supermercados y quioscos.</span></li>
        <li><b>Distribuidores</b><span>Volumen por palés para revender.</span></li>
      </ul></div>
      <div class="bloque"><a class="boton" href="#contacto" data-tema="Coca-Cola y venta al por mayor">Pedir precios</a><p class="legal">Coca-Cola es una marca registrada de The Coca-Cola Company. Se menciona solo para identificar el producto que vendemos.</p></div>
    </div>
  </div>
</section>
{apartados('coca-cola')}
{siguiente('representadas.html', 'Representadas')}''')

# ---------- Al por mayor ----------
pagina('al-por-mayor.html', 'Venta al por mayor · Merchand', 'Venta al por mayor de Coca-Cola, refrescos, cerveza, vino, sangría y bebidas sin alcohol.', f'''<section class="ficha-inicio">{ficha('Al por mayor', '13.9vw', [('Servicio', 'Venta al por mayor'), ('Qué vendemos', 'Bebidas y alimentación'), ('Para quién', 'Hostelería, tiendas, distribuidores y exportación'), ('Formato', 'Unidad, caja o palé')])}</section>
<section style="padding-top:0"><div class="dos"><p class="grande">Mucho producto, un solo trato. Servimos bebidas y alimentación <i>por cajas y por palés,</i> aquí y para exportar.</p><ul class="filas">
        <li><b>Coca-Cola</b><span>El refresco que nadie puede dejar de tener, al por mayor.</span></li>
        <li><b>Cerveza</b><span>Volumen para hostelería, tiendas y distribuidores.</span></li>
        <li><b>Vino y sangría</b><span>De mesa a crianza, con denominaciones como Rioja, Ribera del Duero o Terra Alta.</span></li>
        <li><b>Sin alcohol</b><span>Zumo de uva y espumosos 0,0 para quien brinda sin alcohol.</span></li>
      </ul></div></section>
<section class="blanco"><h2>La bodega</h2>
  <ul class="cinta-catalogo" tabindex="0" aria-label="Vinos y zumos del catálogo">{''.join(f'<li class="pasa"><div>{img("catalogo/" + a, b)}</div><p>{b}</p><span class="rotulo">{c}</span></li>' for a, b, c in vinos)}</ul>
</section>
{apartados('al-por-mayor', '')}
{siguiente('africa.html', 'África')}''')


# ---------- Mushbits ----------
sabores = [('mushbits-original', 'Original', 'Shiitake, maltosa y aceite de girasol. Nada más.'), ('mushbits-sal-marina', 'Sal Marina', 'Sal marina, pimienta negra, cebolla, albahaca y tomillo.'), ('mushbits-picante', 'Picante', 'La misma seta, con un toque de fuego.')]
pagina('mushbits.html', 'Mushbits · Merchand', 'Merchand representa a Mushbits, chips de shiitake fritos al vacío, veganos y sin gluten.', f'''<section class="ficha-inicio">{ficha('Mushbits', '19.6vw', [('Negocio', '<a href="representadas.html">Representadas</a>'), ('Producto', 'Chips de shiitake'), ('Qué hacemos', 'Tiendas, cadenas, ferias y creadores'), ('Web', '<a href="https://mushbits.com" rel="noopener">mushbits.com</a>')])}</section>
<div class="lamina">{img('mushbits-bolsa', 'Bolsa de chips de shiitake Mushbits Sal Marina junto a un cuenco', 'width="1000" height="750"')}</div>
<section><div class="dos"><h2>No es una patata</h2><div><p class="grande">Son láminas finas de seta shiitake, fritas al vacío a 85 °C. Parecen una patata, pero son <i>seta de verdad.</i></p>
  <ul class="filas" style="margin-top:56px"><li><b>Sin gluten</b><span>Tampoco llevan lactosa.</span></li><li><b>100 % veganos</b><span>Solo seta, aceite de girasol y poco más.</span></li><li><b>Ricos en fibra</b><span>Y sin aceite de palma.</span></li><li><b>Para el mostrador</b><span>Expositor de 12 bolsas de 20 g.</span></li></ul></div></div></section>
<section class="blanco"><div class="sabores">{''.join(f'<figure>{img(a, "Expositor de Mushbits " + b)}<figcaption><b>{b}</b><span>{c}</span></figcaption></figure>' for a, b, c in sabores)}</div></section>
{siguiente('representadas.html', 'Representadas')}''')

# ---------- Representadas ----------
pagina('representadas.html', 'Representadas · Merchand', 'Marcas de alimentación y bebidas que Merchand representa y lleva a tiendas, distribuidores y ferias.', f'''<section class="ficha-inicio blanco">{ficha('Representadas', '12.4vw', [('Negocio', 'Representación de marcas'), ('Marca actual', 'Mushbits'), ('Dónde', 'Tiendas, cadenas, ferias y redes'), ('Buscamos', 'Marcas de alimentación y bebidas')])}</section>
<section class="proyectos blanco" style="padding-top:0"><div class="tejas" style="margin-top:0">
    {teja('mushbits.html', img('mushbits-mixto'), '', 'Mushbits', 'Chips de shiitake', tam='8.6vw')}
    {teja('#contacto', '+', 'vacio', 'Tu marca', 'Aquí cabe la tuya', ' data-tema="Representar mi marca"', '8vw')}
</div></section>
<section class="negro"><h2>Qué hacemos por la marca</h2><ul class="hacemos">
  <li><b>Tiendas</b>Visitamos colmados, gourmet y dietéticas con muestras en la mano.</li>
  <li><b>Distribuidores y cadenas</b>Llevamos el alta de producto y la conversación comercial.</li>
  <li><b>Ferias y eventos</b>Buscamos dónde tiene sentido que te prueben.</li>
  <li><b>Creadores</b>Hacemos llegar el producto a quien sabe contarlo.</li></ul>
  <p style="margin-top:64px"><a class="boton" href="#contacto" data-tema="Representar mi marca">Presentar mi marca</a></p></section>
{apartados('representadas', '')}
{siguiente('al-por-mayor.html', 'Al por mayor')}''')

# ---------- La empresa ----------
pagina('empresa.html', 'La empresa · Merchand', 'Quiénes somos en Merchand de Alimentación y Bebidas S.L. y cómo hemos llegado hasta aquí.', f'''<section class="ficha-inicio">{ficha('La empresa', '16.8vw', [('Nombre', 'Merchand de Alimentación y Bebidas S.L.'), ('Dónde', 'Barcelona'), ('Desde', '2022'), ('Negocios', 'África, Coca-Cola y Representadas')])}</section>
<section style="padding-top:0"><p class="grande">Compramos, vendemos y llevamos producto de un sitio a otro, con <i>tres negocios</i> que se ayudan entre sí: la exportación a África, Coca-Cola al por mayor y la representación de marcas.</p></section>
{apartados('empresa')}
{siguiente('origen.html', 'El nombre')}''')

# ---------- El nombre ----------
gritos = [('ostras', '¡Ostras en su concha!', 'Huîtres à l’écaille', 'Vendedora de ostras'), ('pasteles', '¡Pastelitos calientes!', 'Petits pâtés tout chauds', 'Vendedor de pasteles'), ('carpa', '¡Carpa viva!', 'Carpe vive', 'Pescadera'), ('lena', '¡Haces de leña!', 'Cotterets', 'Vendedora de leña')]
pagina('origen.html', 'El nombre · Merchand', 'Qué significa Merchand: el origen de la palabra y los antiguos mercaderes que vendían por las calles.', f'''<section class="ficha-inicio"><h1 style="--t:17.5vw">El nombre</h1></section>
<section style="padding-top:0"><div class="dos"><p class="grande">Merchand viene de los antiguos mercaderes, los <i lang="fr">marchands</i>: hombres y mujeres que vendían <i>por las calles</i> y de feria en feria, cargando con lo que ofrecían.</p>
<p>Cada uno tenía su propio grito para anunciarse. En el París del siglo XVIII eran tan conocidos que el artista Edme Bouchardon los dibujó y el conde de Caylus los grabó en la serie «Los gritos de París». Son los personajes de esta web.</p></div></section>
<section class="blanco"><div class="gritos">{''.join(f'<figure>{img(a, d + ", grabado del siglo XVIII")}<figcaption><b>{b}</b><span class="rotulo" lang="fr">{c}</span></figcaption></figure>' for a, b, c, d in gritos)}</div></section>
<section><p class="rotulo punto titulillo">De dónde viene la palabra</p><ol class="raiz">
  <li><b lang="la">mercari</b><span>Latín: comerciar, comprar y vender. De la misma familia que «mercado».</span></li>
  <li><b lang="la">mercatans</b><span>Latín vulgar (forma reconstruida): el que comercia.</span></li>
  <li><b lang="fr">marcheant</b><span>Francés antiguo. Hoy se escribe «marchand».</span></li>
  <li><b lang="en">merchant</b><span>Pasa al inglés hacia el año 1200: mercader, tendero.</span></li>
  <li><b>Merchand</b><span>Alimentación y bebidas, desde 2022.</span></li></ol></section>
<section class="negro" style="padding-bottom:0"><div class="dos"><h2>Los pies polvorientos</h2><p class="grande">En las ferias medievales inglesas, los pleitos entre comerciantes los resolvía un tribunal llamado <i lang="en">piepowder.</i> La explicación más extendida es que viene de <i lang="fr">pieds poudrés</i>, «pies polvorientos», por el polvo del camino que traían los mercaderes.</p></div></section>''')

# ---------- Legal ----------
(RAIZ / 'legal.html').write_text(f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aviso legal · Merchand</title>
<meta name="robots" content="noindex">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="css/styles.css">
</head>
<body class="blanco">
<a class="logo" href="index.html" aria-label="Merchand, inicio">{LOGO}</a>
<main class="documento">
<h1>Aviso legal</h1>
<!-- PENDIENTE antes de publicar: completar NIF, domicilio y datos registrales, y revisar con la asesoría. -->
<p>Titular de este sitio web: Merchand de Alimentación y Bebidas S.L.<br>NIF: pendiente de completar<br>Domicilio social: pendiente de completar<br>Registro Mercantil: pendiente de completar<br>Correo: {CORREO}</p>
<h2>Actividad</h2>
<p>Venta al por mayor y exportación de alimentación y bebidas, y representación comercial de marcas.</p>
<h2>Propiedad intelectual</h2>
<p>El nombre, el logotipo, los textos y el diseño de esta web pertenecen a Merchand de Alimentación y Bebidas S.L. Los grabados históricos son de dominio público (The Metropolitan Museum of Art, acceso abierto). Coca-Cola, Mushbits y las demás marcas citadas pertenecen a sus titulares.</p>
<h2 id="privacidad">Privacidad</h2>
<p>El formulario de esta web no guarda ni envía datos por sí mismo: prepara un mensaje en tu programa de correo y tú decides si lo envías. El chat de ayuda usa respuestas preparadas: lo que escribes se queda en tu navegador y no se guarda. Si nos escribes, usamos tus datos solo para responderte y gestionar la relación comercial que nos pidas.</p>
<p>Puedes pedir el acceso, la rectificación, la supresión, la limitación, la portabilidad o la oposición al uso de tus datos en {CORREO}, y reclamar ante la Agencia Española de Protección de Datos (aepd.es).</p>
<h2>Cookies</h2>
<p>Esta web no usa cookies ni herramientas de seguimiento. Las tipografías y las imágenes se sirven desde el propio sitio.</p>
</main>
</body>
</html>
''')

respuestas()
