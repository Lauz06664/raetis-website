"""Logo horizontal: Runen-R + Schriftzug 'raetis' (Raetis Grotesk 660/104, in Pfade)."""
from rune import rune, pfad, VARIANTEN
from schrift import instanz, text_pfad, tinte

MARK_H = 820.0     # Zeichenhöhe ≈ 1,09 × Oberlänge: Zeichen steht etwas über t/i, Strich (7/40·820 = 144) ≈ Grundstrich der Grotesk 660 (137)
ABSTAND = 240.0    # Tintenabstand Zeichen -> r (Font-Einheiten)
SPERR = -14.0      # -0,014 em wie Schriftzug im Kopf (leicht enger)

_f = {}


def font(w=660):
    if w not in _f:
        _f[w] = instanz(w, 104)
    return _f[w]


def logo(var='B', wght=660, abstand=ABSTAND, rand=0.0, **ueber):
    v = dict(VARIANTEN[var]); v.update(ueber)
    g, i = rune(**v)
    u = MARK_H / 40.0
    x0 = g.bounds[0]
    mark_w = (g.bounds[2] - x0) * u
    d_mark = pfad(g, dx=-x0 * u + rand, dy=-44 * u + MARK_H + rand, s=u, st=0)
    f = font(wght)
    lsb = tinte('r', f)[0]
    tx = rand + mark_w + abstand - lsb
    d_txt, w_txt, _ = text_pfad('raetis', f, 1.0, tx, MARK_H + rand, SPERR)
    s_rb = f['hmtx'][f.getBestCmap()[ord('s')]][0] - tinte('s', f)[2]
    breite = tx + w_txt - s_rb + rand
    hoehe = MARK_H + 2 * rand
    return dict(d_mark=d_mark, d_txt=d_txt, w=breite, h=hoehe, u=u, t_einheiten=v['t'] * u)


def svg(l, fill='currentColor', titel='Raetis', klasse=None, hoehe=None):
    k = f' class="{klasse}"' if klasse else ''
    h = f' height="{hoehe}"' if hoehe else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {l["w"]:.0f} {l["h"]:.0f}"{k}{h} role="img" aria-label="{titel}">'
            f'<path fill="{fill}" d="{l["d_mark"]}"/><path fill="{fill}" d="{l["d_txt"]}"/></svg>')


if __name__ == '__main__':
    import sys
    reihen = []
    for k in VARIANTEN:
        l = logo(k)
        reihen.append(f'<div class="r"><b>{k}</b><span class="d">{svg(l, "#ecebe6", hoehe=60)}{svg(l, "#ecebe6", hoehe=20)}</span>'
                      f'<span class="h">{svg(l, "#161719", hoehe=60)}{svg(l, "#161719", hoehe=20)}</span></div>')
    open(sys.argv[1], 'w').write('''<!doctype html><meta charset=utf-8><style>body{margin:0;background:#161719;color:#b6b5af;font:16px sans-serif;padding:20px}
.r{display:flex;align-items:center;gap:24px;margin:10px 0}.d,.h{display:flex;align-items:center;gap:30px;padding:20px 30px;border-radius:10px}.d{background:#1c1d20}.h{background:#f2f1ec}</style>''' + ''.join(reihen))
