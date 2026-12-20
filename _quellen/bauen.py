#!/usr/bin/env python3
"""Baut die statische Website aus den Fragmenten in _quellen/seiten/ (nur Standardbibliothek).

Aufruf im Repository-Ordner:  python3 _quellen/bauen.py
Jedes Fragment beginnt mit einem Kopf in HTML-Kommentar:
<!--
titel: Seitentitel
beschreibung: Meta-Beschreibung
pfad: doku/ablauf.html
nav: doku            (markiert den Hauptmenüpunkt)
art: seite|doku|start
-->
"""
import html, os, re, sys

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUELLE = os.path.join(WURZEL, '_quellen', 'seiten')
DOMAIN = 'https://raetis.at'
VERSION = '4.0.1'
KONTAKT = 'laurenz.aitzetmueller@gmail.com'

NAV = [('start', '/', 'Produkt'), ('funktionen', '/funktionen.html', 'Funktionen'), ('sicherheit', '/sicherheit.html', 'Sicherheit'),
       ('systemhaeuser', '/systemhaeuser.html', 'Für Systemhäuser'), ('doku', '/doku/', 'Doku'), ('changelog', '/changelog.html', 'Versionen'),
       ('faq', '/faq.html', 'FAQ')]

DOKU = [('Einstieg', [('doku/index.html', 'Überblick'), ('doku/ablauf.html', 'Ablauf einer Anfrage'), ('doku/architektur.html', 'Architektur: sechs Bereiche')]),
        ('Betrieb', [('doku/betriebsarten.html', 'Betriebsarten und Profile'), ('doku/installation.html', 'Installation und Betrieb'), ('doku/hardware.html', 'Hardware und Modelle')]),
        ('Datenschutz', [('doku/datenschutzpruefung.html', 'Datenschutzprüfung'), ('doku/cloud.html', 'Cloud-Datenschutz'), ('doku/grenzen.html', 'Bekannte Grenzen')]),
        ('Anbindung', [('doku/oberflaechen.html', 'Open WebUI und LibreChat'), ('doku/sso.html', 'Anmeldung mit Microsoft Entra')]),
        ('Verwaltung', [('doku/verwaltung.html', 'Verwaltung und Berichte')])]

MARKE = ('<svg viewBox="0 0 26 26" aria-hidden="true"><path d="M2 13h11" stroke="#a9bcb9" stroke-width="2" stroke-linecap="round"/>'
         '<path d="M13 13c5 0 6-7 11-7" stroke="#8cd2f0" stroke-width="2" fill="none" stroke-linecap="round"/>'
         '<path d="M13 13c5 0 6 7 11 7" stroke="#f3b54a" stroke-width="2" fill="none" stroke-linecap="round"/>'
         '<path d="M13 3v20" stroke="#e3ecea" stroke-width="2.4" stroke-linecap="round"/></svg>')


def kopf_lesen(text):
    m = re.match(r'\s*<!--(.*?)-->\s*', text, re.S)
    meta = {}
    for z in m.group(1).strip().splitlines():
        k, _, v = z.partition(':')
        meta[k.strip()] = v.strip()
    return meta, text[m.end():]


def slug(t):
    t = re.sub(r'<[^>]+>', '', t).lower()
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
        t = t.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def ids_setzen(body):
    """h2 ohne id bekommen eine; liefert (body, [(id, text)])."""
    toc = []
    def ersetze(m):
        attrs, inner = m.group(1), m.group(2)
        mid = re.search(r'id="([^"]+)"', attrs)
        i = mid.group(1) if mid else slug(inner)
        if not mid:
            attrs += ' id="%s"' % i
        toc.append((i, re.sub(r'<[^>]+>', '', inner)))
        return '<h2%s>%s</h2>' % (attrs, inner)
    body = re.sub(r'<h2([^>]*)>(.*?)</h2>', ersetze, body, flags=re.S)
    return body, toc


def kopfbereich(meta):
    pfad = meta['pfad']
    url = DOMAIN + '/' + (pfad[:-10] if pfad.endswith('index.html') else pfad)
    titel = meta['titel'] if meta.get('art') == 'start' else meta['titel'] + ' – Raetis'
    robots = '<meta name="robots" content="noindex">' if meta.get('noindex') else ''
    zusatz = '<script type="module" src="/assets/js/held.js"></script>' if meta.get('art') == 'start' else ''
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titel)}</title>
<meta name="description" content="{html.escape(meta['beschreibung'])}">
{robots}
<link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(titel)}">
<meta property="og:description" content="{html.escape(meta['beschreibung'])}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/assets/og.jpg">
<meta property="og:locale" content="de_AT">
<meta name="theme-color" content="#0e1a1d">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/raetis-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css">
<script type="module" src="/assets/js/site.js"></script>
{zusatz}
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
'''


def navigation(aktiv):
    punkte = []
    for k, href, name in NAV:
        cur = ' aria-current="page"' if k == aktiv else ''
        punkte.append(f'<a href="{href}"{cur}>{name}</a>')
    cur = ' aria-current="page"' if aktiv == 'pilot' else ''
    return f'''<header class="kopf">
  <div class="wrap">
    <a class="marke" href="/" aria-label="Raetis – Startseite">{MARKE}Raetis</a>
    <button class="menue-knopf" type="button" aria-expanded="false" aria-controls="hauptnav"><i aria-hidden="true"></i><span>Menü</span></button>
    <nav class="hauptnav" id="hauptnav" aria-label="Hauptmenü">
      {''.join(punkte)}
      <a class="knopf klein-k nur-mobil" href="/pilot.html"{cur}>Pilot anfragen</a>
    </nav>
    <a class="knopf klein-k kopf-cta" href="/pilot.html"{cur}>Pilot anfragen</a>
  </div>
  <span class="kopf-fortschritt" aria-hidden="true"></span>
</header>
'''


FUSS = f'''<footer class="fuss">
  <div class="wrap">
    <div class="fuss-raster">
      <div>
        <a class="marke" href="/" aria-label="Raetis – Startseite">{MARKE}Raetis</a>
        <p style="margin-top:14px;max-width:24em">Private KI-Schicht für Unternehmen in Österreich. Vertrauliches bleibt im Haus, Allgemeines darf geschützt in die Cloud.</p>
      </div>
      <div><h4>Produkt</h4><ul><li><a href="/funktionen.html">Funktionen</a></li><li><a href="/sicherheit.html">Sicherheit und Datenschutz</a></li><li><a href="/systemhaeuser.html">Für Systemhäuser</a></li><li><a href="/pilot.html">Pilot anfragen</a></li></ul></div>
      <div><h4>Wissen</h4><ul><li><a href="/doku/">Dokumentation</a></li><li><a href="/changelog.html">Versionen</a></li><li><a href="/faq.html">Häufige Fragen</a></li><li><a href="/doku/grenzen.html">Bekannte Grenzen</a></li></ul></div>
      <div><h4>Rechtliches</h4><ul><li><a href="/impressum.html">Impressum</a></li><li><a href="/datenschutz.html">Datenschutz</a></li><li><a href="mailto:{KONTAKT}">E-Mail schreiben</a></li></ul></div>
    </div>
    <div class="fuss-unten">
      <span>© 2026 Raetis, Laurenz Aitzetmüller, Scharnstein (Oberösterreich)</span>
      <span>Raetis {VERSION}. Diese Website setzt keine Cookies und misst nichts.</span>
    </div>
  </div>
</footer>
<dialog class="lupe" aria-label="Bild vergrößert"><button class="zu" type="button" aria-label="Schließen">×</button><img alt=""><p></p></dialog>
</body>
</html>
'''


def doku_rahmen(meta, body):
    pfad = meta['pfad']
    body, toc = ids_setzen(body)
    flach = [p for _, g in DOKU for p in g]
    idx = [p for p, _ in flach].index(pfad)
    nav = []
    opts = []
    for gruppe, seiten in DOKU:
        nav.append(f'<h4>{gruppe}</h4>')
        for p, t in seiten:
            href = '/' + (p[:-10] if p.endswith('index.html') else p)
            cur = ' aria-current="page"' if p == pfad else ''
            nav.append(f'<a href="{href}"{cur}>{t}</a>')
            opts.append(f'<option value="{href}"{" selected" if p == pfad else ""}>{gruppe}: {t}</option>')
    weiter = ''
    if idx > 0:
        p, t = flach[idx - 1]; href = '/' + (p[:-10] if p.endswith('index.html') else p)
        weiter += f'<a href="{href}"><small>Zurück</small>{t}</a>'
    if idx < len(flach) - 1:
        p, t = flach[idx + 1]; href = '/' + (p[:-10] if p.endswith('index.html') else p)
        weiter += f'<a class="n" href="{href}"><small>Weiter</small>{t}</a>'
    toc_html = ''
    if toc:
        toc_html = '<h4>Auf dieser Seite</h4>' + ''.join(f'<a href="#{i}">{html.escape(t)}</a>' for i, t in toc)
    return f'''<main id="inhalt">
<div class="wrap doku">
  <nav class="doku-nav" aria-label="Dokumentation">{''.join(nav)}</nav>
  <article class="doku-artikel">
    <div class="doku-mobil"><label class="sr" for="doku-wahl">Seite der Dokumentation wählen</label><select id="doku-wahl">{''.join(opts)}</select></div>
    <p class="brot"><a href="/doku/">Dokumentation</a> / {html.escape(meta.get('gruppe', ''))}</p>
    {body}
    <nav class="doku-weiter" aria-label="Weiterblättern">{weiter}</nav>
  </article>
  <aside class="doku-toc" aria-label="Inhalt dieser Seite">{toc_html}</aside>
</div>
</main>
'''


def bauen():
    erzeugt = []
    for datei in sorted(os.listdir(QUELLE)):
        if not datei.endswith('.html'):
            continue
        meta, body = kopf_lesen(open(os.path.join(QUELLE, datei), encoding='utf-8').read())
        body = body.replace('{{VERSION}}', VERSION).replace('{{KONTAKT}}', KONTAKT)
        if meta.get('art') == 'doku':
            gruppe = next(g for g, s in DOKU for p, _ in s if p == meta['pfad'])
            meta['gruppe'] = gruppe
            inhalt = doku_rahmen(meta, body)
            aktiv = 'doku'
        else:
            inhalt = '<main id="inhalt">\n' + body + '\n</main>\n'
            aktiv = meta.get('nav', '')
        seite = kopfbereich(meta) + navigation(aktiv) + inhalt + FUSS
        seite = re.sub(r'\n{3,}', '\n\n', seite)
        ziel = os.path.join(WURZEL, meta['pfad'])
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        open(ziel, 'w', encoding='utf-8').write(seite)
        erzeugt.append(meta['pfad'])
    # Sitemap
    urls = []
    for p in erzeugt:
        if p in ('404.html',):
            continue
        u = DOMAIN + '/' + (p[:-10] if p.endswith('index.html') else p)
        urls.append(f'  <url><loc>{u}</loc></url>')
    open(os.path.join(WURZEL, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(urls) + '\n</urlset>\n')
    print('\n'.join(erzeugt))


if __name__ == '__main__':
    bauen()
