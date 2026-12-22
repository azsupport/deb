#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""charts.py - the pictures of the pages, drawn from the tables of facts/ (tools/facts.py): one question, two numbers, whose each
is and what it counts in words. One block cut at 45 degrees: the worse side stands in red above on the left, the better one in
blue below on the right, whichever of the two it is; every size and distance is a step of the golden ratio from the width.
charts/<name>-<en|ru>.svg, the same on a light page and on a dark one, and their places in README.md and README.ru.md (from
<!--chart:NAME--> to <!--/chart-->: the picture with one sentence that says it all to who does not see it).

  python3 -I tools/charts.py                 all of them again
  python3 -I tools/charts.py --check         1 when a picture or a page is not as the tables are (nothing written)
  python3 -I tools/charts.py --out <directory> [--name <name>]     the same for another page
  python3 -I tools/charts.py --css           the two colours as variables, for the tables of the site (tools/page.sh)

One picture a question, of one system (ONE); the others are text, in the tables of tools/tables.py. A difference under NOISE is
no picture but a sentence: there is nothing to see. The words are outlines (tools/glyphs.json), so the type is the same with the
font on the machine and without it. Python alone.
"""
import argparse
import html
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts  # noqa: E402

ROOT = facts.ROOT
ONE = "ubuntu-24.04"
# the longest of two medians may be this much over the shortest and still be the same: machines of GitHub
NOISE = .05

# the colours, here alone. Of a block - the two sides and what is written on them - they never change with the page; the figures of
# the tables of the site are text of the page and have a reading on a light one and on a dark one (PAGES)
SIDES = {"worse": "#d90429", "better": "#22375f"}
INK = "#ffffff"
PAGES = ("#ffffff", "#0d1117")
FIGURES = {"worse": ("#d90429", "#ff5b73"), "better": ("#34569c", "#8fb0f0")}


def said(lang, en, ru):
    return en if lang == "en" else ru


def number(v, lang, digits=0):
    s = "{:,.{}f}".format(v, digits)
    return s if lang == "en" else s.replace(",", "\u00a0").replace(".", ",")


def form(n, lang, en, ru):
    """The noun of a number: en (hole, holes), ru (дыра, дыры, дыр)."""
    if lang == "en":
        return en[0] if n == 1 else en[1]
    a, b = n % 10, n % 100
    return ru[0] if a == 1 and b != 11 else ru[1] if a in (2, 3, 4) and b not in (12, 13, 14) else ru[2]


def ms(v, lang):
    """A time: milliseconds, or seconds from one on."""
    return number(v / 1000, lang, 1) + said(lang, "\u00a0s", "\u00a0с") if v >= 1000 else number(v, lang, 0 if v >= 10 else 1) + said(lang, "\u00a0ms", "\u00a0мс")


def size_of(v, lang):
    return number(v / 1e6, lang, 1) + said(lang, "\u00a0MB", "\u00a0МБ") if v >= 1e6 else number(v / 1e3, lang) + said(lang, "\u00a0KB", "\u00a0КБ")


# --- what each picture compares -------------------------------------------------------------------
# what a function gives: v - the two numbers (theirs, ours; less is better in all), text - of each side the number as it is
# written and the words under it, who - whose the first one is

UBUNTU = ("From Ubuntu", "Из Ubuntu")
MB = ("MB", "МБ")


def holes(lang):
    v = facts.holes().get(ONE)
    if not v:
        return None
    words = [form(x, lang, ("hole is open", "holes are open"), ("дыра открыта", "дыры открыты", "дыр открыто")) for x in v]
    # the rest are closed: as long as every known CVE of what is in our packages has been decided, but for those counted
    rest = v[1] < v[0] and facts.decided(ONE)
    if rest:
        words[1] = said(lang, "the rest are closed", "остальные закрыты") if v[1] else said(lang, "all are closed", "все закрыты")
    return {"v": v, "text": list(zip((number(x, lang) for x in v), words)), "who": UBUNTU, "comma": rest}


def libraries(lang):
    d = facts.files()[ONE]
    if not d["distribution"]:
        return None
    v = tuple(d[s]["both"]["libraries"] for s in ("distribution", "azsupport"))
    words = [form(x, lang, ("file", "files"), ("файл", "файла", "файлов")) for x in v]
    return {"v": v, "text": list(zip((number(x, lang) for x in v), words)), "who": UBUNTU}


def space(lang):
    d = facts.install()[ONE]
    if not d["distribution"]:
        return None
    v, n = (tuple(d[s]["both"][i] for s in ("distribution", "azsupport")) for i in (2, 0))
    return {"v": v, "text": [(number(x / 1e6, lang), "%s, %d %s" % (said(lang, *MB), y, form(y, lang, ("package", "packages"), ("пакет", "пакета", "пакетов")))) for x, y in zip(v, n)],
            "who": UBUNTU}


def time(task):
    def f(lang):
        d = facts.speed()[ONE].get(task)
        if not d or any("none" in x for x in d.values()):
            return None
        v = (d["distribution"]["wall"], d["azsupport"]["wall"])
        if min(v) >= 1000:
            text = [(number(x / 1000, lang, 1), said(lang, "seconds", "секунды")) for x in v]
        else:
            text = [(number(x, lang), form(round(x), lang, ("millisecond", "milliseconds"), ("миллисекунда", "миллисекунды", "миллисекунд"))) for x in v]
        return {"v": v, "text": text, "who": UBUNTU}
    return f


def manticore(lang):
    d = facts.manticore()[ONE]
    if "software" not in d or "32" not in d:
        return None
    v = (d["software"][1], d["32"][1])
    return {"v": v, "text": [(number(x / 1e6, lang), said(lang, *MB)) for x in v], "who": ("From its authors", "От авторов")}


CHARTS = [("holes", holes), ("libraries", libraries), ("space", space), ("video", time("av1-720p")), ("photo", time("thumbs24")), ("manticore", manticore)]


def sentence(c, lang):
    """What a picture says, in one sentence."""
    first = said(lang, *c["who"])
    a, b = c["text"]
    return "%s: %s — %s %s; %s — %s%s %s." % (facts.LABEL[ONE], first[0].lower() + first[1:], a[0], a[1], said(lang, "from us", "от нас"), b[0], "," if c.get("comma") else "", b[1])


# --- the picture ----------------------------------------------------------------------------------

PHI = (1 + 5 ** .5) / 2
# the width: that of the page of a phone
WIDTH = 358
with open(os.path.join(ROOT, "tools", "glyphs.json"), encoding="utf-8") as _f:
    GLYPHS = json.load(_f)
EM, CAP = GLYPHS["em"], GLYPHS["cap"] / GLYPHS["em"]


def rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def contrast(a, b):
    """The contrast of two colours as WCAG counts it; 4.5 is what small text needs."""
    x = []
    for c in (a, b):
        v = [y / 255 / 12.92 if y <= 10 else ((y / 255 + .055) / 1.055) ** 2.4 for y in rgb(c)]
        x.append(.2126 * v[0] + .7152 * v[1] + .0722 * v[2])
    return (max(x) + .05) / (min(x) + .05)


def soft(ground):
    """The colour of the small words: 86 parts of the ink on the ground, or as many as the eye needs; one whole colour."""
    for part in range(86, 101):
        c = "#%02x%02x%02x" % tuple(round((part * a + (100 - part) * b) / 100) for a, b in zip(rgb(INK), rgb(ground)))
        if contrast(c, ground) >= 4.5:
            return c
    sys.exit("charts.py: %s on %s cannot be read" % (INK, ground))


def words(text, weight, size, x, y, ink, end=False, track=0):
    """A text as outlines: its ink begins exactly at x, or ends there. The SVG, and the ink: left, right, top, bottom."""
    g, k = GLYPHS[weight]["glyphs"], GLYPHS[weight]["kern"]
    at, out, s = 0, [], size / EM
    for i, c in enumerate(text):
        if c not in g:
            sys.exit("charts.py: no outline of %r (%s): tools/glyphs.py" % (c, weight))
        at += k.get(text[i - 1] + c, 0) + track * EM if i else 0
        if g[c][5]:
            out.append('<path%s d="%s"/>' % (' transform="translate(%d)"' % round(at) if round(at) else "", g[c][5]))
        at += g[c][0]
    left, right = g[text[0]][1], at - g[text[-1]][0] + g[text[-1]][2]
    x0 = x - (right if end else left) * s
    return '<g fill="%s" transform="matrix(%.5f 0 0 %.5f %.2f %.2f)">%s</g>' % (ink, s, -s, x0, y, "".join(out)), (x0 + left * s, x0 + right * s, y - s * max(g[c][4] for c in text), y - s * min(g[c][3] for c in text))


def lines(c, lang, step, figure):
    """The six lines of a block with figures of that height: [(place, SVG, the ink: left, right, top, bottom)]; the worse side is
    place 0, its lines from above, the better one place 1, its lines from below: whose it is, the number, what it counts."""
    left, right, gap, small = step[5], step[6], step[6], step[6] * .74
    cap = small * CAP
    who = (said(lang, *c["who"]), said(lang, "From us", "От нас"))
    base = ((left + cap, left + cap + gap + figure, left + cap + gap + figure + gap + cap), (step[1] - left - cap - gap - figure - gap, step[1] - left - cap - gap, step[1] - left))
    out = []
    for place, side in enumerate(sorted((0, 1), key=lambda i: -c["v"][i])):
        ground = SIDES[("worse", "better")[place]]
        for text, y, weight, size, colour, track in ((who[side], base[place][0], "500", small, soft(ground), 0), (c["text"][side][0], base[place][1], "600", figure / CAP, INK, -.024),
                                                     (c["text"][side][1], base[place][2], "500", small, soft(ground), 0)):
            out.append((place,) + words(text, weight, size, WIDTH - right if place else left, y, colour, end=bool(place), track=track))
    return out


def block(name, c, lang):
    # step[1] is the height of the block, step[4] that of the figures, step[5] the room on the left, step[6] on the right
    step = [WIDTH / PHI ** i for i in range(9)]
    w, h, edge = WIDTH, step[1], step[8] / 1.6 / 2 * 2 ** .5

    def fits(out, middle):
        """Whether every line stands a step away from a cut whose middle is there."""
        cut = lambda y: middle + h / 2 - y
        return all(x1 + step[7] <= cut(bottom) - edge if place == 0 else x0 - step[7] >= cut(top) + edge for place, _, (x0, x1, top, bottom) in out)

    # the middle of the cut is at the golden point of the width; a step to the left where the number below needs the room; figures
    # a little smaller (quarters of a step) for a number of four figures
    for figure in [step[4] / PHI ** (i / 4) for i in range(5)]:
        out = lines(c, lang, step, figure)
        middle = next((m for m in (step[1], step[1] - step[6], step[1] - step[5]) if fits(out, m)), None)
        if middle:
            break
    else:
        sys.exit("charts.py: %s, %s: the words do not fit" % (name, lang))
    cut = lambda y: middle + h / 2 - y
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%.2f" viewBox="0 0 %d %.2f" role="img">\n<title>%s</title>\n<path fill="%s" d="M0 0H%.2fL%.2f %.2fH0z"/>\n<path fill="%s" d="M%.2f 0H%dV%.2fH%.2fz"/>\n%s\n</svg>\n'
            % (w, h, w, h, html.escape(sentence(c, lang), quote=False), SIDES["worse"], cut(0) - edge, cut(h) - edge, h, SIDES["better"], cut(0) + edge, w, h, cut(h) + edge, "\n".join(x[1] for x in out)))


def picture(name, lang, alt):
    """The place of a picture in a page: on a wide one its table stands beside it."""
    return '<img align="left" alt="%s" src="charts/%s-%s.svg">' % (html.escape(alt, quote=True), name, lang)


def css():
    """The two colours for the figures of the tables of the site."""
    for name, pair in FIGURES.items():
        for c, page in zip(pair, PAGES):
            if contrast(c, page) < 4.5:
                sys.exit("charts.py: %s on %s cannot be read" % (c, page))
    one = lambda i: ":root{%s}" % ";".join("--%s:%s" % (n, FIGURES[n][i]) for n in FIGURES)
    return "%s\n@media (prefers-color-scheme:dark){%s}" % (one(0), one(1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--css", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "charts"))
    ap.add_argument("--name", action="append")
    a = ap.parse_args()
    if a.css:
        print(css())
        return
    files, places = {}, {}
    home = os.path.abspath(a.out) == os.path.join(ROOT, "charts")
    for name, make in CHARTS:
        if a.name and name not in a.name:
            continue
        for lang in ("en", "ru"):
            c = make(lang)
            if not c:
                print("%s: no data in facts/ yet" % name)
                break
            if max(c["v"]) <= min(c["v"]) * (1 + NOISE):
                places[(name, lang)] = said(lang, "No difference. ", "Разницы нет. ") + sentence(c, lang)
                print("%s: the two are the same within the noise: a sentence, no picture" % name)
                continue
            places[(name, lang)] = picture(name, lang, sentence(c, lang))
            files[os.path.join(a.out, "%s-%s.svg" % (name, lang))] = block(name, c, lang)
    gone = [os.path.join(a.out, x) for x in sorted(os.listdir(a.out)) if x.endswith(".svg") and os.path.join(a.out, x) not in files] if home and not a.name and os.path.isdir(a.out) else []
    if home:
        for page, lang in (("README.md", "en"), ("README.ru.md", "ru")):
            p = os.path.join(ROOT, page)
            text = open(p, encoding="utf-8").read()

            def put(m):
                if m.group(1) not in dict(CHARTS):
                    sys.exit("charts.py: %s: no picture %s" % (page, m.group(1)))
                return "<!--chart:%s-->\n%s\n<!--/chart-->" % (m.group(1), places[(m.group(1), lang)]) if (m.group(1), lang) in places else m.group(0)

            files[p] = re.sub(r"<!--chart:([a-z-]+)-->.*?<!--/chart-->", put, text, flags=re.S)
    old = [p for p in files if not os.path.exists(p) or open(p, encoding="utf-8").read() != files[p]]
    if a.check:
        for p in old + gone:
            print("not as facts/ are: %s" % os.path.relpath(p, ROOT))
        sys.exit(1 if old or gone else 0)
    os.makedirs(a.out, exist_ok=True)
    for p in old:
        with open(p, "w", encoding="utf-8") as f:
            f.write(files[p])
    for p in gone:
        os.remove(p)
    print("charts.py: %d files, %d of them new or changed%s" % (len(files), len(old), ", %d old ones gone" % len(gone) if gone else ""))


# the tasks of tools/measure/speed.py in words, for the tables
TASKS = [("start-ffmpeg", "ffmpeg starts", "запуск ffmpeg"), ("av1-720p", "video to AV1, 720p", "видео в AV1, 720p"),
         ("photo-avif-1280", "photo to AVIF", "фото в AVIF"), ("heic-jpeg-1280", "photo HEIC to JPEG", "фото HEIC в JPEG"),
         ("frame-jpeg-640", "frame of a video to JPEG", "кадр видео в JPEG"), ("x264-720p", "video to H.264, 720p", "видео в H.264, 720p"),
         ("photo-webp-1280", "photo to WebP", "фото в WebP"), ("photo-jpeg-1280", "photo to JPEG", "фото в JPEG"),
         ("thumbs24", "24 thumbnails, JPEG", "24 превью, JPEG")]


if __name__ == "__main__":
    main()
