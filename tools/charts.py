#!/usr/bin/env python3
# Copyright (c) aZsupport.com, https://azsupport.com (BSD-2-Clause)
"""charts.py - the charts of the pages, drawn from the tables of facts/ (tools/facts.py): charts/<name>-<en|ru>-<light|dark>.svg
for a wide page and the same with -narrow for a phone, and their places in README.md and README.ru.md (from <!--chart:NAME-->
to <!--/chart-->: the pictures with a text of their numbers for who does not see them).

  python3 -I tools/charts.py                 all of them again
  python3 -I tools/charts.py --check         1 when a chart or a page is not as the tables are (nothing written)
  python3 -I tools/charts.py --palette azsupport --out <directory> [--name <chart>]
                                             the same charts in the colours of azsupport.com, for the page of it

Bars begin at zero. The packages of the distribution are gray, ours in one colour, the same in every chart; what both load
alike (glibc) has a third colour, and stands first in both bars. Python alone.
"""
import argparse
import html
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts  # noqa: E402

ROOT = facts.ROOT
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
# text: the ink of names and values; soft: of the rest; grid, base: the lines; his: the distribution; ours; both: what is the
# same on both sides. The pages are white and #0d1117 (GitHub and deb.azsupport.dev), the three colours stand 3:1 against them
# and apart for the colour-blind
PALETTES = {
    "github": {"light": {"text": "#1f2328", "soft": "#59636e", "grid": "#e4e8ec", "base": "#afb8c1", "his": "#8c959f", "ours": "#0969da", "both": "#bf8700"},
               "dark": {"text": "#f0f6fc", "soft": "#9198a1", "grid": "#262c36", "base": "#4a525c", "his": "#6e7681", "ours": "#4493f8", "both": "#c69026"}},
    "azsupport": {"light": {"text": "#1a1a1a", "soft": "#595959", "grid": "#e2e2e2", "base": "#aaaaaa", "his": "#8f8f8f", "ours": "#b5010f", "both": "#0a6fc2"},
                  "dark": {"text": "#f2f2f2", "soft": "#a6a6a6", "grid": "#2e2e2e", "base": "#555555", "his": "#9c9c9c", "ours": "#f0525a", "both": "#3b82f6"}},
}
# the width of a letter in parts of the size (Arial; the letters not here: 0.56), and a reserve for wider fonts
NARROW = {**dict.fromkeys("ijl.,:;|!'", .26), **dict.fromkeys(" frtI()-/", .33), **dict.fromkeys("mwMWшщжюфмыЖШЩЮФМЫ—", .82),
          **dict.fromkeys("ABCDEFGHKNOPQRSTUVXYZАБВГДЕЗИКЛНОПРСТУХЦЧЯ", .7), **dict.fromkeys("гтскзхуГ", .5)}
RESERVE = 1.08


def width(text, size, bold=False):
    return sum(NARROW.get(c, .56) for c in text) * size * RESERVE * (1.06 if bold else 1)


def number(v, lang, digits=0):
    s = "{:,.{}f}".format(v, digits)
    return s if lang == "en" else s.replace(",", "\u00a0").replace(".", ",")


def wrap(text, size, room, bold=False):
    lines, line = [], ""
    for word in text.split(" "):
        t = (line + " " + word).strip()
        if line and width(t, size, bold) > room:
            lines.append(line)
            line = word
        else:
            line = t
    return lines + [line]


def ticks(top):
    """Round steps of the scale, three to five of them, the last not under the largest value."""
    for step in (x * 10 ** e for e in range(-3, 9) for x in (1, 2, 2.5, 5)):
        if top <= step * 4:
            n = 1
            while step * n < top:
                n += 1
            return [step * i for i in range(n + 1)]


class Svg:
    def __init__(self, w, pal, title, desc):
        self.w, self.h, self.pal, self.out, self.title, self.desc = w, 0, pal, [], title, desc

    def text(self, x, y, s, size, fill="text", bold=False, anchor="start"):
        self.out.append('<text x="%.1f" y="%.1f" font-size="%s" fill="%s"%s%s>%s</text>' % (
            x, y, size, self.pal[fill], ' font-weight="600"' if bold else "", ' text-anchor="%s"' % anchor if anchor != "start" else "", html.escape(s, quote=False)))

    def line(self, x1, y1, x2, y2, stroke):
        self.out.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s"/>' % (x1, y1, x2, y2, self.pal[stroke]))

    def bar(self, x, y, w, h, fill):
        """A bar from the base line x: square there, its end rounded."""
        r = min(4, w / 2, h / 2)
        self.out.append('<path d="M%.1f %.1fh%.2fa%.2f %.2f 0 0 1 %.2f %.2fv%.2fa%.2f %.2f 0 0 1 -%.2f %.2fh-%.2fz" fill="%s"/>' % (
            x, y, max(w - r, 0), r, r, r, r, h - 2 * r, r, r, r, r, max(w - r, 0), self.pal[fill]))

    def block(self, x, y, w, h, fill):
        """The first part of a bar of two: square on both sides."""
        self.out.append('<path d="M%.1f %.1fh%.2fv%.2fh-%.2fz" fill="%s"/>' % (x, y, w, h, w, self.pal[fill]))

    def swatch(self, x, y, fill):
        self.out.append('<rect x="%.1f" y="%.1f" width="12" height="12" rx="3" fill="%s"/>' % (x, y, self.pal[fill]))

    def done(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" font-family="%s">\n<title>%s</title>\n<desc>%s</desc>\n%s\n</svg>\n'
                % (self.w, self.h, self.w, self.h, html.escape(FONT, quote=True), html.escape(self.title), html.escape(self.desc), "\n".join(self.out)))


def bars(c, lang, pal, narrow):
    """A chart of pairs of bars: c = {title, legend: (his, ours), note, panels: [{title, unit, digits, rows: [(name, his,
    ours)]}]}, one or two panels on one line of names; on a phone one under the other, the names over their bars. With
    part = "of them %s in ...": his and ours are (all, the part both have alike), and the legend has a third name."""
    w = 400 if narrow else 840
    s = Svg(w, pal, c["title"], describe(c, lang))
    y = 0
    for x in wrap(c["title"], 16, w, True):
        y += 21
        s.text(0, y - 4, x, 16, bold=True)
    # the legend: on one line where it fits
    x, y = 0, y + 9
    for fill, name in zip(("his", "ours", "both"), c["legend"]):
        need = 18 + width(name, 13)
        if x and x + need > w:
            x, y = 0, y + 20
        s.swatch(x, y, fill)
        s.text(x + 18, y + 11, name, 13, "soft")
        x += need + 22
    y += 12
    th, pair, gap = 16, 2, 20
    names = max(width(r[0], 14) for p in c["panels"] for r in p["rows"]) + 14
    n = len(c["panels"])
    whole = lambda v: v[0] if isinstance(v, tuple) else v
    said_ = lambda v, p: number(whole(v), lang, p.get("digits", 0)) + (p.get("suffix") or "")
    part = lambda v: c["part"] % number(v[1], lang) if isinstance(v, tuple) and v[1] else ""
    long = lambda v, p: width(said_(v, p), 14, True) + width(part(v), 13)
    room = lambda p: max(long(v, p) for r in p["rows"] for v in r[1:] if v is not None) + 10
    cols = [(names, w - names)] if n == 1 else [(names + i * ((w - names + 28) / n), (w - names + 28) / n - 28) for i in range(n)]
    top = y
    for i, p in enumerate(c["panels"]):
        x0, pw = (0, w) if narrow else cols[i]
        y = y if narrow else top
        if p.get("title"):
            y += 24
            s.text(x0, y, p["title"], 13, bold=True)
            y += 10
        else:
            y += 14
        scale = ticks(max(whole(v) for r in p["rows"] for v in r[1:] if v is not None))
        bw = pw - room(p)
        k = bw / scale[-1]
        g = 20 if narrow else 0
        plot = len(p["rows"]) * (g + 2 * th + pair) + (len(p["rows"]) - 1) * (gap - (6 if narrow else 0))
        behind, y0, labels = len(s.out), y - 4, []
        for name, his, ours in p["rows"]:
            if narrow:
                s.text(0, y + 13, name, 14)
                y += g
            elif i == 0:
                s.text(0, y + th + 6, name, 14)
            for v, fill in ((his, "his"), (ours, "ours")):
                if v is None:
                    s.text(x0 + 6, y + th - 3.5, c["none"], 13, "soft")
                else:
                    at, w1 = x0 + (0 if narrow else .5), max(whole(v) * k, 1.5)
                    if isinstance(v, tuple) and v[1]:
                        # the part both have alike first, a gap of 2, the rest; nothing under 2 wide, or it is not seen
                        w2 = max(v[1] * k, 2)
                        rest = 0 if v[0] == v[1] else max(w1 - w2 - 2, 2)
                        w1 = w2 + 2 + rest if rest else w2
                        if rest:
                            s.block(at, y, w2, th, "both")
                            s.bar(at + w2 + 2, y, rest, th, fill)
                        else:
                            s.bar(at, y, w2, th, "both")
                    else:
                        s.bar(at, y, w1, th, fill)
                    t = said_(v, p)
                    s.text(x0 + w1 + 8, y + th - 3, t, 14, bold=fill == "ours")
                    if part(v):
                        s.text(x0 + w1 + 8 + width(t, 14, fill == "ours") / RESERVE, y + th - 3, part(v), 13, "soft")
                    labels.append((x0 + w1 + 4, x0 + w1 + 12 + long(v, p), y - 1, y + th + 1))
                y += th + (pair if fill == "his" else 0)
            y += gap - (6 if narrow else 0)
        y -= gap - (6 if narrow else 0)
        if not narrow:
            # the lines of the scale behind the bars, open where a number stands
            front, s.out = s.out[behind:], s.out[:behind]
            for t in scale:
                x, at = x0 + t * k + .5, y0
                for _, _, a, b in sorted((l for l in labels if l[0] < x < l[1]), key=lambda l: l[2]):
                    s.line(x, at, x, a, "grid")
                    at = b
                s.line(x, at, x, y0 + plot + 10, "base" if t == 0 else "grid")
            s.out += front
            for t in scale:
                s.text(x0 + t * k, y + 21, number(t, lang, 1 if scale[1] % 1 else 0), 12, "soft", anchor="middle" if t else "start")
            y += 24
        else:
            y += 8
    for x in wrap(c["note"], 12, w):
        y += 18
        s.text(0, y + 2, x, 12, "soft")
    s.h = int(y + 8)
    return s.done()


def describe(c, lang):
    """The numbers of a chart in words."""
    out = []
    for p in c["panels"]:
        rows = []
        for name, his, ours in p["rows"]:
            v = [c["none"] if x is None else number(x[0] if isinstance(x, tuple) else x, lang, p.get("digits", 0)) + (p.get("suffix") or "") +
                 (c["part"] % number(x[1], lang) if isinstance(x, tuple) and x[1] else "") for x in (his, ours)]
            rows.append("%s — %s, %s — %s" % (c["legend"][0], v[0], c["legend"][1], v[1]) if not rows and p is c["panels"][0] else "%s, %s" % (v[0], v[1]))
            rows[-1] = "%s: %s" % (name, rows[-1])
        out.append(((p["title"] + ": ") if p.get("title") else "") + "; ".join(rows))
    return ". ".join(out) + "."


# --- the charts -----------------------------------------------------------------------------------

def day(iso):
    return "%s.%s.%s" % (iso[8:10], iso[5:7], iso[:4])


def said(lang, en, ru):
    return en if lang == "en" else ru


def cve(lang):
    d = facts.cve()
    if not any(d[s]["distribution"]["open"] for s in d):
        return None
    when = day({r["what"]: r["value"] for r in facts.table("cve/points")}["counted"])
    return {
        "title": said(lang, "Known vulnerabilities (CVE) still open in ffmpeg, ImageMagick and every library they load",
                      "Известные уязвимости (CVE), ещё открытые в ffmpeg, ImageMagick и каждой библиотеке, которую они грузят"),
        "legend": said(lang, ("the packages of Ubuntu and Debian", "the packages of this site", "glibc of the system, the same for both"),
                       ("пакеты Ubuntu и Debian", "пакеты этого сайта", "glibc системы, одна и та же для обоих")),
        "none": "", "part": said(lang, ", %s of them in glibc", ", из них %s в glibc"),
        "note": said(lang, "Counted on %s by the data of Canonical and the security tracker of Debian; Ubuntu without a Pro subscription." % when,
                     "Подсчёт %s по данным Canonical и трекера безопасности Debian; Ubuntu — без подписки Pro." % when),
        "panels": [{"rows": [(facts.LABEL[s],) + tuple((len(d[s][x]["open"]), len(d[s][x]["glibc"])) for x in ("distribution", "azsupport")) for s in d]}]}


def libraries(lang):
    d = facts.files()
    if not any(d[s]["distribution"]["both"]["libraries"] for s in d):
        return None
    when, n = measured("facts"), facts.inside()
    row = lambda k: [(facts.LABEL[s], d[s]["distribution"]["both"][k], d[s]["azsupport"]["both"][k]) for s in d]
    return {
        "title": said(lang, "Libraries and modules that ffmpeg and ImageMagick load", "Библиотеки и модули, которые грузят ffmpeg и ImageMagick"),
        "legend": said(lang, ("the packages of Ubuntu and Debian", "the packages of this site"), ("пакеты Ubuntu и Debian", "пакеты этого сайта")),
        "none": "",
        "note": said(lang, "ldd and readelf on clean systems with every update, %s. The packages of this site load only libraries of the system itself; %d more are built into the programs and are renewed with the packages." % (when, n),
                     "ldd и readelf на чистых системах со всеми обновлениями, %s. Пакеты этого сайта грузят только библиотеки самой системы; ещё %d вшиты в программы и обновляются вместе с пакетами." % (when, n)),
        "panels": [{"title": said(lang, "loaded", "грузится"), "rows": row("libraries")},
                   {"title": said(lang, "of them without full RELRO (BIND_NOW)", "из них без полного RELRO (BIND_NOW)"), "rows": row("nonow")}]}


def installs(lang):
    d = facts.install()
    if not any(d[s]["distribution"] for s in d):
        return None
    when = measured("facts")
    return {
        "title": said(lang, "What apt-get install of ffmpeg and ImageMagick brings to a clean server", "Что apt-get install ffmpeg и ImageMagick приносит на чистый сервер"),
        "legend": said(lang, ("ffmpeg imagemagick of Ubuntu and Debian", "azsupport-ffmpeg azsupport-imagemagick7"), ("ffmpeg imagemagick из Ubuntu и Debian", "azsupport-ffmpeg azsupport-imagemagick7")),
        "none": "",
        "note": said(lang, "As apt does it by default, %s." % when, "Так, как apt ставит по умолчанию, %s." % when),
        "panels": [{"title": said(lang, "packages", "пакетов"), "rows": [(facts.LABEL[s], d[s]["distribution"]["both"][0], d[s]["azsupport"]["both"][0]) for s in d]},
                   {"title": said(lang, "MB on the disk", "МБ на диске"), "rows": [(facts.LABEL[s], d[s]["distribution"]["both"][2] / 1e6, d[s]["azsupport"]["both"][2] / 1e6) for s in d]}]}


def manticore(lang):
    d = facts.manticore()
    if not any("software" in d[s] and "32" in d[s] for s in d):
        return None
    when = measured("facts")
    row = lambda i: [(facts.LABEL[s], d[s]["software"][i] / 1e6, d[s]["32"][i] / 1e6) for s in d]
    return {
        "title": said(lang, "Manticore Search 32: the size of the packages", "Manticore Search 32: размер пакетов"),
        "legend": said(lang, ("manticore of Manticore Software", "azsupport-manticore32 with its columnar libraries"), ("manticore от Manticore Software", "azsupport-manticore32 с колоночными библиотеками")),
        "none": "",
        "note": said(lang, "%s. That of Manticore Software also holds Buddy, its PHP, backup and load, which are not packaged here." % when,
                     "%s. В пакете Manticore Software есть ещё Buddy, PHP для него, backup и load — здесь их нет." % when),
        "panels": [{"title": said(lang, "to download, MB", "скачать, МБ"), "rows": row(0)}, {"title": said(lang, "on the disk, MB", "на диске, МБ"), "rows": row(1)}]}


def measured(part):
    """The day of a part of the measurements (the last one of its systems)."""
    return day(max(r["value"] for r in facts.table("systems") if r["part"] == part and r["key"] == "measured"))


CHARTS = [("cve", cve), ("libraries", libraries), ("install", installs), ("manticore", manticore)]


# --- the files and the pages ----------------------------------------------------------------------

def picture(name, lang, alt):
    """The place of a chart in a page: the picture for the width and the theme of who looks at it."""
    f = lambda theme, narrow: "charts/%s-%s-%s%s.svg" % (name, lang, theme, "-narrow" if narrow else "")
    return ('<picture>'
            '<source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="%s">'
            '<source media="(max-width: 640px)" srcset="%s">'
            '<source media="(prefers-color-scheme: dark)" srcset="%s">'
            '<img alt="%s" src="%s">'
            '</picture>') % (f("dark", True), f("light", True), f("dark", False), html.escape(alt, quote=True), f("light", False))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--palette", choices=sorted(PALETTES), default="github")
    ap.add_argument("--out", default=os.path.join(ROOT, "charts"))
    ap.add_argument("--name", action="append")
    a = ap.parse_args()
    files, alts = {}, {}
    for name, make in CHARTS:
        if a.name and name not in a.name:
            continue
        for lang in ("en", "ru"):
            c = make(lang)
            if c is None:
                print("%s: no data in facts/ yet" % name)
                break
            alts[(name, lang)] = c["title"] + ". " + describe(c, lang)
            for theme, pal in PALETTES[a.palette].items():
                for narrow in (False, True):
                    files[os.path.join(a.out, "%s-%s-%s%s.svg" % (name, lang, theme, "-narrow" if narrow else ""))] = bars(c, lang, pal, narrow)
    if os.path.abspath(a.out) == os.path.join(ROOT, "charts"):
        for page, lang in (("README.md", "en"), ("README.ru.md", "ru")):
            p = os.path.join(ROOT, page)
            text = open(p, encoding="utf-8").read()

            def put(m):
                if (m.group(1), lang) not in alts:
                    return m.group(0)
                return "<!--chart:%s-->\n%s\n<!--/chart-->" % (m.group(1), picture(m.group(1), lang, alts[(m.group(1), lang)]))

            files[p] = re.sub(r"<!--chart:([a-z-]+)-->.*?<!--/chart-->", put, text, flags=re.S)
    old = [p for p in files if not os.path.exists(p) or open(p, encoding="utf-8").read() != files[p]]
    if a.check:
        for p in old:
            print("not as facts/ are: %s" % os.path.relpath(p, ROOT))
        sys.exit(1 if old else 0)
    os.makedirs(a.out, exist_ok=True)
    for p in old:
        with open(p, "w", encoding="utf-8") as f:
            f.write(files[p])
    print("charts.py: %d files, %d of them new or changed" % (len(files), len(old)))


if __name__ == "__main__":
    main()
