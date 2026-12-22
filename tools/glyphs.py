#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""glyphs.py <directory with InterDisplay-Medium.otf and InterDisplay-SemiBold.otf> - tools/glyphs.json, the outlines of the
letters that tools/charts.py writes the words of the pictures with: a picture shows the same type to everybody, with the font on
the machine or without it, and needs no font of anybody.

Run by hand, once, and again only when a picture needs a letter that is not in LETTERS or FIGURES (charts.py says so). Needs
fontTools and the font Inter 4 (https://github.com/rsms/inter, the package fonts-inter of Debian and Ubuntu); charts.py itself
needs neither. glyphs.json is a Modified Version of the font in the words of its licence, the SIL Open Font License 1.1, and
stays under it: tools/glyphs-OFL.txt.
"""
import json
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

FIGURES = "0123456789,.\u00a0\u2013"
LETTERS = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz\u0410\u0411\u0412\u0413\u0414\u0415\u0401\u0416\u0417\u0418\u0419\u041a\u041b\u041c\u041d\u041e\u041f\u0420\u0421"
           "\u0422\u0423\u0424\u0425\u0426\u0427\u0428\u0429\u042a\u042b\u042c\u042d\u042e\u042f\u0430\u0431\u0432\u0433\u0434\u0435\u0451\u0436\u0437\u0438\u0439\u043a\u043b\u043c\u043d\u043e\u043f\u0440\u0441"
           "\u0442\u0443\u0444\u0445\u0446\u0447\u0448\u0449\u044a\u044b\u044c\u044d\u044e\u044f0123456789 \u00a0,.:;%+-\u2013\u2014\u00d7()/")
STYLES = {"500": ("InterDisplay-Medium.otf", LETTERS), "600": ("InterDisplay-SemiBold.otf", FIGURES)}


def path(glyphs, name):
    """The outline as the d of an SVG path, relative, in units of the font (y up)."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    out, at, start = [], (0, 0), (0, 0)

    def step(op, points):
        nonlocal at
        s = ""
        for x, y in points:
            for v in (round(x) - at[0], round(y) - at[1]):
                s += str(v) if not s or v < 0 else " " + str(v)
        at = (round(points[-1][0]), round(points[-1][1]))
        out.append(op + s)

    for op, args in pen.value:
        if op == "moveTo":
            step("m", args)
            start = at
        elif op == "lineTo":
            step("l", args)
        elif op == "curveTo":
            assert len(args) == 3
            # three points of one curve, all from where it begins
            begin, s = at, ""
            for x, y in args:
                for v in (round(x) - begin[0], round(y) - begin[1]):
                    s += str(v) if not s or v < 0 else " " + str(v)
            at = (round(args[-1][0]), round(args[-1][1]))
            out.append("c" + s)
        elif op in ("closePath", "endPath"):
            out.append("z")
            at = start
        else:
            sys.exit("glyphs.py: %s in %s" % (op, name))
    return "".join(out)


def kerning(font):
    """A function of two glyph names: how much the second comes nearer (GPOS, kern)."""
    gpos = font["GPOS"].table
    lookups = sorted({i for f in gpos.FeatureList.FeatureRecord if f.FeatureTag == "kern" for i in f.Feature.LookupListIndex})

    def value(a, b):
        total = 0
        for i in lookups:
            for st in gpos.LookupList.Lookup[i].SubTable:
                st = st.ExtSubTable if st.LookupType == 9 else st
                if st.LookupType != 2 or a not in st.Coverage.glyphs:
                    continue
                if st.Format == 1:
                    r = [x for x in st.PairSet[st.Coverage.glyphs.index(a)].PairValueRecord if x.SecondGlyph == b]
                    if not r:
                        continue
                    v = r[0].Value1
                else:
                    v = st.Class1Record[st.ClassDef1.classDefs.get(a, 0)].Class2Record[st.ClassDef2.classDefs.get(b, 0)].Value1
                total += getattr(v, "XAdvance", 0) or 0
                break
        return total
    return value


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = {"about": "The outlines of Inter Display (Medium 500, SemiBold 600) for tools/charts.py, taken by tools/glyphs.py. Copyright 2016 The Inter Project Authors "
                    "(https://github.com/rsms/inter), SIL Open Font License 1.1: tools/glyphs-OFL.txt"}
    for weight, (file, letters) in STYLES.items():
        font = TTFont(os.path.join(sys.argv[1], file))
        cmap, glyphs, kern = font.getBestCmap(), font.getGlyphSet(), kerning(font)
        out["version"], out["em"], out["cap"] = font["name"].getDebugName(5), font["head"].unitsPerEm, font["OS/2"].sCapHeight
        g = {}
        for c in letters:
            n = cmap[ord(c)]
            b = BoundsPen(glyphs)
            glyphs[n].draw(b)
            # how far to the next letter; the ink: from the left to the right, from below to above; the outline
            g[c] = [glyphs[n].width] + [round(b.bounds[i]) if b.bounds else 0 for i in (0, 2, 1, 3)] + [path(glyphs, n)]
        k = {a + b: v for a in letters for b in letters for v in [kern(cmap[ord(a)], cmap[ord(b)])] if v}
        out[weight] = {"glyphs": g, "kern": k}
        print("%s: %d letters, %d pairs" % (file, len(g), len(k)))
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "glyphs.json")
    with open(p, "w", encoding="utf-8") as f:
        f.write("{\n%s\n}\n" % ",\n".join('"%s": %s' % (k, json.dumps(v, ensure_ascii=False)) if not isinstance(v, dict) else '"%s": {"glyphs": {\n%s\n}, "kern": %s}' % (
            k, ",\n".join("%s: %s" % (json.dumps(c, ensure_ascii=False), json.dumps(x, ensure_ascii=False)) for c, x in v["glyphs"].items()), json.dumps(v["kern"], ensure_ascii=False)) for k, v in out.items()))
    print("%s: %d bytes, %s" % (p, os.path.getsize(p), out["version"]))


if __name__ == "__main__":
    main()
