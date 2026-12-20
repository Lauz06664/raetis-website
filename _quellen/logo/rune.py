"""Konstruktion des Raetis-Runen-R auf einem 48er-Raster (y nach unten).

Bauteile (alle als Flächen, gleiche Strichstärke t senkrecht zur Strichrichtung):
  Stamm   : Rechteck x0..x0+t, oben..unten (flach abgeschnitten)
  Bogen   : Dreieck aus Stamm-Außenkante, Oberkante (fällt nach rechts) und Unterkante
            (läuft zurück zum Stamm); Innenraum = Dreieck, um t nach innen versetzt
  Bein    : Parallelogramm im Winkel beta, beginnt an der Bogen-Unterkante,
            unten waagrecht auf der Grundlinie abgeschnitten
Optische Korrektur: die Bogenspitze ragt um `ueber` über die rechte Fußkante des Beins
hinaus, damit Spitze und Fuß gleich weit wirken.
"""
import math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union


def linie_versatz(p, q, d):
    """Gerade durch p,q um d nach links (bezogen auf Richtung p->q, y nach unten: 'links' = (dy,-dx))."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy)
    nx, ny = dy / L, -dx / L
    return (p[0] + nx * d, p[1] + ny * d), (q[0] + nx * d, q[1] + ny * d)


def schnitt(a1, a2, b1, b2):
    x1, y1 = a1; x2, y2 = a2; x3, y3 = b1; x4, y4 = b2
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


def halbebene(p, q, ref):
    """Große Fläche auf der Seite der Geraden p-q, auf der Punkt ref liegt."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy); dx, dy = dx / L, dy / L
    nx, ny = dy, -dx
    if (ref[0] - p[0]) * nx + (ref[1] - p[1]) * ny < 0:
        nx, ny = -nx, -ny
    K = 500
    a = (p[0] - dx * K, p[1] - dy * K); b = (p[0] + dx * K, p[1] + dy * K)
    return Polygon([a, b, (b[0] + nx * K, b[1] + ny * K), (a[0] + nx * K, a[1] + ny * K)])


def rune(t=6.5, oben=4.0, unten=44.0, x0=None, breite=26.0, ober_w=26.565, unter_w=26.565,
         bein_w=None, ueber=0.6):
    """Liefert shapely-Geometrie. Winkel in Grad gegen die Waagrechte.
    ober_w: Oberkante fällt nach rechts; unter_w: Unterkante steigt von Spitze zum Stamm ab (nach links unten).
    bein_w: Beinwinkel (Standard: senkrecht zur Unterkante = 90 - unter_w)."""
    if bein_w is None:
        bein_w = 90 - unter_w
    if x0 is None:
        x0 = (48 - breite) / 2
    sx = x0 + breite  # rechte Grenze = Bogenspitze
    # Außendreieck: obere Ecke = rechte obere Stammecke, Oberkante fällt mit ober_w
    o1 = (x0 + t, oben)
    # Spitze: horizontale Lage sx
    ay = oben + (sx - o1[0]) * math.tan(math.radians(ober_w))
    apex = (sx, ay)
    # Unterkante: von Spitze nach links unten bis zur Stamm-Innenkante
    yb = ay + (sx - (x0 + t)) * math.tan(math.radians(unter_w))
    o3 = (x0 + t, yb)
    # Spitze mit Oberkante bis zur Stammaußenkante verlängert (damit Stammkopf flach bleibt)
    aussen = Polygon([(x0, oben), o1, apex, o3, (x0, yb)])
    # Innenraum: Oberkante um t nach unten, Unterkante um t nach oben, linke Seite = Stamm-Innenkante
    oi1, oi2 = linie_versatz(apex, o1, t)  # Richtung apex->o1 ist nach links; 'links' davon = unten
    ui1, ui2 = linie_versatz(o3, apex, t)  # Richtung o3->apex; links = oben
    sa, sb = (x0 + t, -100), (x0 + t, 100)
    i1 = schnitt(oi1, oi2, sa, sb)
    i2 = schnitt(oi1, oi2, ui1, ui2)
    i3 = schnitt(ui1, ui2, sa, sb)
    innen = Polygon([i1, i2, i3])
    bogen = aussen.difference(innen)
    stamm = box(x0, oben, x0 + t, unten)
    # Bein: rechte Kante läuft durch (fuss_r, unten); Fuß reicht bis Spitze - ueber
    fuss_r = sx - ueber
    b = math.radians(bein_w)
    # Rechte Beinkante
    r_a = (fuss_r + 20 * math.cos(b), unten + 20 * math.sin(b))
    r_b = (fuss_r - 60 * math.cos(b), unten - 60 * math.sin(b))
    l_a, l_b = linie_versatz(r_a, r_b, t)  # Richtung nach links oben; Versatz nach links-unten-Seite
    bein = Polygon([r_a, r_b, l_b, l_a])
    # Bein endet an der Bogen-Unterkante (Außenlinie), wird darüber abgeschnitten
    bein = bein.intersection(Polygon([(-100, unten), (100, unten), (100, -100), (-100, -100)]))
    # Abschneiden oberhalb der Außen-Unterkante: Halbebene unterhalb Linie o3-apex verlängert
    ui_halb = halbebene(ui1, ui2, (x0 + t, unten))
    bein = bein.intersection(ui_halb).difference(innen)
    form = unary_union([stamm, bogen, bein]).buffer(0)
    info = dict(t=t, apex=apex, yb=yb, ay=ay, x0=x0, sx=sx, ober_w=ober_w, unter_w=unter_w, bein_w=bein_w,
                innen=[i1, i2, i3], aussen=[(x0, oben), o1, apex, o3, (x0, yb)])
    return form, info


def zahl(v, st=2):
    s = ('%.*f' % (st, v)).rstrip('0').rstrip('.') if st else '%d' % round(v)
    return '0' if s in ('-0', '') else s


def pfad(geom, dx=0, dy=0, s=1.0, st=2):
    """SVG-Pfad (nur gerade Kanten); doppelte und kollineare Punkte werden entfernt."""
    polys = [geom] if geom.geom_type == 'Polygon' else list(geom.geoms)
    teile = []
    for p in polys:
        for ring in [p.exterior] + list(p.interiors):
            pts = [(q[0] * s + dx, q[1] * s + dy) for q in list(ring.coords)[:-1]]
            n = len(pts); sauber = []
            for i in range(n):
                a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
                kreuz = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
                if abs(kreuz) > 1e-6 * max(1.0, s * s):
                    sauber.append(b)
            teile.append('M' + ' '.join('%s %s' % (zahl(x, st), zahl(y, st)) for x, y in sauber) + 'Z')
    return ''.join(teile)


VARIANTEN = {
    'A': dict(t=6.0, ober_w=26.565, unter_w=26.565, breite=30),             # Steigung 1:2, Bein ⟂ Unterkante (63,4°), schlanker
    'B': dict(t=7.0, ober_w=26.565, unter_w=26.565, breite=30),             # wie A, kräftig (≈ Stamm der Grotesk bei 660)
    'C': dict(t=7.0, ober_w=30, unter_w=30, breite=29),                     # gleichseitiger Bogen (60°), Bein 60°
    'D': dict(t=7.0, ober_w=21.8, unter_w=33.69, bein_w=56.31, breite=31),  # vorlagennah: flache Ober-, steilere Unterkante (2:3), Bein ⟂
}

GEWAEHLT = 'B'

# Eigene Fassung für 16 px (Favicon): Raster 16, Stamm genau 2 px auf ganzen Pixeln,
# Bogen steiler (30°) und damit höher, damit die Punze bei 16 px als dunkles Pixel offen bleibt.
KLEIN16 = dict(t=2.0, oben=3.0, unten=13.0, x0=4.0, breite=8.0, ober_w=30, unter_w=30, ueber=0.25)

if __name__ == '__main__':
    for k, v in VARIANTEN.items():
        g, i = rune(**v)
        print(k, round(g.area, 1), g.geom_type, 'Spitze', [round(c, 2) for c in i['apex']], 'yb', round(i['yb'], 2), g.bounds)
