// Merchand · sin librerías ni cookies. Cada bloque se activa solo si su sección existe en la página.
{
  const CORREO = 'info@merchand.es';
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const tope = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const alScroll = [];

  // Menú
  const menu = $('#menu');
  if (menu) {
    $('#abrir').onclick = () => menu.showModal();
    $('.cerrar').onclick = () => menu.close();
    $$('a,.abrir-chat', menu).forEach(a => a.addEventListener('click', () => menu.close()));
  }

  // Títulos grandes partidos en letras: cada una crece un poco al pasar el ratón (el tamaño está en styles.css)
  if (!quieto && matchMedia('(hover:hover)').matches) $$('h1:not(.palabra),h2:not(.letras),.siguiente b,#menu li a,#menu li button').forEach(t => {
    if (t.closest('.documento')) return;
    const lector = t.closest('.siguiente') || t;
    lector.setAttribute('aria-label', lector.textContent.replace(/\s+/g, ' ').trim());
    const caja = document.createElement('span'); caja.setAttribute('aria-hidden', 'true'); caja.append(...t.childNodes);
    const textos = [], w = document.createTreeWalker(caja, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) textos.push(w.currentNode);
    textos.forEach(n => {
      const f = document.createDocumentFragment();
      n.textContent.split(/(\s+)/).forEach(p => {
        if (!p.trim()) return f.append(p);
        const s = document.createElement('span'); s.className = 'pieza';
        [...p].forEach(c => { const l = document.createElement('span'); l.className = 'crece'; l.textContent = c; s.append(l); });
        f.append(s);
      });
      n.replaceWith(f);
    });
    t.append(caja);
  });

  // Portada: zoom centrado. El palo de la «h» queda en el centro exacto de la pantalla y la llena de negro.
  const palabra = $('.palabra');
  if (palabra && !quieto) {
    const portada = $('.portada'), figura = $('.figura img'), notas = $$('.portada .nota'), hache = $('.hache');
    let foco = null;
    const medir = () => {
      palabra.style.transform = '';
      let x = 0, y = 0;
      for (let e = hache; e && e !== palabra; e = e.offsetParent) { x += e.offsetLeft; y += e.offsetTop; }
      const f = parseFloat(getComputedStyle(palabra).fontSize);
      // Medidas de Inter Tight Bold: centro del palo a 0,12 em; línea base a 0,86 em del borde (interlínea 1)
      foco = { x: x + f * .12, y: y + f * .5 };
    };
    medir(); addEventListener('resize', medir); document.fonts?.ready.then(() => { medir(); pintar(); });
    alScroll.push(vh => {
      const p = tope(scrollY / (portada.offsetHeight - vh)), z = tope(p / .9), s = Math.pow(48, z * z * (3 - 2 * z));
      const k = tope(z * 1.6), cx = palabra.offsetWidth / 2, cy = palabra.offsetHeight / 2;
      const fx = foco.x + (cx - foco.x) * k, fy = foco.y + (cy - foco.y) * k;
      palabra.style.transform = z ? `translate(${fx - s * foco.x}px,${fy - s * foco.y}px) scale(${s})` : '';
      palabra.classList.toggle('zoom', z > .02);
      figura.style.transform = `scale(${1 + z * .25})`;
      figura.style.opacity = 1 - tope((p - .12) / .33);
      notas.forEach(n => n.style.opacity = 1 - tope(p / .12));
      portada.style.background = p > .92 ? 'var(--negro)' : '';
    });
  }

  // Manifiesto: las palabras se encienden al bajar
  const frase = $('.manifiesto p');
  if (frase && !quieto) {
    const palabras = [];
    const partir = nodo => [...nodo.childNodes].forEach(n => {
      if (n.nodeType !== 3) return partir(n);
      const f = document.createDocumentFragment();
      n.textContent.split(/(\s+)/).forEach(t => {
        if (!t.trim()) return f.append(t);
        const s = document.createElement('span'); s.textContent = t; palabras.push(s); f.append(s);
      });
      n.replaceWith(f);
    });
    partir(frase);
    alScroll.push(vh => {
      const r = frase.getBoundingClientRect(), q = (vh * .82 - r.top) / (r.height + vh * .2);
      palabras.forEach((s, i) => s.style.opacity = q * palabras.length > i ? 1 : .2);
    });
  }

  // Galería: cada grabado sube a su ritmo
  const cuadros = $$('.galeria figure');
  if (cuadros.length && !quieto) alScroll.push(vh => cuadros.forEach((f, i) => {
    const r = f.parentNode.getBoundingClientRect();
    if (r.top < vh && r.bottom > 0) f.style.transform = `translateY(${(r.top + r.height / 2 - vh / 2) * [.05, -.07, .09, -.04][i % 4]}px)`;
  }));

  let pendiente = false;
  function pintar() { pendiente = false; alScroll.forEach(f => f(innerHeight)); }
  if (alScroll.length) {
    addEventListener('scroll', () => { if (!pendiente) { pendiente = true; requestAnimationFrame(pintar); } }, { passive: true });
    addEventListener('resize', pintar); pintar();
  }

  // En pantallas táctiles, la foto toma color al llegar al centro
  if (matchMedia('(hover:none)').matches) {
    const color = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('viva', e.isIntersecting)), { rootMargin: '-35% 0px' });
    $$('.teja,.pasa').forEach(t => color.observe(t));
  }

  // Mapa
  const mapa = $('.mapa');
  if (mapa) {
    $$('.paises li').forEach(li => {
      const pais = $(`.hot[data-p="${li.textContent}"]`);
      li.onpointerenter = () => pais?.classList.add('on');
      li.onpointerleave = () => pais?.classList.remove('on');
    });
    const ver = new IntersectionObserver(([e]) => { if (e.isIntersecting) { mapa.classList.add('viva'); ver.disconnect(); } }, { threshold: .2 });
    ver.observe(mapa);
  }

  // Cifras que ruedan cada vez que entran en pantalla
  if (!quieto) {
    const rueda = new IntersectionObserver(es => es.forEach(({ target, intersectionRatio: v }) => {
      if (v > 0 && v < .9) return;
      $$('i', target).forEach(i => {
        i.style.transition = v ? '' : 'none';
        i.style.transform = v ? `translateY(-${i.dataset.n}em)` : '';
      });
    }), { threshold: [0, .9], rootMargin: '0px 0px -12% 0px' });
    $$('.cifras dd,.cifra').forEach(dd => {
      const n = dd.textContent.trim();
      dd.setAttribute('role', 'img'); dd.setAttribute('aria-label', n);
      dd.innerHTML = [...n].map((d, k) => {
        const columna = /\d/.test(d) ? [...Array(+d + 11).keys()].map(x => x % 10) : ['&nbsp;', d];
        return `<i data-n="${columna.length - 1}" style="--i:${k}">${columna.map(x => `<span>${x}</span>`).join('')}</i>`;
      }).join('');
      // Cada columna toma el ancho de su cifra final, para que «12» no quede separado
      const ajustar = () => $$('i', dd).forEach((i, k) => {
        const s = document.createElement('span'); s.style.cssText = 'display:inline-block;position:absolute'; s.textContent = n[k];
        i.append(s); i.style.width = s.getBoundingClientRect().width / parseFloat(getComputedStyle(dd).fontSize) + 'em'; s.remove();
      });
      ajustar(); document.fonts?.ready.then(ajustar);
      rueda.observe(dd);
    });
  }

  // Bloques que entran al bajar: títulos letra a letra y textos detrás. Se repite al volver a pasar.
  if (!quieto) {
    $$('.letras').forEach(h => {
      const lineas = h.innerText.split('\n').map(l => l.trim()).filter(Boolean);
      h.setAttribute('aria-label', lineas.join(' '));
      h.innerHTML = lineas.map((l, f) => `<span class="linea" aria-hidden="true">${[...l].map((c, k) => `<b style="--i:${f * 4 + k}">${c === ' ' ? '&nbsp;' : c}</b>`).join('')}</span>`).join('');
    });
    const entra = new IntersectionObserver(es => es.forEach(({ target, isIntersecting, boundingClientRect: r }) => {
      if (isIntersecting) target.classList.add('dentro');
      else if (r.top > 0) target.classList.remove('dentro');
    }), { rootMargin: '0px 0px -4% 0px' });
    $$('.entra>*').forEach(e => { e.classList.add('espera'); entra.observe(e); });
  }

  // Burbujas
  const lienzo = $('.burbujas canvas');
  if (lienzo) {
    const c = lienzo.getContext('2d');
    let bolas = [], activo = false;
    const medir = () => {
      lienzo.width = lienzo.offsetWidth; lienzo.height = lienzo.offsetHeight;
      bolas = Array.from({ length: Math.min(90, lienzo.width * lienzo.height / 22000 | 0) }, () => ({ x: Math.random() * lienzo.width, y: Math.random() * lienzo.height, r: 2 + Math.random() ** 3 * 22, f: Math.random() * 6 }));
    };
    const burbujear = () => {
      c.clearRect(0, 0, lienzo.width, lienzo.height);
      c.strokeStyle = 'rgba(255,255,255,.24)'; c.lineWidth = 1.5;
      for (const b of bolas) {
        b.y -= .4 + b.r * .05; b.f += .02;
        if (b.y < -30) { b.y = lienzo.height + 30; b.x = Math.random() * lienzo.width; }
        c.beginPath(); c.arc(b.x + Math.sin(b.f) * 6, b.y, b.r, 0, 7); c.stroke();
      }
      if (activo) requestAnimationFrame(burbujear);
    };
    new ResizeObserver(() => { medir(); if (!activo) burbujear(); }).observe(lienzo);
    if (!quieto) new IntersectionObserver(([e]) => { const antes = activo; activo = e.isIntersecting; if (activo && !antes) burbujear(); }).observe(lienzo);
  }

  // Formulario: prepara el correo en el programa del visitante (no se guarda nada)
  $('.contacto form')?.addEventListener('submit', e => {
    e.preventDefault();
    const d = Object.fromEntries(new FormData(e.target));
    const cuerpo = `${d.mensaje}\n\n${d.nombre}${d.empresa ? ' · ' + d.empresa : ''}\n${d.correo}`;
    location.href = `mailto:${CORREO}?subject=${encodeURIComponent('Web · ' + d.tema)}&body=${encodeURIComponent(cuerpo)}`;
    $('#aviso').textContent = `Hemos preparado el mensaje en tu programa de correo. Si no se abre, escríbenos a ${CORREO}.`;
  });
  $$('[data-tema]').forEach(a => a.addEventListener('click', () => { if ($('#tema')) $('#tema').value = a.dataset.tema; }));
}
