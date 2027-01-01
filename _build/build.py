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

Versiones de GitHub:  python3 _build/build.py --releases  descarga la última
versión de cada proyecto (lista RELEASE_REPOS) a _build/data/releases.json.
En las páginas, <!--releases:6--> pinta la línea de tiempo con las 6 más
recientes y <!--version:ferlagod/Rocinante--> escribe la versión de un repo.
"""
import html
import re
import unicodedata
from urllib.parse import quote
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "_build"
SITE = "https://ferlagod.eu"

# URL antigua -> página actual (redirecciones para no romper enlaces)
ALIASES = {
    "inicio": "./",
    "politicas-privacidad-bibliohouse": "políticas-privacidad-bibliohouse",
    "politicas-privacidad-dosisapp": "políticas-privacidad-dosisapp",
}


# Proyectos cuyas versiones se muestran en «Últimas versiones».
# (nombre, repositorio de GitHub, página de la web, imagen)
RELEASE_REPOS = [
    ("Rocinante", "ferlagod/Rocinante", "rocinante", "orbit-rocinante.webp"),
    ("BiblioHouse", "ferlagod/BiblioHouse", "bibliohouse", "orbit-bibliohouse.webp"),
    ("Mis Notas", "MisApps-labs/mis_notas", "mis-notas", "orbit-misnotas.webp"),
    ("Mis Notas Escritorio", "MisApps-labs/mis_notas_desktop", "mis-notas", "orbit-misnotas.webp"),
    ("Mis Notas · extensiones", "MisApps-labs/mis_notas_extensiones", "mis-notas", "orbit-misnotas.webp"),
    ("Mis Podcast", "MisApps-labs/MisPodcast", "mis-podcast", "orbit-mispodcast.webp"),
    ("Mis Marcadores", "MisApps-labs/mis_marcadores", "mis-marcadores", "orbit-mismarcadores.webp"),
    ("Mis Marcadores · extensiones", "MisApps-labs/mis_marcadores_extensiones", "mis-marcadores", "orbit-mismarcadores.webp"),
    ("Mis 2FA", "MisApps-labs/mis_2fa", "mis-2fa", "orbit-mis2fa.webp"),
    ("Mis Tareas", "MisApps-labs/Mis_Tareas", "mis-tareas", "orbit-mistareas.webp"),
    ("Mis Tareas Escritorio", "MisApps-labs/mis_tareas_desktop", "mis-tareas", "orbit-mistareas.webp"),
    ("Mis Libros", "MisApps-labs/mis_libros", "mis-libros", "orbit-mislibros.webp"),
    ("Mis Curas", "ferlagod/miscuras", "mis-curas", "orbit-miscuras.webp"),
    ("Musika", "ferlagod/Musika", "musika", "orbit-musika.png"),
    ("Teklado", "ferlagod/Teklado", "teklado", "orbit-teklado.webp"),
    ("Win11-Privacidad", "ferlagod/win11-privacidad", "win11-privacidad", "icon-github.png"),
]
RELEASES_FILE = BUILD / "data" / "releases.json"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def update_releases():
    """Descarga de la API pública de GitHub la última versión de cada proyecto."""
    data = {}
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "ferlagod-eu-build"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for name, repo, *_ in RELEASE_REPOS:
        try:
            try:
                req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/latest", headers=headers)
                with urllib.request.urlopen(req, timeout=20) as r:
                    j = json.load(r)
            except urllib.error.HTTPError as e:
                # Sin versión estable (solo pre-releases): se usa la más reciente.
                if e.code != 404:
                    raise
                req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases?per_page=1", headers=headers)
                with urllib.request.urlopen(req, timeout=20) as r:
                    j = json.load(r)[0]
            data[repo] = {"tag": j["tag_name"], "date": j["published_at"][:10], "url": j["html_url"]}
            print(f"  {name}: {j['tag_name']} ({j['published_at'][:10]})")
        except Exception as e:  # noqa: BLE001
            print(f"  {name}: sin datos ({e})")
    RELEASES_FILE.parent.mkdir(exist_ok=True)
    RELEASES_FILE.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def load_releases():
    if RELEASES_FILE.exists():
        return json.loads(RELEASES_FILE.read_text(encoding="utf-8"))
    return {}


def fecha(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MESES[int(m) - 1]} {y}"


def releases_block(rels, limit):
    rows = []
    for name, repo, page, img in RELEASE_REPOS:
        if repo in rels:
            rows.append((rels[repo]["date"], name, repo, page, img, rels[repo]))
    rows.sort(reverse=True)
    out = ['<ol class="timeline">']
    for d, name, repo, page, img, r in rows[:limit]:
        tag = html.escape(r["tag"])
        out.append(
            f'  <li class="reveal"><time datetime="{d}">{fecha(d)}</time>'
            f'<img src="assets/img/{img}" alt="" loading="lazy" width="40" height="40">'
            f'<div><a href="{page}"><strong>{html.escape(name)}</strong></a> '
            f'<a class="ver" href="{html.escape(r["url"])}" rel="noopener" target="_blank">{tag}</a></div></li>'
        )
    out.append("</ol>")
    return "\n".join(out)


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


CMDK_GROUPS = [
    ("Privacidad", lambda slug: "privacidad" in slug),
    ("Mis Apps", lambda slug: slug.startswith("mis-")),
    ("BiblioHouse", lambda slug: slug.startswith("bibliohouse")),
]


def cmdk_index(pages):
    """Índice ligero de páginas para la paleta de búsqueda (Ctrl+K)."""
    items = []
    for slug, meta in pages:
        if slug == "404":
            continue
        group = next((g for g, test in CMDK_GROUPS if test(slug)), "Web")
        items.append({
            "t": meta.get("title", slug),
            "d": meta.get("description", "")[:140],
            "u": "./" if slug == "index" else slug,
            "g": group,
        })
    order = {"Web": 0, "Mis Apps": 1, "BiblioHouse": 2, "Privacidad": 3}
    items.sort(key=lambda i: (order[i["g"]], i["u"] != "./", i["t"]))
    return json.dumps(items, ensure_ascii=False).replace("</", "<\\/")


def render(layout, slug, meta, body, rels):
    body = re.sub(r"<!--gallery:([^\n]*)\n(.*?)-->", gallery, body, flags=re.S)
    body = re.sub(r"<!--releases:(\d+)-->", lambda m: releases_block(rels, int(m.group(1))), body)
    body = re.sub(r"<!--version:([\w./-]+)-->",
                  lambda m: html.escape(rels.get(m.group(1), {}).get("tag", "")), body)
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
    if "--releases" in sys.argv:
        print("Actualizando versiones desde GitHub…")
        update_releases()
    rels = load_releases()
    layout = (BUILD / "layout.html").read_text(encoding="utf-8")
    paths = sorted((BUILD / "pages").glob("*.html"))
    layout = layout.replace("{{cmdk}}", cmdk_index([(nfc(p.stem), parse(p)[0]) for p in paths]))
    urls = []
    for path in paths:
        slug = nfc(path.stem)
        meta, body = parse(path)
        out = ROOT / f"{slug}.html"
        out.write_text(render(layout, slug, meta, body, rels), encoding="utf-8")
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
