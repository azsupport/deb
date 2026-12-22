#!/usr/bin/env python3
# Copyright (c) aZsupport.com, https://azsupport.com (BSD-2-Clause)
"""charts.py - the pictures of the pages, drawn from the tables of facts/ (tools/facts.py): two cards side by side, the packages
of the distribution and ours, one big number in each, whose it is and what it counts in words. The better side is the bright
card and the other the dark one, whichever it is; behind the number of the holes there are as many dots as it says. The same
on a light page and on a dark one: charts/<name>-<en|ru>.svg for a wide page, with -narrow for a phone, and their places in
README.md and README.ru.md (from <!--chart:NAME--> to <!--/chart-->: the picture with one sentence that says it all to who
does not see it).

  python3 -I tools/charts.py                 all of them again
  python3 -I tools/charts.py --check         1 when a picture or a page is not as the tables are (nothing written)
  python3 -I tools/charts.py --out <directory> [--name <name>]     the same for another page

One pair a question, of one system (ONE); the others are text, in the tables of tools/tables.py. A difference under NOISE is no
picture but a sentence: there is nothing to see. Python alone.
"""
import argparse
import html
import math
import os
import random
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts  # noqa: E402

ROOT = facts.ROOT
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
ONE = "ubuntu-24.04"
# the longest of two medians may be this much over the shortest and still be the same: machines of GitHub
NOISE = .05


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
# what a function gives: the two numbers (theirs, ours; less is better in all), of each side the number and its word as text and
# the few words at the foot of its card, whose the first is, the sign, and how many dots stand behind the worse one

HOLES = (("hole", "holes"), ("дыра", "дыры", "дыр"))
FILES = (("file", "files"), ("файл", "файла", "файлов"))
UBUNTU = ("From Ubuntu", "Из Ubuntu")


def holes(lang):
    v = facts.holes().get(ONE)
    if not v:
        return None
    # the rest are closed: as long as every known CVE of what is in our packages has been decided, but for those counted
    rest = said(lang, "the rest are closed", "остальные закрыты") if facts.decided(ONE) else ""
    return {"v": v, "text": [(number(x, lang), form(x, lang, *HOLES)) for x in v], "who": UBUNTU, "sign": "shield", "dots": True,
            "foot": (form(v[0], lang, ("not closed", "not closed"), ("не закрыта", "не закрыты", "не закрыты")), rest)}


def libraries(lang):
    d = facts.files()[ONE]
    if not d["distribution"]:
        return None
    v = tuple(d[s]["both"]["libraries"] for s in ("distribution", "azsupport"))
    n = len({r["source"] for r in facts.table("elf") if r["system"] == ONE and r["side"] == "distribution" and r["source"]})
    return {"v": v, "text": [(number(x, lang), form(x, lang, *FILES)) for x in v], "who": UBUNTU, "sign": "files",
            "foot": (said(lang, "from %d projects" % n, "из %d %s" % (n, form(n, lang, ("", ""), ("проекта", "проектов", "проектов")))), said(lang, "%d more inside", "ещё %d внутри") % facts.inside())}


def space(lang):
    d = facts.install()[ONE]
    if not d["distribution"]:
        return None
    v, n = (tuple(d[s]["both"][i] for s in ("distribution", "azsupport")) for i in (2, 0))
    return {"v": v, "text": [(number(x / 1e6, lang), said(lang, "MB", "МБ")) for x in v], "who": UBUNTU, "sign": "weight",
            "foot": tuple("%d %s" % (x, form(x, lang, ("package", "packages"), ("пакет", "пакета", "пакетов"))) for x in n)}


def seconds(task, en, ru):
    def f(lang):
        d = facts.speed()[ONE].get(task)
        if not d or any("none" in x for x in d.values()):
            return None
        v = (d["distribution"]["wall"] / 1000, d["azsupport"]["wall"] / 1000)
        x = max(v) / min(v)
        won = said(lang, "%s times faster", "в %s раза быстрее") % number(x, lang, 1) if x >= 2 else said(lang, "%.0f%% faster", "на %.0f%% быстрее") % (100 * (1 - 1 / x))
        return {"v": v, "text": [(number(y, lang, 2 if min(v) < 1 else 1), said(lang, "seconds", "секунды")) for y in v], "who": UBUNTU, "sign": "watch",
                "foot": tuple(won if y == min(v) else said(lang, en, ru) for y in v)}
    return f


def manticore(lang):
    d = facts.manticore()[ONE]
    if "software" not in d or "32" not in d:
        return None
    v = (d["software"][1], d["32"][1])
    return {"v": v, "text": [(number(x / 1e6, lang), said(lang, "MB", "МБ")) for x in v], "who": ("From its authors", "От авторов"), "sign": "weight",
            "foot": (said(lang, "with Buddy and PHP", "с Buddy и PHP"), said(lang, "without them", "без них"))}


CHARTS = [("holes", holes), ("libraries", libraries), ("space", space), ("video", seconds("av1-720p", "the same video", "то же видео")),
          ("photo", seconds("thumbs24", "the same 24 photos", "те же 24 фото")), ("manticore", manticore)]


def sentence(c, lang):
    """What a picture says, in one sentence."""
    first = said(lang, *c["who"])
    a, b = c["text"]
    return "%s: %s — %s %s; %s — %s %s." % ((facts.LABEL[ONE], first[0].lower() + first[1:]) + a + (said(lang, "from us", "от нас"),) + b)


# --- the picture ----------------------------------------------------------------------------------

# the signs, 24 by 24: of the dark card in lines, of the bright one filled, its details in the colour of the ground
SIGNS = {
    "shield": ('<path d="M12 2 4 5v6c0 5 3.4 9.3 8 11 4.6-1.7 8-6 8-11V5z"/><path d="m12.6 5.5-2.7 5 3.7 2-2.4 5"/>',
               '<path d="M12 2 4 5v6c0 5 3.4 9.3 8 11 4.6-1.7 8-6 8-11V5z"/>', '<path d="m8.2 11.9 2.7 2.7 5-5.3" stroke-width="2.3"/>'),
    "files": ('<path d="M8 6V3h8l4 4v11h-3"/><path d="M4 7h8l4 4v11H4z"/><path d="M7.5 14h5M7.5 17.5h5"/>',
              '<path d="M5 2h9l5 5v15H5z"/>', '<path d="M8.5 12h7M8.5 16h7" stroke-width="1.8"/>'),
    "weight": ('<path d="M7 9h10l3.5 12h-17z"/><circle cx="12" cy="5.8" r="2.8"/>', '<path d="M7.4 8.6h9.2L20 21.5H4z"/><path d="M12 1.8a3.9 3.9 0 1 0 0 7.8 3.9 3.9 0 0 0 0-7.8zm0 2.3a1.6 1.6 0 1 1 0 3.2 1.6 1.6 0 0 1 0-3.2z" fill-rule="evenodd"/>', ""),
    "watch": ('<circle cx="12" cy="13.6" r="8.2"/><path d="M9.4 2.2h5.2M12 2.2v3.2M12 13.6V9.2"/>', '<circle cx="12" cy="13.4" r="8.8"/><path d="M9 1.4h6v2.4h-1.6V5h-2.8V3.8H9z"/>', '<path d="M12 13.4V8.6M12 13.4l3 2" stroke-width="2"/>'),
}
DARK = {"who": "#f7dcde", "big": "#ff5963", "foot": "#f0b9bd", "sign": "#ff6b73", "word": "#ff5963"}
# the foot stands on the deepest green: 4.5:1 and more there
LIGHT = {"who": "#06461b", "big": "#04401a", "foot": "#053f19", "sign": "#06521f", "word": "#06461b"}


def scatter(n, w, h, rnd):
    """n points over a card, spread evenly and not in rows."""
    cols = int(math.sqrt(n * 1.42 * w / h)) + 1
    step = w / cols
    pts = [((c + .5 + rnd.uniform(-.28, .28)) * step, (r + .5 + rnd.uniform(-.28, .28)) * step) for r in range(int(h / step) + 1) for c in range(cols)]
    pts = [p for p in pts if p[1] < h - 2]
    rnd.shuffle(pts)
    if len(pts) < n:
        sys.exit("charts.py: %d dots do not fit a card" % n)
    return pts[:n]


def card(x, w, h, better, side, c, lang):
    """One card at x: its ground, the sign, whose it is, the number, its word, the foot."""
    n, word = c["text"][side]
    mid, ink, out = w / 2, LIGHT if better else DARK, []
    out.append('<g transform="translate(%g 0)" clip-path="url(#card)">' % x)
    if better:
        out.append('<rect width="%g" height="%g" fill="url(#light)"/><rect width="%g" height="%g" fill="url(#shine)"/>' % (w, h, w, h))
    else:
        out.append('<rect width="%g" height="%g" fill="url(#dark)"/>' % (w, h))
        if c.get("dots"):
            rnd = random.Random(7)
            dots = scatter(c["v"][side], w, h, rnd)
            assert len(dots) == c["v"][side]
            out.append('<g fill="#ff4d57" fill-opacity=".62">%s</g><rect width="%g" height="%g" fill="url(#veil)"/>' % (
                "".join('<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (a, b, rnd.uniform(1.0, 2.1)) for a, b in dots), w, h))
        out.append('<rect x=".75" y=".75" width="%g" height="%g" rx="13.3" fill="none" stroke="#6b1f28" stroke-width="1.5"/>' % (w - 1.5, h - 1.5))
    lines, full, detail = SIGNS[c["sign"]]
    out.append('<g transform="translate(%g 14) scale(1.15)" stroke-linecap="round" stroke-linejoin="round" %s</g>' % (mid - 13.8, (
        'fill="%s">%s<g fill="none" stroke="#8ff7ae">%s</g>' % (ink["sign"], full, detail)) if better else 'fill="none" stroke="%s" stroke-width="1.9">%s' % (ink["sign"], lines)))
    who = said(lang, *c["who"]) if side == 0 else said(lang, "From us", "От нас")
    for y, s, size, weight, fill in ((63, who, 15.5, 600, "who"), (127, n, 66, 800, "big"), (152, word, 16, 600, "word"), (190, c["foot"][side], 14, 500, "foot")):
        if s:
            out.append('<text x="%g" y="%g" font-size="%g" font-weight="%d" fill="%s">%s</text>' % (mid, y, size, weight, ink[fill], html.escape(s, quote=False)))
    return "".join(out) + "</g>"


def cards(c, lang, narrow):
    # as wide as the page, or as the page of a phone
    w, h, gap = (358, 214, 10) if narrow else (840, 214, 16)
    cw = (w - gap) / 2
    v = c["v"]
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" text-anchor="middle" font-family="%s">\n<title>%s</title>\n<defs>'
            '<clipPath id="card"><rect width="%g" height="%g" rx="14"/></clipPath>'
            '<linearGradient id="dark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a0f14"/><stop offset="1" stop-color="#0d0709"/></linearGradient>'
            '<radialGradient id="veil" cx=".5" cy=".52" r=".62"><stop offset="0" stop-color="#14080a" stop-opacity=".94"/><stop offset=".62" stop-color="#14080a" stop-opacity=".7"/><stop offset="1" stop-color="#14080a" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="light" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8ff7ae"/><stop offset=".55" stop-color="#4be37c"/><stop offset="1" stop-color="#27c75c"/></linearGradient>'
            '<radialGradient id="shine" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>\n%s\n%s\n</svg>\n'
            % (w, h, w, h, html.escape(FONT, quote=True), html.escape(sentence(c, lang)), cw, h, card(0, cw, h, v[0] < v[1], 0, c, lang), card(cw + gap, cw, h, v[1] < v[0], 1, c, lang)))


def picture(name, lang, alt):
    """The place of a picture in a page: the one for the width of who looks at it."""
    f = "charts/%s-%s" % (name, lang)
    return '<picture><source media="(max-width: 640px)" srcset="%s-narrow.svg"><img alt="%s" src="%s.svg"></picture>' % (f, html.escape(alt, quote=True), f)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "charts"))
    ap.add_argument("--name", action="append")
    a = ap.parse_args()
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
            for narrow in (False, True):
                files[os.path.join(a.out, "%s-%s%s.svg" % (name, lang, "-narrow" if narrow else ""))] = cards(c, lang, narrow)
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
