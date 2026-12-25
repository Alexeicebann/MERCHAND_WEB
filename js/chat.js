// Ayuda: responde con los textos de contenido/chat.txt. No usa servidor: nada de lo que se escribe sale del navegador.
{
  const CORREO = 'info@merchand.es';
  const chat = document.querySelector('#chat'), hilo = chat.querySelector('.hilo'), form = chat.querySelector('form'), campo = form.duda;
  let paso = null, datos = {}, origen = null;

  const limpio = t => t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const poner = (tipo, clase, texto) => {
    const e = document.createElement(tipo); e.className = clase; e.textContent = texto; hilo.append(e);
    hilo.scrollTop = hilo.scrollHeight; return e;
  };
  const decir = t => poner('p', '', t), yo = t => poner('p', 'yo', t);
  const opciones = (lista, alElegir) => {
    const caja = poner('div', 'preguntas', '');
    lista.forEach(t => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = () => { caja.remove(); alElegir(t); }; caja.append(b); });
    hilo.scrollTop = hilo.scrollHeight;
  };
  const boton = (texto, href) => { const a = poner('a', 'boton', texto); a.href = href; };
  const sugerir = () => opciones(RESPUESTAS.filter(r => r.portada).map(r => r.pregunta), preguntar);

  // Colaboraciones: cuatro preguntas y un correo listo para enviar
  const PASOS = [
    ['tipo', '¿Qué te gustaría hacer?', ['Comprar al por mayor', 'Importar en África', 'Que representéis mi marca', 'Ser proveedor', 'Otra cosa']],
    ['nombre', '¿Cómo te llamas y de qué empresa eres?'],
    ['mensaje', 'Cuéntanos en pocas palabras qué necesitas o qué ofreces.'],
    ['contacto', '¿A qué correo o teléfono te respondemos?'],
  ];
  function seguir() {
    const [, pregunta, lista] = PASOS[paso];
    decir(pregunta);
    if (lista) opciones(lista, responder);
  }
  function responder(t) {
    yo(t); datos[PASOS[paso][0]] = t; paso++;
    if (paso < PASOS.length) return seguir();
    paso = null;
    decir(`Gracias. Ya tienes el mensaje preparado: ábrelo, revísalo y envíalo. Si no se abre, escríbenos a ${CORREO}.`);
    boton('Abrir el correo', `mailto:${CORREO}?subject=${encodeURIComponent('Web · ' + datos.tipo)}&body=${encodeURIComponent(`${datos.mensaje}\n\n${datos.nombre}\n${datos.contacto}`)}`);
  }

  function preguntar(t) {
    hilo.querySelectorAll('.preguntas').forEach(p => p.remove());
    if (paso !== null) return responder(t);
    yo(t);
    const palabras = limpio(t).match(/[a-z0-9]+/g) || [];
    if (palabras.length < 4 && /^(hola|buen[ao]s|hey|gracias|adios)$/.test(palabras[0])) { decir(palabras[0] == 'gracias' ? 'A ti. ¿Algo más?' : '¡Hola! ¿Qué quieres saber?'); return sugerir(); }
    const puntos = r => r.pregunta === t ? 99 : r.palabras.filter(c => palabras.some(p => p.startsWith(c))).length * (r.peso || 1);
    const mejor = RESPUESTAS.map(r => [puntos(r), r]).sort((a, b) => b[0] - a[0])[0];
    if (!mejor[0]) { decir('Eso no lo sé contestar. Si quieres, preparamos un mensaje y te responde una persona del equipo.'); return opciones(['Preparar un mensaje', 'Ver otras preguntas'], o => o[0] == 'P' ? empezar() : sugerir()); }
    const r = mejor[1];
    if (r.texto) decir(r.texto);
    if (r.enlace) boton(r.enlace[1], r.enlace[0]);
    if (r.accion && r.texto) opciones(['Preparar un mensaje', 'Ver otras preguntas'], o => o[0] == 'P' ? empezar() : sugerir());
    else if (r.accion) empezar();
  }
  function empezar() { paso = 0; datos = {}; seguir(); }

  function abrir(e) {
    origen = e.currentTarget; chat.hidden = false;
    if (!hilo.children.length) { decir('Hola, soy el asistente automático de Merchand. Tengo respuestas preparadas sobre la empresa y puedo poner tu propuesta en manos del equipo.'); if (!origen.dataset.pregunta) sugerir(); }
    if (origen.dataset.pregunta) { paso = null; preguntar(origen.dataset.pregunta); }
    if (matchMedia('(hover:hover)').matches) campo.focus({ preventScroll: true });
  }
  function cerrar() { chat.hidden = true; origen?.focus({ preventScroll: true }); }

  document.querySelectorAll('.abrir-chat').forEach(b => b.addEventListener('click', abrir));
  chat.querySelector('.cerrar-chat').onclick = cerrar;
  addEventListener('keydown', e => { if (e.key === 'Escape' && !chat.hidden) cerrar(); });
  form.addEventListener('submit', e => { e.preventDefault(); const t = campo.value.trim(); campo.value = ''; if (t) preguntar(t); });
}
