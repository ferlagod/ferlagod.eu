#!/usr/bin/env python3
"""
Generador de ferlagod.eu.

Uso:  python3 _build/build.py

Lee cada fichero de _build/pages/<ruta>.html, lo envuelve con _build/layout.html
y escribe <ruta>.html en la raíz del repositorio. GitHub Pages sirve
"<ruta>.html" también como "/<ruta>", así que las URLs antiguas de Google Sites
(p. ej. /politica-privacidad-mis-podcast) siguen funcionando tal cual.

Formato de cada página:

    title: Título de la página
    description: Descripción para buscadores y redes
    accent: bibliohouse | rocinante | dosisapp | miscuras | ...   (opcional)
    nav: inicio | mis-apps | bibliohouse | rocinante | dosisapp | sobre-mi (opcional)
    og_image: fichero dentro de assets/img (opcional)
    ---
    <section>... HTML ...</section>

Macro de galería (se expande a botones con visor ampliado):

    <!--gallery:phones
    fichero.webp | Pie de foto
    otro.webp | Otro pie
    -->

Los tipos de galería son: phones (capturas verticales), wide (horizontales) o
vacío (cuadrícula normal).
"""
import html
import re
import unicodedata
from urllib.parse import quote
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "_build"
SITE = "https://www.ferlagod.eu"

# URL antigua -> página actual (redirecciones para no romper enlaces)
ALIASES = {
    "inicio": "./",
    "politicas-privacidad-bibliohouse": "políticas-privacidad-bibliohouse",
    "politicas-privacidad-dosisapp": "políticas-privacidad-dosisapp",
}


def nfc(s):
    return unicodedata.normalize("NFC", s)


def parse(path):
    raw = path.read_text(encoding="utf-8")
    head, _, body = raw.partition("\n---\n")
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, body


def gallery(match):
    kind = match.group(1).strip()
    rows = [r.strip() for r in match.group(2).strip().splitlines() if r.strip()]
    out = [f'<div class="gallery {kind}">']
    for r in rows:
        src, _, cap = (p.strip() for p in r.partition("|"))
        alt = html.escape(cap, quote=True)
        out.append(
            f'  <figure><button type="button" aria-label="Ampliar: {alt}">'
            f'<img src="assets/img/{src}" alt="{alt}" loading="lazy" decoding="async"></button></figure>'
        )
    out.append("</div>")
    return "\n".join(out)


def render(layout, slug, meta, body):
    body = re.sub(r"<!--gallery:([^\n]*)\n(.*?)-->", gallery, body, flags=re.S)
    title = meta.get("title", "ferlagod.eu")
    full = "ferlagod.eu — Portfolio de Fernando Lago" if slug == "index" else f"{title} · ferlagod.eu"
    canonical = SITE + "/" if slug == "index" else f"{SITE}/{quote(slug)}"
    page = layout
    rep = {
        "{{title_full}}": html.escape(full, quote=True),
        "{{description}}": html.escape(meta.get("description", ""), quote=True),
        "{{canonical}}": canonical,
        "{{site}}": SITE,
        "{{og_image}}": meta.get("og_image", "og-image.png"),
        "{{accent}}": meta.get("accent", "default"),
    }
    for k, v in rep.items():
        page = page.replace(k, v)
    nav = meta.get("nav")
    if nav:
        page = page.replace(f'data-nav="{nav}"', f'data-nav="{nav}" class="is-active"', 1)
        page = page.replace('class="has-sub" data-nav="%s" class="is-active"' % nav,
                            'class="has-sub is-active" data-nav="%s"' % nav)
    # Marca el enlace de la página actual
    href = "./" if slug == "index" else slug
    page = page.replace(f'<a href="{href}">', f'<a href="{href}" aria-current="page">')
    if slug == "404":
        # La 404 se sirve en cualquier ruta: fija la base para que carguen CSS e imágenes
        page = page.replace("<meta charset=\"utf-8\">", "<meta charset=\"utf-8\">\n  <base href=\"/\">\n  <meta name=\"robots\" content=\"noindex\">", 1)
    return page.replace("{{content}}", body.rstrip())


def redirect_page(target):
    url = target if target != "./" else "./"
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>Redirigiendo…</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{SITE}/{'' if target == './' else quote(target)}">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace({url!r} + location.hash);</script>
</head><body><p>Esta página se ha movido: <a href="{url}">continuar</a>.</p></body></html>
"""


def main():
    layout = (BUILD / "layout.html").read_text(encoding="utf-8")
    urls = []
    for path in sorted((BUILD / "pages").glob("*.html")):
        slug = nfc(path.stem)
        meta, body = parse(path)
        out = ROOT / f"{slug}.html"
        out.write_text(render(layout, slug, meta, body), encoding="utf-8")
        if slug != "404":
            urls.append(SITE + "/" if slug == "index" else f"{SITE}/{quote(slug)}")
        print("✓", out.name)
    for old, new in ALIASES.items():
        (ROOT / f"{nfc(old)}.html").write_text(redirect_page(nfc(new)), encoding="utf-8")
        print("↪", old, "→", new)
    today = date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"  <url><loc>{html.escape(u)}</loc><lastmod>{today}</lastmod></url>")
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    print("✓ sitemap.xml")


if __name__ == "__main__":
    main()
