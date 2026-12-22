#!/usr/bin/env python3
"""Prüft, ob die Website zum ausgelieferten Produkt passt (nur Standardbibliothek).

Aufruf im Repository-Ordner:
  python3 _quellen/pruefen.py                      # Website in sich (läuft auch in GitHub Actions)
  python3 _quellen/pruefen.py --produkt ../aio-neu # zusätzlich gegen das Produkt-Repo, Stand = Tag aus produkt.json
  python3 _quellen/pruefen.py --produkt ../aio-neu --ref raetis-4.1   # gegen einen anderen Stand (z. B. vor dem Release)

Geprüft wird:
  1. Versionsnummer in bauen.py = produkt.json; Fußzeile jeder Seite nennt sie.
  2. Die ausgelieferten HTML-Seiten entsprechen genau dem, was bauen.py aus _quellen/seiten erzeugt (nicht vergessen zu bauen).
  3. Jede Kernzahl aus produkt.json (regulärer Ausdruck) steht auf den genannten Seiten.
  4. Keine Formulierung aus der Verbotsliste (bekannte Übertreibungen).
  5. Keine höhere Versionsnummer als die ausgelieferte, außer in Abschnitten mit data-geplant (Versionsseite); diese
     müssen hidden sein, solange die Version nicht ausgeliefert ist.
  5c. Interne Links und Anker führen nicht ins Leere.
  6. sitemap.xml enthält jede indexierbare Seite; robots.txt verweist auf die Sitemap.
  Mit --produkt zusätzlich: __version__, oberster CHANGELOG-Eintrag (Version und Datum), jede Kernzahl im Produkt-Dokument,
  Anzahl der Compliance-Vorlagen.
Rückgabe 0 = alles passt, 1 = Abweichungen (werden einzeln genannt).
"""
import argparse, html, json, os, re, shutil, subprocess, sys, tempfile

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUELLEN = os.path.join(WURZEL, '_quellen')
fehler = []


def melde(text):
    fehler.append(text)
    print('FEHLER  ' + text)


def klartext(seite):
    seite = re.sub(r'<(script|style|svg)\b[\s\S]*?</\1>', lambda m: ' ' + (m.group(0) if m.group(1) == 'script' else '') + ' ', seite)
    seite = re.sub(r'<[^>]+>', ' ', seite)
    seite = html.unescape(seite).replace(' ', ' ').replace(' ', ' ')
    return re.sub(r'\s+', ' ', seite)


def vtupel(v):
    return tuple(int(x) for x in v.split('.'))


def seiten():
    for ordner, _, dateien in os.walk(WURZEL):
        rel = os.path.relpath(ordner, WURZEL)
        if rel.split(os.sep)[0] in ('.git', '_quellen', 'assets', '.github', '.work'):
            continue
        for d in dateien:
            if d.endswith('.html'):
                p = os.path.normpath(os.path.join(rel, d))
                yield p, open(os.path.join(WURZEL, p), encoding='utf-8').read()


def pruefe_website(produkt):
    v = produkt['version']
    bauen = open(os.path.join(QUELLEN, 'bauen.py'), encoding='utf-8').read()
    m = re.search(r"^VERSION = '([^']+)'", bauen, re.M)
    if not m or m.group(1) != v:
        melde('bauen.py VERSION=%s, produkt.json version=%s' % (m and m.group(1), v))

    # 2. gebaut = Quelle
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(QUELLEN, os.path.join(tmp, '_quellen'))
        os.symlink(os.path.join(WURZEL, 'assets'), os.path.join(tmp, 'assets'))  # nur gelesen (Bildgrößen)
        subprocess.run([sys.executable, os.path.join(tmp, '_quellen', 'bauen.py')], check=True, stdout=subprocess.DEVNULL)
        for ordner, _, dateien in os.walk(tmp):
            if os.path.relpath(ordner, tmp).split(os.sep)[0] in ('_quellen', 'assets'):
                continue
            for d in dateien:
                rel = os.path.relpath(os.path.join(ordner, d), tmp)
                ist = os.path.join(WURZEL, rel)
                soll = open(os.path.join(tmp, rel), encoding='utf-8').read()
                if not os.path.exists(ist) or open(ist, encoding='utf-8').read() != soll:
                    melde('%s ist nicht aktuell gebaut (python3 _quellen/bauen.py ausführen)' % rel)

    texte = dict((p, klartext(s)) for p, s in seiten())
    roh = dict(seiten())
    for p, t in texte.items():
        if 'Raetis %s.' % v not in t and p != '404.html':
            melde('%s: Fußzeile nennt nicht „Raetis %s“' % (p, v))

    # 3. Kernzahlen
    for k in produkt['kernzahlen']:
        for p in k['seiten']:
            if p not in texte:
                melde('Kernzahl „%s“: Seite %s fehlt' % (k['name'], p))
            elif not re.search(k['website'], texte[p]):
                melde('Kernzahl „%s“: „%s“ fehlt auf %s' % (k['name'], k['website'], p))

    # 4. Verbotsliste
    for regel in produkt['verboten']:
        for p, t in texte.items():
            for m in re.finditer(regel['muster'], t):
                melde('%s: „%s“ (%s)' % (p, t[max(0, m.start() - 40):m.end() + 40].strip(), regel['grund']))

    # 5. keine höhere Version ausserhalb data-geplant
    for p, s in roh.items():
        ohne_geplant = re.sub(r'<(section|div|article|li)\b[^>]*data-geplant[\s\S]*?</\1>', ' ', s)
        for m in re.finditer(r'(?<![\d.])(\d+)\.(\d+)(?:\.(\d+))?(?![\d.]*\d)', klartext(ohne_geplant)):
            kontext = klartext(ohne_geplant)[max(0, m.start() - 25):m.end() + 5]
            if not re.search(r'(Raetis|Version|Versionen|ab|seit|unter|bis)\s*$', kontext[:25]):
                continue
            gefunden = (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))
            if gefunden[0] in (3, 4, 5) and gefunden > vtupel(v):
                melde('%s: Version %s erwähnt, ausgeliefert ist %s („%s“)' % (p, m.group(0), v, kontext.strip()))

    # 5b. vorbereitete Abschnitte künftiger Versionen bleiben unsichtbar
    for p, s in roh.items():
        for m in re.finditer(r'<[a-z]+\b[^>]*data-geplant="([\d.]+)"[^>]*>', s):
            if vtupel(m.group(1)) > vtupel(v) and not re.search(r'\bhidden\b', m.group(0)):
                melde('%s: Abschnitt für %s ist sichtbar, ausgeliefert ist %s' % (p, m.group(1), v))
            if vtupel(m.group(1)) <= vtupel(v):
                melde('%s: Abschnitt für %s ist noch als geplant markiert (Release nachziehen)' % (p, m.group(1)))

    # 5c. interne Links zeigen auf vorhandene Dateien und Anker
    for p, s in roh.items():
        for ziel in set(re.findall(r'href="(/[^"#?]*)(?:#([^"]*))?"', s)):
            pfad, anker = ziel
            datei = pfad.lstrip('/') or 'index.html'
            if datei.endswith('/'):
                datei += 'index.html'
            voll = os.path.join(WURZEL, datei)
            if not os.path.exists(voll):
                melde('%s: Link auf %s führt ins Leere' % (p, pfad))
            elif anker and datei.endswith('.html') and not re.search(r'id="%s"' % re.escape(anker), open(voll, encoding='utf-8').read()):
                melde('%s: Anker %s#%s fehlt' % (p, pfad, anker))

    # 6. Sitemap und robots
    sitemap = open(os.path.join(WURZEL, 'sitemap.xml'), encoding='utf-8').read()
    for p, s in roh.items():
        if 'name="robots" content="noindex' in s and '<loc>https://raetis.at/%s</loc>' % p in sitemap:
            melde('sitemap.xml: %s ist noindex und steht trotzdem in der Sitemap' % p)
        if 'name="robots" content="noindex' in s or p == '404.html':
            continue
        url = 'https://raetis.at/' + (p[:-10] if p.endswith('index.html') else p)
        if '<loc>%s</loc>' % url not in sitemap:
            melde('sitemap.xml: %s fehlt' % url)
    robots = os.path.join(WURZEL, 'robots.txt')
    if not os.path.exists(robots) or 'Sitemap: https://raetis.at/sitemap.xml' not in open(robots, encoding='utf-8').read():
        melde('robots.txt fehlt oder verweist nicht auf die Sitemap')


def git_show(repo, ref, pfad):
    r = subprocess.run(['git', '-C', repo, 'show', '%s:%s' % (ref, pfad)], capture_output=True, text=True)
    if r.returncode:
        melde('Produkt: %s:%s nicht lesbar (%s)' % (ref, pfad, r.stderr.strip()))
        return ''
    return r.stdout


def pruefe_produkt(produkt, repo, ref):
    v = produkt['version']
    init = git_show(repo, ref, 'produkt/__init__.py')
    m = re.search(r'__version__ = "([^"]+)"', init)
    if not m or m.group(1) != v:
        melde('Produkt %s: __version__=%s, Website nennt %s' % (ref, m and m.group(1), v))
    log = git_show(repo, ref, 'docs/CHANGELOG.md')
    m = re.search(r'^## (\d+\.\d+\.\d+) \((\d{4})-(\d\d)-(\d\d)\)', log, re.M)
    if m:
        datum = '%s.%s.%s' % (m.group(4), m.group(3), m.group(2))
        if m.group(1) != v or datum != produkt['datum']:
            melde('Produkt %s: oberster CHANGELOG-Eintrag %s vom %s, Website: %s vom %s' % (ref, m.group(1), datum, v, produkt['datum']))
    else:
        melde('Produkt %s: kein Versionseintrag im CHANGELOG gefunden' % ref)
    for k in produkt['kernzahlen']:
        text = re.sub(r'\s+', ' ', git_show(repo, ref, k['produkt_datei']))
        if not re.search(k['produkt_muster'], text):
            melde('Kernzahl „%s“: Muster „%s“ nicht in %s:%s – Zahl im Produkt geändert?' % (k['name'], k['produkt_muster'], ref, k['produkt_datei']))
    r = subprocess.run(['git', '-C', repo, 'ls-tree', '--name-only', ref, 'docs/compliance/'], capture_output=True, text=True)
    n = len([z for z in r.stdout.split() if z.endswith('.md') and not z.endswith('README.md')])
    if n != produkt['compliance_vorlagen']:
        melde('Produkt %s: %d Compliance-Vorlagen, produkt.json sagt %d' % (ref, n, produkt['compliance_vorlagen']))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--produkt', help='Pfad zum Produkt-Repo (aio-neu)')
    a.add_argument('--ref', help='Git-Stand im Produkt-Repo (Standard: tag aus produkt.json)')
    arg = a.parse_args()
    produkt = json.load(open(os.path.join(QUELLEN, 'produkt.json'), encoding='utf-8'))
    pruefe_website(produkt)
    if arg.produkt:
        pruefe_produkt(produkt, arg.produkt, arg.ref or produkt['tag'])
    print('%s: %d Abweichung(en), Website-Stand %s' % ('OK' if not fehler else 'NICHT OK', len(fehler), produkt['version']))
    return 1 if fehler else 0


if __name__ == '__main__':
    sys.exit(main())
