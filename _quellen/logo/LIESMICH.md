# Raetis-Logo: Runen-R

Das Zeichen ist von Hand auf einem 48er-Raster konstruiert (`rune.py`), nicht abgepaust.

- Drei gerade Striche: Stamm, geschlossener Dreiecksbogen, Bein. Überall gleiche Strichstärke 7/48
  (17,5 % der Zeichenhöhe). Das entspricht dem Grundstrich der Raetis Grotesk bei Gewicht 660.
- Ober- und Unterkante des Bogens haben die Steigung 1:2 (26,6°), das Bein steht senkrecht auf der
  Unterkante (2:1, 63,4°). Alle Enden sind waagrecht abgeschnitten.
- Optischer Ausgleich: Die Bogenspitze ragt 0,6 Rastereinheiten über die Fußkante des Beins hinaus.
- 16 px (nur im Favicon): eigene Fassung auf dem 16er-Raster, Stamm genau 2 px, Bogen 30°,
  damit die Punze als Pixel offen bleibt (`KLEIN16`).
- Schriftzug „raetis“: Raetis Grotesk (OFL), Gewicht 660, Breite 104, mit Kerning in Pfade umgewandelt (`schrift.py`).
  Das Zeichen steht auf der Grundlinie und ist 820/1000 em hoch (etwas höher als t/i).

Dateien (erzeugt von `assets_bauen.py`):

| Datei | Zweck |
|---|---|
| `assets/logo/raetis-zeichen.svg` | Zeichen allein, `currentColor` |
| `assets/logo/raetis-logo.svg` | Logo horizontal, `currentColor` |
| `assets/logo/raetis-logo-auf-dunkel.svg` / `-auf-hell.svg` | feste Farben #ecebe6 / #161719 |
| `assets/logo/raetis-app-icon.svg` | App-Icon (Graphit-Kachel) |
| `assets/favicon.svg`, `favicon.ico` (16/32/48) | Favicon |
| `apple-touch-icon.png` (180), `assets/icon-192.png`, `assets/icon-512.png`, `assets/icon-maskable-512.png` | Icons, `site.webmanifest` |
| `_quellen/logo/marke-inline.svg` | wird von `bauen.py` in Kopf und Fuß eingesetzt |

Neu erzeugen (nur nötig, wenn das Logo geändert wird; braucht shapely, fonttools, brotli, Pillow und Google Chrome):

    python3 -m venv /tmp/logo-venv && /tmp/logo-venv/bin/pip install shapely fonttools brotli Pillow
    /tmp/logo-venv/bin/python _quellen/logo/assets_bauen.py && python3 _quellen/bauen.py

`bauen.py` selbst braucht weiterhin nur die Standardbibliothek.
