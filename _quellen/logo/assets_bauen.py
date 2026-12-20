#!/usr/bin/env python3
"""Erzeugt alle Logo-Dateien der Website aus der Konstruktion in rune.py.

Braucht (nur zum Neubauen des Logos, nicht für bauen.py): shapely, fonttools, brotli, Pillow,
dazu Google Chrome zum Rastern der PNG/ICO-Dateien.
Aufruf im Repository-Ordner:  python _quellen/logo/assets_bauen.py
"""
import os, subprocess, sys, tempfile, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rune import rune, pfad, VARIANTEN, GEWAEHLT, KLEIN16, zahl
import logo as L

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(WURZEL, 'assets')
LOGO = os.path.join(A, 'logo')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

GRAPHIT = '#161719'   # --bg
HELL = '#ecebe6'      # --text (hellste Textfarbe der Website)

os.makedirs(LOGO, exist_ok=True)


def schreib(pfad_, text):
    with open(pfad_, 'w', encoding='utf-8') as f:
        f.write(text)
    print('  ', os.path.relpath(pfad_, WURZEL))


# --- Zeichen -------------------------------------------------------------------------------
G, INFO = rune(**VARIANTEN[GEWAEHLT])
D48 = pfad(G)


def zeichen_svg(fill='currentColor'):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" role="img" aria-label="Raetis">'
            f'<path fill="{fill}" d="{D48}"/></svg>\n')


def zeichen_in(px, hoehe, dx=0.0, dy=0.0, params=None):
    """Pfad des Zeichens skaliert auf Kachelgröße px, Zeichenhöhe hoehe, mittig (+ optische Verschiebung)."""
    if params:
        g, _ = rune(**params)
        return pfad(g)
    s = hoehe / 40.0
    x0, y0, x1, y1 = G.bounds
    ox = (px - (x1 - x0) * s) / 2 - x0 * s + dx
    oy = (px - (y1 - y0) * s) / 2 - y0 * s + dy
    return pfad(G, dx=ox, dy=oy, s=s)


def kachel_svg(px, rx, hoehe, randlos=False, params=None, dx=0.0):
    r = '' if randlos else f' rx="{zahl(rx)}"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {px} {px}" width="{px}" height="{px}">'
            f'<rect width="{px}" height="{px}"{r} fill="{GRAPHIT}"/>'
            f'<path fill="{HELL}" d="{zeichen_in(px, hoehe, dx=dx, params=params)}"/></svg>\n')


# Optische Mitte: Stamm ist schwer, Spitze/Fuß laufen aus -> Zeichen 2 % nach rechts
DX = 0.02

APP = kachel_svg(512, 112, 300, dx=512 * DX)               # App-Icon (abgerundet)
MASK = kachel_svg(512, 0, 236, randlos=True, dx=512 * DX)   # maskierbar: Zeichen in der sicheren Zone (80 %)
APPLE = kachel_svg(180, 0, 104, randlos=True, dx=180 * DX)  # iOS rundet selbst ab
FAV32 = kachel_svg(32, 7, 20, dx=0.5)                       # favicon.svg (32er Raster)
FAV16 = kachel_svg(16, 3.5, 0, params=KLEIN16)              # eigene, gerasterte 16-px-Fassung


def favicon_svg():
    """favicon.svg: 32er-Zeichnung; wird das Icon mit höchstens 24 px gezeichnet (Tab ohne Retina),
    schaltet eine Media-Query auf die gerasterte 16-px-Fassung (×2 auf das 32er-Raster) um.
    Kein prefers-color-scheme nötig: die Graphit-Kachel trägt auf hellen wie dunklen Tableisten."""
    g16, _ = rune(**KLEIN16)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
            f'<style>.k{{display:none}}@media (max-width:24px){{.g{{display:none}}.k{{display:inline}}}}</style>'
            f'<rect width="32" height="32" rx="7" fill="{GRAPHIT}"/>'
            f'<path class="g" fill="{HELL}" d="{zeichen_in(32, 20, dx=0.5)}"/>'
            f'<path class="k" fill="{HELL}" d="{pfad(g16, s=2)}"/></svg>\n')


def bauen():
    print('Logo-Dateien:')
    schreib(os.path.join(LOGO, 'raetis-zeichen.svg'), zeichen_svg())
    l = L.logo(GEWAEHLT)
    schreib(os.path.join(LOGO, 'raetis-logo.svg'), L.svg(l) + '\n')
    schreib(os.path.join(LOGO, 'raetis-logo-auf-dunkel.svg'), L.svg(l, HELL) + '\n')
    schreib(os.path.join(LOGO, 'raetis-logo-auf-hell.svg'), L.svg(l, GRAPHIT) + '\n')
    schreib(os.path.join(LOGO, 'raetis-app-icon.svg'), APP)
    schreib(os.path.join(A, 'favicon.svg'), favicon_svg())
    # Inline-Fassung für bauen.py (currentColor, Klasse für das Zeichen)
    inline = (f'<svg class="marke-logo" viewBox="0 0 {l["w"]:.0f} {l["h"]:.0f}" aria-hidden="true">'
              f'<path class="marke-zeichen" fill="currentColor" d="{l["d_mark"]}"/>'
              f'<path fill="currentColor" d="{l["d_txt"]}"/></svg>')
    schreib(os.path.join(WURZEL, '_quellen', 'logo', 'marke-inline.svg'), inline + '\n')
    schreib(os.path.join(WURZEL, 'site.webmanifest'), json.dumps({
        'name': 'Raetis', 'short_name': 'Raetis', 'lang': 'de-AT', 'start_url': '/', 'display': 'browser',
        'background_color': GRAPHIT, 'theme_color': GRAPHIT,
        'icons': [{'src': '/assets/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                  {'src': '/assets/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                  {'src': '/assets/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]},
        ensure_ascii=False, indent=2) + '\n')
    raster()


def png(svg, px, ziel, tmp):
    """SVG in Chrome bei Gerätefaktor 1 rastern (transparenter Grund), dann zuschneiden."""
    from PIL import Image
    h = os.path.join(tmp, 'r.html')
    open(h, 'w').write(f'<!doctype html><style>html,body{{margin:0;background:transparent}}svg{{display:block}}</style>{svg}')
    roh = os.path.join(tmp, 'r.png')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--default-background-color=00000000', f'--window-size={max(px, 600)},{max(px, 600)}',
                    f'--screenshot={roh}', f'--user-data-dir={tmp}/prof', 'file://' + h],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    im = Image.open(roh).convert('RGBA').crop((0, 0, px, px))
    if ziel:
        im.save(ziel, optimize=True)
        print('  ', os.path.relpath(ziel, WURZEL))
    return im


def raster():
    with tempfile.TemporaryDirectory() as tmp:
        png(APPLE, 180, os.path.join(WURZEL, 'apple-touch-icon.png'), tmp)
        png(kachel_svg(192, 42, 112, dx=192 * DX), 192, os.path.join(A, 'icon-192.png'), tmp)
        png(APP, 512, os.path.join(A, 'icon-512.png'), tmp)
        png(MASK, 512, os.path.join(A, 'icon-maskable-512.png'), tmp)
        i16 = png(FAV16, 16, None, tmp)
        i32 = png(FAV32, 32, None, tmp)
        i48 = png(kachel_svg(48, 10.5, 30, dx=0.5), 48, None, tmp)
        for n, im in (('16', i16), ('32', i32), ('48', i48)):
            im.save(os.path.join(tmp, f'f{n}.png'))
        ico = os.path.join(WURZEL, 'favicon.ico')
        i48.save(ico, format='ICO', sizes=[(16, 16), (32, 32), (48, 48)], append_images=[i16, i32])
        print('  ', os.path.relpath(ico, WURZEL))
        # Kontrollbilder für die Vorschau
        aus = os.environ.get('LOGO_VORSCHAU')
        if aus:
            for n, im in (('16', i16), ('32', i32), ('48', i48)):
                im.save(os.path.join(aus, f'favicon-{n}.png'))


if __name__ == '__main__':
    bauen()
