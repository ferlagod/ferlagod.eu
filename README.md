# ferlagod.eu

Web personal y portfolio de **Fernando Lago (ferlagod)**: BiblioHouse, Rocinante, DosisApp, Musika, Teklado, la gama Mis Apps (Mis Curas, Mis Podcast, Mis Notas, Mis Tareas, Mis Libros, Mis 2FA, Mis Marcadores, Mis Turnos) y sus políticas de privacidad.

Web estática (HTML + CSS + JS), sin dependencias, sin cookies, sin rastreadores y sin fuentes externas. Se publica con **GitHub Pages**.

## Estructura

```
├── index.html, mis-apps.html, …      ← páginas generadas (no editar a mano)
├── assets/
│   ├── css/style.css                  ← estilos (tema claro/oscuro, colores por app)
│   ├── js/main.js                     ← menú, tema, galería con visor, animaciones
│   └── img/                           ← logos, capturas, iconos y favicons
├── _build/
│   ├── layout.html                    ← cabecera, menú y pie comunes
│   ├── pages/*.html                   ← contenido de cada página  ← EDITA AQUÍ
│   └── build.py                       ← generador
├── 404.html, sitemap.xml, robots.txt, site.webmanifest, favicon.ico
```

## Editar la web

1. Cambia el contenido en `_build/pages/<página>.html` (o el menú/pie en `_build/layout.html`).
2. Regenera: `python3 _build/build.py` (solo necesita Python 3, sin librerías).
3. Haz commit y push. GitHub Pages publica en uno o dos minutos.

Para **añadir una página nueva** crea `_build/pages/mi-pagina.html` con la cabecera:

```
title: Título
description: Descripción para buscadores
accent: misapps            (opcional: color de la app)
nav: mis-apps              (opcional: apartado del menú resaltado)
---
<section class="section"><div class="container"> … </div></section>
```

Se publicará en `https://www.ferlagod.eu/mi-pagina`.

### Galerías de capturas

```html
<!--gallery:phones
captura-1.webp | Pie de foto
captura-2.webp | Otro pie
-->
```

Tipos: `phones` (verticales), `wide` (horizontales) o vacío.

### Versiones de GitHub

- `<!--version:owner/repo-->` → etiqueta de la última versión publicada (p. ej. `1.4.4`).
- `<!--releases:8-->` → línea de tiempo con las 8 versiones más recientes de los repos de `RELEASE_REPOS` (en `build.py`).

Los datos se guardan en `_build/data/releases.json`. Para actualizarlos desde la API de GitHub:

```sh
python3 _build/build.py --releases   # opcional: GITHUB_TOKEN=... para evitar el límite de peticiones
```

### Buscador (Ctrl/⌘ + K)

El índice del buscador se genera solo a partir del título y la descripción de cada página. Se abre con <kbd>Ctrl</kbd>+<kbd>K</kbd>, <kbd>⌘</kbd>+<kbd>K</kbd>, <kbd>/</kbd> o con la lupa de la cabecera.

## URLs

Se mantienen **exactamente las mismas URLs** que tenía la web de Google Sites: GitHub Pages sirve `pagina.html` también como `/pagina`. Por ejemplo, `https://www.ferlagod.eu/politica-privacidad-mis-podcast` sigue funcionando tal cual (importante para las fichas de Google Play). Las variantes antiguas (`/inicio`, y las políticas de BiblioHouse y DosisApp sin tilde) redirigen a la página correcta.

## Dominio propio

1. *Settings → Pages*: origen «Deploy from a branch», rama `main`, carpeta `/ (root)`.
2. En *Custom domain* escribe `www.ferlagod.eu` y activa *Enforce HTTPS* cuando esté disponible.
3. En el proveedor DNS:
   - `www` → registro **CNAME** a `ferlagod.github.io`
   - dominio raíz `ferlagod.eu` → registros **A**: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` (y opcionalmente AAAA `2606:50c0:8000::153` … `8003::153`)
4. Elimina la asignación del dominio en Google Sites.

## Licencia

Contenido © Fernando Lago, bajo [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Los logotipos y capturas de cada aplicación pertenecen a sus respectivos proyectos.
