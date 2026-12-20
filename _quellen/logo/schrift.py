"""Schriftzug aus der eigenen Raetis-Grotesk (OFL) in SVG-Pfade umwandeln (fontTools)."""
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

FONT = '/Users/openclawbot/.openclaw/workspace-aioptimizer/raetis-website/assets/fonts/raetis-grotesk.woff2'


def instanz(wght=660, wdth=104):
    return instantiateVariableFont(TTFont(FONT), {'wght': wght, 'wdth': wdth})


def kern(f, a, b):
    if 'GPOS' not in f:
        return 0
    gpos = f['GPOS'].table
    for li in gpos.FeatureList.FeatureRecord:
        if li.FeatureTag != 'kern':
            continue
        for idx in li.Feature.LookupListIndex:
            lk = gpos.LookupList.Lookup[idx]
            subs = lk.SubTable
            for st in subs:
                if lk.LookupType == 9:
                    st = st.ExtSubTable
                if getattr(st, 'LookupType', 2) != 2 and lk.LookupType not in (2, 9):
                    continue
                if not hasattr(st, 'Format') or not hasattr(st, 'Coverage'):
                    continue
                if a not in st.Coverage.glyphs:
                    continue
                if st.Format == 1:
                    ps = st.PairSet[st.Coverage.glyphs.index(a)]
                    for pv in ps.PairValueRecord:
                        if pv.SecondGlyph == b and pv.Value1 is not None:
                            return getattr(pv.Value1, 'XAdvance', 0) or 0
                elif st.Format == 2:
                    c1 = st.ClassDef1.classDefs.get(a, 0)
                    c2 = st.ClassDef2.classDefs.get(b, 0)
                    v = st.Class1Record[c1].Class2Record[c2].Value1
                    if v is not None and getattr(v, 'XAdvance', 0):
                        return v.XAdvance
    return 0


def text_pfad(text, f, groesse=1.0, x=0.0, grundlinie=0.0, sperrung=0.0):
    """Liefert (d, breite, kerninfo). Einheiten: groesse = Skalierung je Font-Einheit; y nach unten.
    sperrung in Font-Einheiten (z. B. -20 = -0,02 em)."""
    gs = f.getGlyphSet(); cmap = f.getBestCmap(); hmtx = f['hmtx']
    namen = [cmap[ord(c)] for c in text]
    pen = SVGPathPen(gs, ntos=lambda v: '%d' % round(v))  # ganze Font-Einheiten (1/1000 em) genügen
    cx = 0.0
    info = []
    for i, n in enumerate(namen):
        tp = TransformPen(pen, (groesse, 0, 0, -groesse, x + cx * groesse, grundlinie))
        gs[n].draw(tp)
        adv = hmtx[n][0]
        k = kern(f, n, namen[i + 1]) if i + 1 < len(namen) else 0
        info.append((n, adv, k))
        cx += adv + k + (sperrung if i + 1 < len(namen) else 0)
    return pen.getCommands(), cx * groesse, info


def tinte(text, f):
    gs = f.getGlyphSet(); cmap = f.getBestCmap()
    n = cmap[ord(text)]; bp = BoundsPen(gs); gs[n].draw(bp); return bp.bounds


if __name__ == '__main__':
    f = instanz()
    d, w, info = text_pfad('raetis', f, 0.05)
    print(w, info, len(d))
