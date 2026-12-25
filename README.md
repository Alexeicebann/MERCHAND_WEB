# Web de Merchand

Portafolio en blanco y negro. Web estática: se sube tal cual a cualquier hosting, sin instalar nada.

| Página | Contenido |
| --- | --- |
| `index.html` | Portada, manifiesto, tres negocios, venta al por mayor, marcas y ayuda |
| `africa.html`, `coca-cola.html`, `representadas.html` | Los tres negocios principales |
| `mushbits.html` | Ficha de la marca representada |
| `al-por-mayor.html` | Venta al por mayor y bodega |
| `empresa.html`, `origen.html` | Historia de la empresa y del nombre |
| `legal.html` | Aviso legal, privacidad y cookies |

## Añadir información

1. Escribe en los archivos de `contenido/` (instrucciones en `contenido/LEEME.txt`). Los textos del chat están en `contenido/chat.txt`.
2. Genera las páginas:

```bash
python3 herramientas/construir.py
```

Los apartados vacíos se ven como espacios reservados. Para publicar sin ellos, añade `--final`.
No edites los `.html` a mano: se vuelven a generar desde `herramientas/construir.py`.

## Identidad

- Blanco, negro `#0c0c0c` y papel `#ececeb`. El burdeos del logo `#531f2e` (`#a63d5a` sobre negro) solo en detalles.
- Letras (licencia OFL): Inter Tight, Instrument Serif Italic y JetBrains Mono.
- Documento de identidad: https://claude.ai/artifact/VHUBRTi6Av1C9TbAajoCnZ
- `assets/logo-merchand.svg` es una vectorización del PNG. Sustituir por el original si existe.

## Chat de ayuda

Responde con textos preparados y funciona en el navegador, sin servidor ni coste. Las propuestas de colaboración preparan un correo a `info@merchand.es`, que envía la propia persona.

## Pendiente antes de publicar

- Rellenar los apartados de `contenido/`.
- Confirmar países, surtido, formatos y el correo `info@merchand.es` (en `herramientas/construir.py`, `js/main.js` y `js/chat.js`).
- NIF, domicilio y datos registrales del aviso legal.
- Permiso de Mushbits y de las bodegas para usar sus fotos.

## Imágenes

- Grabados de Caylus según Bouchardon, «Les Cris de Paris» (1737–1746), The Metropolitan Museum of Art, Open Access (CC0). Objetos 398028, 398055, 398061, 398220, 398839, 399100 y 399123.
- Mushbits: presentación comercial de la marca. Botellas (`assets/img/catalogo`): catálogo de la tienda de Merchand.
