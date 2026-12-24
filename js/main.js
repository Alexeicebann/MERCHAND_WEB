// Merchand · interacciones de la portada y las secciones. Sin librerías ni cookies.
{
  const CORREO = 'info@merchand.es';
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const tope = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

  // Menú
  const menu = $('#menu');
  $('#abrir').onclick = () => menu.showModal();
  $('.cerrar').onclick = () => menu.close();
  $$('#menu a').forEach(a => a.addEventListener('click', () => menu.close()));

  // Manifiesto: cada palabra se enciende con el scroll
  const frase = $('.manifiesto p'), palabras = [];
  const partir = nodo => [...nodo.childNodes].forEach(n => {
    if (n.nodeType !== 3) return partir(n);
    const f = document.createDocumentFragment();
    n.textContent.split(/(\s+)/).forEach(t => {
      if (!t.trim()) return f.append(t);
      const s = document.createElement('span'); s.textContent = t; palabras.push(s); f.append(s);
    });
    n.replaceWith(f);
  });
  if (!quieto) partir(frase);

  // Portada: atravesar la letra E del logo
  const portada = $('.portada'), marca = $('.marca'), figura = $('.figura img'), notas = $$('.portada .nota');
  let pendiente = false;
  const pintar = () => {
    pendiente = false;
    const vh = innerHeight, p = tope(scrollY / (portada.offsetHeight - vh));
    const z = tope((p - .06) / .86);
    marca.style.transform = z ? `scale(${Math.pow(110, z * z * (3 - 2 * z))})` : '';
    figura.style.transform = `translateY(${tope(p / .55) * 105}%)`;
    notas.forEach(n => n.style.opacity = 1 - tope(p / .15));
    portada.style.background = p > .93 ? 'var(--burdeos)' : '';
    const r = frase.getBoundingClientRect(), q = (vh * .88 - r.top) / (r.height + vh * .3);
    palabras.forEach((s, i) => s.style.opacity = q * palabras.length > i ? 1 : .22);
  };
  if (!quieto) {
    addEventListener('scroll', () => { if (!pendiente) { pendiente = true; requestAnimationFrame(pintar); } }, { passive: true });
    addEventListener('resize', pintar); pintar();

    // Las letras se apartan del cursor
    const letras = $$('.marca path');
    if (matchMedia('(hover:hover)').matches) $('.escena').addEventListener('pointermove', e => {
      const caja = marca.getBoundingClientRect();
      letras.forEach((l, i) => {
        const d = Math.abs((e.clientX - caja.left) / caja.width * 8 - i - .5);
        l.style.transition = 'transform .35s ease-out';
        l.style.transform = `translateY(${-Math.max(0, 1.6 - d) * 3.4}px)`;
      });
    });
  }

  // Mapa y lista de países
  const mapa = $('.mapa');
  $$('.paises li').forEach(li => {
    const pais = $(`.hot[data-p="${li.textContent}"]`);
    li.onpointerenter = () => pais?.classList.add('on');
    li.onpointerleave = () => pais?.classList.remove('on');
  });
  const verMapa = new IntersectionObserver(([e]) => { if (e.isIntersecting) { mapa.classList.add('viva'); verMapa.disconnect(); } }, { threshold: .25 });
  verMapa.observe(mapa);

  // Cifras que ruedan
  const rueda = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    rueda.unobserve(e.target);
    $$('i', e.target).forEach(i => i.style.transform = `translateY(-${i.dataset.n}em)`);
  }), { threshold: .4 });
  if (!quieto) $$('.cifras dd').forEach(dd => {
    const n = dd.textContent.trim();
    dd.setAttribute('aria-label', n); dd.setAttribute('role', 'text');
    dd.innerHTML = [...n].map(d => `<i aria-hidden="true" data-n="${d}">${[...Array(10).keys()].map(k => `<span>${k}</span>`).join('')}</i>`).join('');
    rueda.observe(dd);
  });

  // Burbujas
  const lienzo = $('.bebidas canvas'), c = lienzo.getContext('2d');
  let bolas = [], activo = false;
  const medir = () => {
    lienzo.width = lienzo.offsetWidth; lienzo.height = lienzo.offsetHeight;
    bolas = Array.from({ length: Math.min(90, lienzo.width * lienzo.height / 22000 | 0) }, () => ({ x: Math.random() * lienzo.width, y: Math.random() * lienzo.height, r: 2 + Math.random() ** 3 * 22, f: Math.random() * 6 }));
  };
  const burbujear = () => {
    c.clearRect(0, 0, lienzo.width, lienzo.height);
    c.strokeStyle = 'rgba(255,255,255,.26)'; c.lineWidth = 1.5;
    for (const b of bolas) {
      b.y -= .4 + b.r * .05; b.f += .02;
      if (b.y < -30) { b.y = lienzo.height + 30; b.x = Math.random() * lienzo.width; }
      c.beginPath(); c.arc(b.x + Math.sin(b.f) * 6, b.y, b.r, 0, 7); c.stroke();
    }
    if (activo) requestAnimationFrame(burbujear);
  };
  new ResizeObserver(() => { medir(); if (!activo) burbujear(); }).observe(lienzo);
  if (!quieto) new IntersectionObserver(([e]) => { const antes = activo; activo = e.isIntersecting; if (activo && !antes) burbujear(); }).observe(lienzo);

  // Formulario: prepara el correo en el programa del visitante (no se guarda nada)
  $('form').addEventListener('submit', e => {
    e.preventDefault();
    const d = Object.fromEntries(new FormData(e.target));
    const cuerpo = `${d.mensaje}\n\n${d.nombre}${d.empresa ? ' · ' + d.empresa : ''}\n${d.correo}`;
    location.href = `mailto:${CORREO}?subject=${encodeURIComponent('Web · ' + d.tema)}&body=${encodeURIComponent(cuerpo)}`;
    $('#aviso').textContent = `Hemos preparado el mensaje en tu programa de correo. Si no se abre, escríbenos a ${CORREO}.`;
  });
  $$('[data-tema]').forEach(a => a.addEventListener('click', () => { $('#tema').value = a.dataset.tema; }));
}
