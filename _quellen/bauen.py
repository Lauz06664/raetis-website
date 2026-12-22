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
import html, json, os, re, sys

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

# Logo (Runen-R + Schriftzug, Text in Pfaden) – erzeugt von _quellen/logo/assets_bauen.py
MARKE = open(os.path.join(WURZEL, '_quellen', 'logo', 'marke-inline.svg'), encoding='utf-8').read().strip()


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


def seiten_url(pfad):
    return DOMAIN + '/' + (pfad[:-10] if pfad.endswith('index.html') else pfad)


HERAUSGEBER = {'@type': 'Organization', '@id': DOMAIN + '/#organisation', 'name': 'Raetis', 'url': DOMAIN + '/',
               'logo': DOMAIN + '/assets/icon-512.png', 'email': KONTAKT,
               'founder': {'@type': 'Person', 'name': 'Laurenz Aitzetmüller'},
               'address': {'@type': 'PostalAddress', 'addressLocality': 'Scharnstein', 'addressRegion': 'Oberösterreich', 'addressCountry': 'AT'},
               'areaServed': {'@type': 'Country', 'name': 'Österreich'}}


def strukturdaten(meta, body):
    """JSON-LD je Seitenart (schema.org). Nur Angaben, die auch sichtbar auf der Seite stehen."""
    url = seiten_url(meta['pfad'])
    graph = []
    if meta.get('art') == 'start':
        graph += [HERAUSGEBER,
                  {'@type': 'WebSite', '@id': DOMAIN + '/#website', 'url': DOMAIN + '/', 'name': 'Raetis', 'inLanguage': 'de-AT',
                   'publisher': {'@id': DOMAIN + '/#organisation'}},
                  {'@type': 'SoftwareApplication', 'name': 'Raetis', 'applicationCategory': 'BusinessApplication',
                   'operatingSystem': 'Linux, macOS', 'softwareVersion': VERSION, 'url': DOMAIN + '/',
                   'description': meta['beschreibung'], 'publisher': {'@id': DOMAIN + '/#organisation'}}]
    krumen = [('Raetis', DOMAIN + '/')]
    if meta.get('art') == 'doku':
        if meta['pfad'] != 'doku/index.html':
            krumen.append(('Dokumentation', DOMAIN + '/doku/'))
        krumen.append((meta.get('h1') or meta['titel'], url))
        graph.append({'@type': 'TechArticle', 'headline': meta.get('h1') or meta['titel'], 'description': meta['beschreibung'],
                      'url': url, 'inLanguage': 'de-AT', 'about': {'@type': 'SoftwareApplication', 'name': 'Raetis', 'softwareVersion': VERSION},
                      'publisher': {'@id': DOMAIN + '/#organisation'}})
    elif meta.get('art') == 'ratgeber':
        krumen.append((meta.get('h1') or meta['titel'], url))
        graph.append({'@type': 'Article', 'headline': meta.get('h1') or meta['titel'], 'description': meta['beschreibung'], 'url': url,
                      'inLanguage': 'de-AT', 'dateModified': meta.get('stand', ''), 'author': {'@type': 'Person', 'name': 'Laurenz Aitzetmüller'},
                      'publisher': {'@id': DOMAIN + '/#organisation'}})
    elif meta.get('art') != 'start':
        krumen.append((meta['titel'], url))
    if meta['pfad'] == 'faq.html':
        fragen = []
        for f, a in re.findall(r'<details><summary>(.*?)</summary><div>(.*?)</div></details>', body, re.S):
            text = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
            fragen.append({'@type': 'Question', 'name': text(f), 'acceptedAnswer': {'@type': 'Answer', 'text': text(a)}})
        graph.append({'@type': 'FAQPage', 'mainEntity': fragen})
    if len(krumen) > 1:
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(krumen)]})
    if not graph or meta.get('noindex'):
        return ''
    daten = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':'))
    return '<script type="application/ld+json">' + daten.replace('</', '<\\/') + '</script>\n'


def kopfbereich(meta, body=''):
    pfad = meta['pfad']
    url = seiten_url(pfad)
    titel = meta['titel'] if meta.get('art') == 'start' else meta['titel'] + ' – Raetis'
    robots = '<meta name="robots" content="noindex">' if meta.get('noindex') else ''
    return f'''<!doctype html>
<html lang="de-AT">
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
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Raetis-Logo: Runen-R und Schriftzug raetis">
<meta property="og:locale" content="de_AT">
<meta property="og:site_name" content="Raetis">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#161719">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/raetis-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css">
<script type="module" src="/assets/js/site.js"></script>
{strukturdaten(meta, body)}</head>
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
    <a class="marke" href="/" aria-label="Raetis – Startseite">{MARKE}</a>
    <button class="menue-knopf" type="button" aria-expanded="false" aria-controls="hauptnav"><i aria-hidden="true"></i><span>Menü</span></button>
    <nav class="hauptnav" id="hauptnav" aria-label="Hauptmenü">
      {''.join(punkte)}
      <a class="knopf klein-k nur-mobil" href="/pilot.html"{cur}>Pilot anfragen</a>
    </nav>
    <a class="knopf klein-k kopf-cta" href="/pilot.html"{cur}>Pilot anfragen</a>
  </div>
</header>
'''


FUSS = f'''<footer class="fuss">
  <div class="wrap">
    <div class="fuss-raster">
      <div>
        <a class="marke" href="/" aria-label="Raetis – Startseite">{MARKE}</a>
        <p style="margin-top:14px;max-width:24em">Private KI-Schicht für Unternehmen in Österreich. Vertrauliches bleibt im Haus, Allgemeines darf geschützt in die Cloud.</p>
      </div>
      <div><h4>Produkt</h4><ul><li><a href="/funktionen.html">Funktionen</a></li><li><a href="/sicherheit.html">Sicherheit und Datenschutz</a></li><li><a href="/systemhaeuser.html">Für Systemhäuser</a></li><li><a href="/pilot.html">Pilot anfragen</a></li></ul></div>
      <div><h4>Wissen</h4><ul><li><a href="/doku/">Dokumentation</a></li><li><a href="/changelog.html">Versionen</a></li><li><a href="/faq.html">Häufige Fragen</a></li><li><a href="/doku/grenzen.html">Bekannte Grenzen</a></li><li><a href="/ratgeber/ki-datenschutz-unternehmen.html">KI einführen: Datenschutz</a></li><li><a href="/ratgeber/lokale-ki-unternehmen.html">Lokale KI im Unternehmen</a></li></ul></div>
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
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S)
        meta['h1'] = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h1.group(1)))).strip().rstrip('.') if h1 else ''
        seite = kopfbereich(meta, body) + navigation(aktiv) + inhalt + FUSS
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
