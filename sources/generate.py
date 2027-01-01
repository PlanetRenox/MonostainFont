# Monostain's glyphs are written in code (glyphs/). This draws them and writes one UFO per style next to this file,
# plus the site's favicon.svg and documentation/chars.txt. build.sh runs it, then gftools builder turns the UFOs into fonts/.
#   python3 sources/generate.py
import math, os, shutil, sys, unicodedata
from functools import cache
from fontTools import agl
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import ufoLib2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from glyphs.core import G, K, UPM, ADV, X, C, A, D, outline, rect
from glyphs import lower, upper, figures, symbols, marks  # register glyphs

MAJOR, MINOR = 1, 101  # Version 1.101
ASC, DESC = 1020, -300
SLANT = 10  # italic angle in degrees
STYLES = [('Regular', 80, 0), ('Bold', 128, 0), ('Italic', 80, SLANT), ('Bold Italic', 128, SLANT)]
URL = 'https://github.com/PlanetRenox/MonostainFont'
COPYRIGHT = 'Dedicated to the public domain by Planet Renox under CC0 1.0 Universal.'
LICENSE = 'This font is dedicated to the public domain under CC0 1.0 Universal. You may use, modify and distribute it for any purpose without permission or attribution.'
FEATURES = '''languagesystem DFLT dflt;
languagesystem latn dflt;

@Above = [{above}];
@Below = [{below}];

lookup dotless {{
    sub i by {dotlessi};
    sub j by {dotlessj};
    sub iogonek by iogonek.dotless;
}} dotless;

# i, j and į lose their dot under an accent
feature ccmp {{
    sub [i j iogonek]' lookup dotless @Above;
    sub [i j]' lookup dotless @Below @Above;
}} ccmp;
'''

name = lambda c: agl.UV2AGL.get(ord(c), f'uni{ord(c):04X}')

def shear(slant):
    """x of a point once the italics lean, around half the x-height so glyphs stay centered"""
    t = math.tan(math.radians(slant))
    return lambda x, y: round(x + t * (y - X / 2))

def notdef(k):
    """Hollow box for characters the font lacks"""
    inner = rect(70 + k.w, k.w, 530 - k.w, C - k.w); inner.reverse()
    out = rect(70, 0, 530, C); out.addPath(inner)
    return out

LINES = (D, 0, X, C, A)  # descender, baseline, x-height, cap height, ascender
snap = lambda p: (p[0], next((m for m in LINES if abs(p[1] - m) <= 2), p[1]))
near = lambda a, b: abs(a[0] - b[0]) <= 2 and abs(a[1] - b[1]) <= 2

def tidy(rec):
    """Merging strokes leaves debris once points land on whole units: points a unit off the baseline, hairline
    segments, points in the middle of a straight edge. Clear it, so each contour is just the shape that was drawn."""
    out, segs = RecordingPen(), None
    for op, pts in rec.value:
        if op == 'moveTo': segs = [('lineTo', (snap(pts[0]),))]  # the closing edge, back to where the contour starts
        elif op == 'qCurveTo' and pts[-1] is None: out.qCurveTo(*map(snap, pts[:-1]), None)  # a ring of curves has no corners to clean
        elif op != 'closePath': segs.append((op, tuple(map(snap, pts))))
        elif not segs: out.closePath()
        else:
            segs.append(segs.pop(0))
            i = 0
            while i < len(segs) and len(segs) > 2:
                (_, a), (op, b), (nop, c) = segs[i - 1], segs[i], segs[(i + 1) % len(segs)]
                a, c = a[-1], c[-1]
                dx, dy, ex, ey = b[-1][0] - a[0], b[-1][1] - a[1], c[0] - b[-1][0], c[1] - b[-1][1]
                if all(near(a, q) for q in b): segs[i - 1] = (segs[i - 1][0], segs[i - 1][1][:-1] + (b[-1],))  # hairline: the edge before it reaches a little further
                elif op == nop == 'lineTo' and dx * ex + dy * ey > 0 and (dx * ey - dy * ex) ** 2 <= ((dx + ex) ** 2 + (dy + ey) ** 2) / 4: pass  # the middle of a straight edge
                else:
                    if op == 'lineTo' and 0 < abs(dx) <= 2 < abs(dy) / 9: segs[i] = (op, ((a[0], b[0][1]),))  # an upright edge leaning a unit: stand it up
                    if op == 'lineTo' and 0 < abs(dy) <= 2 < abs(dx) / 9: segs[i] = (op, ((b[0][0], a[1]),))  # and level a flat one
                    i += 1; continue
                del segs[i]
                i = max(i - 2, 0)
            if segs[-1][0] != 'lineTo': segs.append(('lineTo', (segs[-1][1][-1],)))
            out.moveTo(segs[-1][1][-1])
            for op, pts in segs[:-1]: getattr(out, op)(*pts)
            out.closePath()
            segs = None
    return out

@cache
def glyphs():
    """name -> (character or None, the character its anchors follow, drawing)"""
    return {'.notdef': (None, None, notdef)} | {name(c): (c, c, lambda k, c=c: outline(G[c](k), k)) for c in sorted(G, key=ord)} \
        | {n: (None, c, lambda k, f=f: outline(f(k), k)) for n, (c, f) in marks.EXTRA.items()}

@cache
def drawings(w, slant):
    """Recorded outlines per glyph name, on whole units, outer contours counter-clockwise as UFO wants"""
    k, t, out = K(w), math.tan(math.radians(slant)), {}
    for n, (_, _, f) in glyphs().items():
        p = f(k)
        if slant: p = p.transform(1, 0, t, 1, -t * X / 2, 0)
        p.convertConicsToQuads()
        rec, a = RecordingPen(), AreaPen()
        p.draw(RoundingPen(rec)); rec = tidy(rec); rec.replay(a)
        if a.value < 0:
            r = RecordingPen(); rec.replay(ReverseContourPen(r)); rec = r
        out[n] = rec
    return out

def bounds(rec):
    b = BoundsPen(None); rec.replay(b)
    return b.bounds

@cache
def reach():
    """Highest and lowest point of any glyph in any style: the Windows clipping box, the same for the whole family"""
    ys = [y for _, w, slant in STYLES for rec in drawings(w, slant).values() if (b := bounds(rec)) for y in (b[1], b[3])]
    return max(ASC, math.ceil(max(ys))), max(-DESC, math.ceil(-min(ys)))

def ufo(style, w, slant):
    bold, italic, ps = w > 100, slant != 0, style.replace(' ', '')
    f, sh = ufoLib2.Font(), shear(slant)
    i = f.info
    i.familyName, i.styleName, i.styleMapFamilyName, i.styleMapStyleName = 'Monostain', style, 'Monostain', style.lower()
    i.versionMajor, i.versionMinor, i.unitsPerEm, i.italicAngle = MAJOR, MINOR, UPM, -slant
    i.ascender, i.descender, i.xHeight, i.capHeight = A, D, X, C
    i.copyright, i.openTypeNameLicense, i.openTypeNameLicenseURL = COPYRIGHT, LICENSE, 'https://creativecommons.org/publicdomain/zero/1.0/'
    i.openTypeNameDesigner = i.openTypeNameManufacturer = 'Planet Renox'
    i.openTypeNameDesignerURL = i.openTypeNameManufacturerURL = URL
    i.openTypeNameDescription = 'Monostain is a programmatic monospace font from the Stain family.'
    i.openTypeHeadCreated = '2026/11/07 00:00:00'  # pinned, so rebuilds are byte identical
    i.openTypeHheaAscender, i.openTypeHheaDescender, i.openTypeHheaLineGap = ASC, DESC, 0
    i.openTypeOS2TypoAscender, i.openTypeOS2TypoDescender, i.openTypeOS2TypoLineGap = ASC, DESC, 0
    i.openTypeOS2WinAscent, i.openTypeOS2WinDescent = reach()
    i.openTypeOS2Selection, i.openTypeOS2Type, i.openTypeOS2VendorID = [7, 8], [], 'PLRX'  # use typo metrics, weight/width/slope names only; installable
    i.openTypeOS2WeightClass, i.openTypeOS2WidthClass = 700 if bold else 400, 5
    i.openTypeOS2Panose = [2, 0, 8 if bold else 5, 9, 0, 0, 0, 9 if italic else 2, 0, 0]
    i.postscriptFontName, i.postscriptFullName, i.postscriptIsFixedPitch = f'Monostain-{ps}', f'Monostain {style}', True
    i.postscriptUnderlinePosition, i.postscriptUnderlineThickness = -150, 60
    cats = {}
    for n, rec in drawings(w, slant).items():
        g, (ch, like, _) = f.newGlyph(n), glyphs()[n]
        rec.replay(g.getPen())
        g.width = 0 if ch and unicodedata.category(ch) in ('Mn', 'Zl', 'Zp') else ADV  # accents and separators take no room
        if ch: g.unicodes = [ord(ch)]
        for an, (x, y) in (marks.anchors(like) if like else {}).items(): g.appendAnchor({'name': an, 'x': sh(x, y), 'y': y})
        if g.anchors: cats[n] = 'mark' if g.width == 0 else 'base'
    f.lib['public.glyphOrder'] = list(drawings(w, slant))
    f.lib['public.openTypeCategories'] = cats
    f.lib['public.openTypeMeta'] = {'dlng': ['Latn'], 'slng': ['Latn']}  # designed for and supports Latin
    f.features.text = FEATURES.format(above=' '.join(map(name, marks.ABOVE)), below=' '.join(map(name, marks.BELOW + marks.HOOK)),
                                      dotlessi=name('ı'), dotlessj=name('ȷ'))
    shutil.rmtree(path := f'{HERE}/Monostain-{ps}.ufo', ignore_errors=True)
    f.save(path)

def favicon():
    """Bold m from the font itself, centred white on a dark rounded square"""
    rec, pen = drawings(128, 0)[name('m')], SVGPathPen(None, ntos=lambda v: f'{v:g}' if v == int(v) else f'{v:.1f}')
    rec.replay(TransformPen(pen, (1, 0, 0, -1, 0, 0)))  # font y points up, svg y down
    x0, y0, x1, y1 = bounds(rec)
    cx, cy, s = (x0 + x1) / 2, -(y0 + y1) / 2, max(x1 - x0, y1 - y0) * 1.5
    v = f'{cx - s / 2:.0f} {cy - s / 2:.0f} {s:.0f} {s:.0f}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{v}"><rect x="{cx - s / 2:.0f}" y="{cy - s / 2:.0f}" width="{s:.0f}" height="{s:.0f}" rx="{s * .21:.0f}" fill="#141414"/>'
            f'<path fill="#f7f7f5" d="{pen.getCommands()}"/></svg>\n')

if __name__ == '__main__':
    for style, w, slant in STYLES:
        ufo(style, w, slant)
        print(f'Drew Monostain {style}: {len(G)} characters')
    shown = lambda c: c.isprintable() and not c.isspace() and unicodedata.category(c) != 'Mn'
    open(f'{ROOT}/documentation/chars.txt', 'w').write(''.join(c for c in sorted(G, key=ord) if shown(c)))
    open(f'{ROOT}/favicon.svg', 'w').write(favicon())
