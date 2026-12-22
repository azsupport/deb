#!/usr/bin/env python3
# Copyright (c) aZsupport.com, https://azsupport.com (BSD-2-Clause)
"""charts.py - the charts of the pages, drawn from the tables of facts/ (tools/facts.py): charts/<name>-<en|ru>-<light|dark>.svg
for a wide page and the same with -narrow for a phone, and their places in README.md and README.ru.md (from <!--chart:NAME-->
to <!--/chart-->: the pictures with a text of their numbers for who does not see them).

  python3 -I tools/charts.py                 all of them again
  python3 -I tools/charts.py --check         1 when a chart or a page is not as the tables are (nothing written)
  python3 -I tools/charts.py --palette azsupport --out <directory> [--name <chart>]
                                             the same charts in the colours of azsupport.com, for the page of it

Bars begin at zero, and the area of a circle is its number. The packages of the distribution are gray, ours in one colour, the
same in every chart. A number stands once: what is the same on both sides (the CVE of glibc) is no part of the circles, it
stands under the name of the system. Python alone.
"""
import argparse
import html
import math
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts  # noqa: E402

ROOT = facts.ROOT
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
# text: the ink of names and values; soft: of the rest; grid, base: the lines; his: the distribution; ours. The pages are
# white and #0d1117 (GitHub and deb.azsupport.dev), both colours stand 3:1 against them and apart for the colour-blind
PALETTES = {
    "github": {"light": {"text": "#1f2328", "soft": "#59636e", "grid": "#e4e8ec", "base": "#afb8c1", "his": "#8c959f", "ours": "#0969da"},
               "dark": {"text": "#f0f6fc", "soft": "#9198a1", "grid": "#262c36", "base": "#4a525c", "his": "#6e7681", "ours": "#4493f8"}},
    "azsupport": {"light": {"text": "#1a1a1a", "soft": "#595959", "grid": "#e2e2e2", "base": "#aaaaaa", "his": "#8f8f8f", "ours": "#b5010f"},
                  "dark": {"text": "#f2f2f2", "soft": "#a6a6a6", "grid": "#2e2e2e", "base": "#555555", "his": "#9c9c9c", "ours": "#f0525a"}},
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

    def circle(self, x, y, r, fill):
        self.out.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>' % (x, y, r, self.pal[fill]))

    def swatch(self, x, y, fill, round_=False):
        if round_:
            return self.circle(x + 6, y + 6, 6, fill)
        self.out.append('<rect x="%.1f" y="%.1f" width="12" height="12" rx="3" fill="%s"/>' % (x, y, self.pal[fill]))

    def done(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" font-family="%s">\n<title>%s</title>\n<desc>%s</desc>\n%s\n</svg>\n'
                % (self.w, self.h, self.w, self.h, html.escape(FONT, quote=True), html.escape(self.title), html.escape(self.desc), "\n".join(self.out)))


def head(c, lang, pal, narrow):
    """The title, the line under it and the legend: the picture so far and where it goes on."""
    w = 400 if narrow else 840
    s = Svg(w, pal, c["title"], describe(c, lang))
    y = 0
    for x in wrap(c["title"], 16, w, True):
        y += 21
        s.text(0, y - 4, x, 16, bold=True)
    for x in wrap(c["sub"], 13, w) if c.get("sub") else []:
        y += 18
        s.text(0, y - 2, x, 13, "soft")
    # the legend: on one line where it fits
    x, y = 0, y + 9
    for fill, name in zip(("his", "ours"), c["legend"]):
        need = 18 + width(name, 13)
        if x and x + need > w:
            x, y = 0, y + 20
        s.swatch(x, y, fill, c.get("form") == "circles")
        s.text(x + 18, y + 11, name, 13, "soft")
        x += need + 22
    return s, y


def circles(c, lang, pal, narrow):
    """A chart of pairs of circles, the area of each its number, by one scale for all of them: theirs with the number inside,
    ours beside it with its number, under the pair the name and its small line. All pairs in one row, their centres on one line,
    the same space between them; on a phone two by two. A circle under 3 px would not be seen: it is drawn with 3, and the note
    says so. c: as that of bars(), with one panel."""
    s, y = head(c, lang, pal, narrow)
    rows, top = c["panels"][0]["rows"], 60
    k = top / math.sqrt(max(v for r in rows for v in r[1:]))
    r_of = lambda v: max(k * math.sqrt(v), 1.5) if v else 0
    small = any(v and k * math.sqrt(v) < 1.5 for r in rows for v in r[1:])
    gap, by, size = 10, 6, 17
    wide = lambda r: 2 * r_of(r[1]) + gap + 2 * r_of(r[2]) + by + width(number(r[2], lang), size, True)
    cols = 2 if narrow else len(rows)
    y += 30
    for at in range(0, len(rows), cols):
        line = rows[at:at + cols]
        if narrow:
            # the second column begins after the widest pair of the first
            space = 24
            x0 = [0, max(wide(r) for r in rows[::2]) + space]
        else:
            space = (s.w - sum(wide(r) for r in line)) / (len(line) - 1)
            x0 = [sum(wide(r) + space for r in line[:i]) for i in range(len(line))]
        mid = y + top
        for x, ((name, under), his, ours) in zip(x0, line):
            r, q = r_of(his), r_of(ours)
            s.circle(x + r, mid, r, "his")
            s.text(x + r, mid + 8, number(his, lang), 23, bold=True, anchor="middle")
            if ours:
                s.circle(x + 2 * r + gap + q, mid, q, "ours")
            s.text(x + 2 * r + gap + 2 * q + by, mid + 6, number(ours, lang), size, bold=True)
            c0 = x + wide((name, his, ours)) / 2
            s.text(c0, mid + top + 24, name, 14, anchor="middle")
            s.text(c0, mid + top + 41, under, 12, "soft", anchor="middle")
        y = mid + top + 52
        if narrow and at + cols < len(rows):
            y += 14
    for x in wrap(c["note"] + (" " + said(lang, "A circle smaller than 3 px is drawn with 3 px.", "Круг меньше 3 px нарисован в 3 px.") if small else ""), 12, s.w):
        y += 18
        s.text(0, y + 2, x, 12, "soft")
    s.h = int(y + 8)
    return s.done()


def bars(c, lang, pal, narrow):
    """A chart of pairs of bars: c = {title, legend: (his, ours), note, panels: [{title, unit, digits, rows: [(name, his,
    ours)]}]}, one or two panels on one line of names; on a phone one under the other, the names over their bars.
    sub = a line under the title; a name (name, small) has a small line under it. A panel with
    each = True has a scale for each pair, its longer bar as wide as the panel, and no axis; label = the text of a value. narrow =
    the panels of a phone, when not all of them. A side with nothing to show is a text in the place of its bar."""
    panels = [c["panels"][i] for i in c["narrow"]] if narrow and "narrow" in c else c["panels"]
    s, y = head(c, lang, pal, narrow)
    w = s.w
    y += 12
    th, pair, gap = 16, 2, 20
    name_of = lambda r: r[0] if isinstance(r[0], tuple) else (r[0], "")
    small = any(name_of(r)[1] for p in panels for r in p["rows"])
    names = max(max(width(name_of(r)[0], 14), width(name_of(r)[1], 12)) for p in panels for r in p["rows"]) + 14
    n = len(panels)
    there = lambda v: v is not None and not isinstance(v, str)
    long = lambda v, p: width(value(v, p, lang), 14, True)
    # on a phone the letters may be wider than here: more room at the right edge
    room = lambda p: max(long(v, p) for r in p["rows"] for v in r[1:] if there(v)) * (1.15 if narrow else 1) + 10
    cols = [(names, w - names)] if n == 1 else [(names + i * ((w - names + 28) / n), (w - names + 28) / n - 28) for i in range(n)]
    top = y
    for i, p in enumerate(panels):
        x0, pw = (0, w) if narrow else cols[i]
        y = y if narrow else top
        if p.get("title"):
            y += 24
            s.text(x0, y, p["title"], 13, bold=True)
            y += 10
        else:
            y += 14
        scale = ticks(max(v for r in p["rows"] for v in r[1:] if there(v)))
        bw = pw - room(p)
        k = bw / scale[-1]
        g = (34 if small else 20) if narrow else 0
        plot = len(p["rows"]) * (g + 2 * th + pair) + (len(p["rows"]) - 1) * (gap - (6 if narrow else 0))
        behind, y0, labels = len(s.out), y - 4, []
        for name, his, ours in p["rows"]:
            if p.get("each"):
                k = bw / max(v for v in (his, ours) if there(v))
            name, under = name_of((name,))
            if narrow:
                s.text(0, y + 13, name, 14)
                if under:
                    s.text(0, y + 28, under, 12, "soft")
                y += g
            elif i == 0:
                s.text(0, y + th + (6 if not under else -2), name, 14)
                if under:
                    s.text(0, y + 2 * th - 2, under, 12, "soft")
            for v, fill in ((his, "his"), (ours, "ours")):
                if not there(v):
                    s.text(x0 + 6, y + th - 3.5, v or c["none"], 13, "soft")
                else:
                    w1 = max(v * k, 1.5)
                    s.bar(x0 + (0 if narrow else .5), y, w1, th, fill)
                    s.text(x0 + w1 + 8, y + th - 3, value(v, p, lang), 14, bold=fill == "ours")
                    labels.append((x0 + w1 + 4, x0 + w1 + 12 + long(v, p), y - 1, y + th + 1))
                y += th + (pair if fill == "his" else 0)
            y += gap - (6 if narrow else 0)
        y -= gap - (6 if narrow else 0)
        if p.get("each"):
            if not narrow:
                front, s.out = s.out[behind:], s.out[:behind]
                s.line(x0 + .5, y0, x0 + .5, y0 + plot + 10, "base")
                s.out += front
            y += 6
        elif not narrow:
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


def value(v, p, lang):
    """The text of a value of a panel."""
    return p["label"](v, lang) if "label" in p else number(v, lang, p.get("digits", 0)) + (p.get("suffix") or "")


def describe(c, lang):
    """The numbers of a chart in words."""
    out = []
    for p in c["panels"]:
        rows = []
        for name, his, ours in p["rows"]:
            v = [c["none"] if x is None else x if isinstance(x, str) else value(x, p, lang) for x in (his, ours)]
            if isinstance(name, tuple):
                name = "%s (%s)" % name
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
    # glibc is one file for both sides: its CVE stand once, under the name of the system
    glibc = {s: d[s]["distribution"]["glibc"] for s in d}
    return {
        "title": said(lang, "Open vulnerabilities (CVE) in ffmpeg, ImageMagick and their libraries, without glibc of the system",
                      "Открытые уязвимости (CVE) в ffmpeg, ImageMagick и их библиотеках, без glibc системы"),
        "form": "circles",
        "sub": said(lang, "The area of a circle is the number of open CVE. glibc of the system is one for both; its CVE stand apart, under the name of the system.",
                    "Площадь круга — число открытых CVE. glibc системы одна для обоих, её CVE — отдельно, под названием системы."),
        "legend": said(lang, ("the packages of Ubuntu and Debian", "the packages of this site"), ("пакеты Ubuntu и Debian", "пакеты этого сайта")),
        "none": "",
        "note": said(lang, "Counted on %s by the data of Canonical and the security tracker of Debian; Ubuntu without a Pro subscription." % when,
                     "Подсчёт %s по данным Canonical и трекера безопасности Debian; Ubuntu — без подписки Pro." % when),
        "panels": [{"rows": [((facts.LABEL[s], "glibc: %d" % len(glibc[s])),) + tuple(len(d[s][x]["open"] - glibc[s]) for x in ("distribution", "azsupport")) for s in d]}]}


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


def ms(v, lang):
    """A time: milliseconds, or seconds from one on."""
    return number(v / 1000, lang, 1) + said(lang, " s", " с") if v >= 1000 else number(v, lang, 0 if v >= 10 else 1) + said(lang, " ms", " мс")


def size_of(v, lang):
    return number(v / 1e6, lang, 1) + said(lang, " MB", " МБ") if v >= 1e6 else number(v / 1e3, lang) + said(lang, " KB", " КБ")


# the system of the charts of speed and size: the others are in facts/speed.md
ONE = "ubuntu-24.04"
TASKS = [("start-ffmpeg", "ffmpeg starts", "запуск ffmpeg"), ("av1-720p", "video to AV1, 720p", "видео в AV1, 720p"),
         ("photo-avif-1280", "photo to AVIF", "фото в AVIF"), ("heic-jpeg-1280", "photo HEIC to JPEG", "фото HEIC в JPEG"),
         ("frame-jpeg-640", "frame of a video to JPEG", "кадр видео в JPEG"), ("x264-720p", "video to H.264, 720p", "видео в H.264, 720p"),
         ("photo-webp-1280", "photo to WebP", "фото в WebP"), ("photo-jpeg-1280", "photo to JPEG", "фото в JPEG"),
         ("thumbs24", "24 thumbnails, JPEG", "24 превью, JPEG")]


def speeds(lang):
    d = facts.speed()[ONE]
    if not d:
        return None
    cpu = {r["value"].replace("(R)", "") for r in facts.table("systems") if r["system"] == ONE and r["part"] == "speed" and r["key"] == "processor"}

    def rows(key):
        out = []
        for task, en, ru in TASKS:
            v = [d[task][side].get(key) if key in d[task][side] else said(lang, "cannot read it", "не открывает") if task.startswith("heic") else
                 said(lang, "has no encoder", "нет кодера") for side in ("distribution", "azsupport")]
            out.append((said(lang, en, ru), v[0], v[1]))
        return out

    return {
        "title": said(lang, "How long the same work takes, Ubuntu 24.04", "Сколько времени занимает та же работа, Ubuntu 24.04"),
        "legend": said(lang, ("the packages of Ubuntu", "the packages of this site"), ("пакеты Ubuntu", "пакеты этого сайта")),
        "none": "",
        "note": said(lang, "Medians of 5 to 30 rounds in turn on one machine of GitHub (%s, 4 threads), %s; a scale of its own for each pair. The photo has 9.4 megapixels and "
                     "becomes 1280 px wide; the video is 12 seconds of 1080p." % (", ".join(sorted(cpu)), measured("speed")),
                     "Медианы 5–30 запусков по очереди на одной машине GitHub (%s, 4 потока), %s; у каждой пары своя шкала. Фото — 9,4 мегапикселя, на выходе 1280 px в ширину; "
                     "видео — 12 секунд 1080p." % (", ".join(sorted(cpu)), measured("speed"))),
        "panels": [{"each": True, "label": ms, "rows": rows("wall")}]}


def sizes(lang):
    q = facts.quality()[ONE]
    if not q:
        return None
    # WebP and H.264 are the same on both sides: a sentence of the page says so, a pair of equal bars does not
    rows = [(said(lang, en, ru), q[k]["distribution"], q[k]["azsupport"])
            for k, en, ru in (("jpg", "photo, JPEG", "фото, JPEG"), ("avif", "photo, AVIF", "фото, AVIF"), ("av1", "video, AV1", "видео, AV1")) if k in q]
    return {
        "title": said(lang, "The size of a file at the same quality, Ubuntu 24.04", "Размер файла при том же качестве, Ubuntu 24.04"),
        "legend": said(lang, ("the packages of Ubuntu", "the packages of this site"), ("пакеты Ubuntu", "пакеты этого сайта")),
        "none": "",
        "note": said(lang, "A photo: the mean of the 24 of the Kodak suite, 768×512, at SSIMULACRA2 %d. A video: three clips of 4 seconds of 1080p together, at VMAF %d. A scale of its own for each pair; %s." % (facts.SSIM, facts.VMAF, measured("encode")),
                     "Фото — среднее 24 снимков набора Kodak, 768×512, при SSIMULACRA2 %d. Видео — три ролика по 4 секунды 1080p вместе, при VMAF %d. У каждой пары своя шкала; %s." % (facts.SSIM, facts.VMAF, measured("encode"))),
        "panels": [{"each": True, "label": size_of, "rows": rows}]}


def measured(part):
    """The day of a part of the measurements (the last one of its systems)."""
    return day(max(r["value"] for r in facts.table("systems") if r["part"] == part and r["key"] == "measured"))


CHARTS = [("cve", cve), ("libraries", libraries), ("speed", speeds), ("size", sizes), ("install", installs), ("manticore", manticore)]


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
                    files[os.path.join(a.out, "%s-%s-%s%s.svg" % (name, lang, theme, "-narrow" if narrow else ""))] = (circles if c.get("form") == "circles" else bars)(c, lang, pal, narrow)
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
