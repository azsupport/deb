#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""tables.py - the tables and the numbers of the pages that come from facts/ (tools/facts.py): in README.md and README.ru.md
the text from <!--table:NAME--> to <!--/table-->, and there and in facts/README.md every number between <!--n:KEY--> and
<!--/n--> whose key tools/facts.py knows (its command numbers); a number of another key stays as it is. And facts/speed.md and
speed.ru.md, the measurements of every system.

  python3 -I tools/tables.py            all of them again
  python3 -I tools/tables.py --check    1 when a page is not as the tables are (nothing written)

What the text says without a number (facts.py, claims()) is held against the tables each time; a sentence they no longer bear
out is printed: it is mended by hand, in both languages.

Python alone.
"""
import collections
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts  # noqa: E402

TABLE = re.compile(r"<!--table:([a-z-]+)-->.*?<!--/table-->", re.S)
NUMBER = re.compile(r"<!--n:([a-z0-9_]+)-->.*?<!--/n-->", re.S)
# the order of the marks: from the weakest to the strongest, those without one last
MARKS = ["critical", "high", "medium", "low", "negligible", "unimportant", "ignored", "no-dsa", "postponed", ""]
LABEL = {s: x.replace(" ", "\u00a0") for s, x in facts.LABEL.items()}
LIBRARY = {"en": {"gcc": "the C++ library (GCC)", "ffmpeg": "FFmpeg", "imagemagick": "ImageMagick", "zlib": "zlib", "glibc": "glibc"},
           "ru": {"gcc": "библиотека C++ (GCC)", "ffmpeg": "FFmpeg", "imagemagick": "ImageMagick", "zlib": "zlib", "glibc": "glibc"}}


def said(lang, en, ru):
    return en if lang == "en" else ru


def line(cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def glibc(lang):
    """What is open in glibc of each system, and how the distribution marks it."""
    rows = facts.table("cve/glibc")
    if not rows:
        return None
    # the lists of the systems have the columns of the table of glibc under their names
    out = [line([said(lang, "System", "Система"), said(lang, "Open", "Открыто"), said(lang, "How the distribution marks them", "Как их помечает дистрибутив")]), "|---|---|---|"]
    for s in facts.SYSTEMS.values():
        here = [r for r in rows if r[s] and "not evaluated" not in r[s]]
        later = [r for r in rows if "not evaluated" in r[s]]
        n = collections.Counter("" if r[s] == "no mark" else r[s] for r in here)
        # a no-break space: a number stays with its mark
        marks = ", ".join("%s\u00a0%d" % ("`%s`" % m if m else said(lang, "no mark yet", "без пометки"), n[m]) for m in sorted(n, key=lambda m: (-n[m], MARKS.index(m))))
        if later:
            marks += said(lang, "; %d more, not evaluated yet, not in the count", "; ещё %d не оценена, в счёт не входит" if len(later) == 1 else "; ещё %d не оценены, в счёт не входят") % len(later)
        out.append(line([LABEL[s], len(here), marks]))
    return "\n".join(out)


def marks(values, texts, noise=0):
    """The two sides of a line, less is better: the better one bold, the worse one slanted, both plain where they are the same (on the
    site blue, red and the ink of the text: tools/page.sh). None: that side cannot do it."""
    a, b = values
    if a is not None and b is not None and max(a, b) <= min(a, b) * (1 + noise):
        return list(texts)
    first = b is None or (a is not None and a < b)
    return ["%s%s%s" % ((x, y, x) if y else ("", "", "")) for x, y in zip(("**", "*") if first else ("*", "**"), texts)]


def others(values, lang, text=str, first=("theirs", "из системы")):
    """The systems that the picture beside it does not show: {system: (theirs, ours)}, in the unit of the picture."""
    import charts
    return "\n".join([line(["", said(lang, *first), said(lang, "ours", "от нас")]), "|---|--:|--:|"] + [
        line([LABEL[s]] + marks(v, [text(x) for x in v])) for s, v in ((s, values[s]) for s in facts.SYSTEMS.values() if s != charts.ONE and s in values)])


def holes(lang):
    return others(facts.holes(), lang) if facts.points() else None


def libraries(lang):
    return others(facts.libraries(), lang) if facts.libraries() else None


def megabytes(v):
    return "%d" % round(v / 1e6)


def space(lang):
    """And what is there without the packages that apt only recommends."""
    import charts
    d, least = facts.install(), facts.install("no")
    if not d[charts.ONE]["distribution"]:
        return None
    n, _, size = least[charts.ONE]["distribution"]["both"]
    same = all(least[s]["azsupport"]["both"] == d[s]["azsupport"]["both"] for s in d)
    return others({s: tuple(d[s][side]["both"][2] for side in ("distribution", "azsupport")) for s in d}, lang, megabytes) + "\n\n" + said(
        lang, "Without the packages that apt only recommends: %s MB, %d packages%s.", "Без пакетов, которые apt только рекомендует, — %s МБ, %d %s%s.") % (
        (megabytes(size), n) + (() if lang == "en" else (charts.form(n, lang, (), ("пакет", "пакета", "пакетов")),)) + ((said(lang, "; ours do not change", "; наших это не меняет"),) if same else ("",)))


def manticore(lang):
    d = facts.manticore()
    buddy = {r["value"] for r in facts.table("manticore-service") if r["what"].startswith("Buddy and its PHP")}
    size = said(lang, ", %s MB of it", ", %s МБ") % megabytes(max(map(int, buddy))) if buddy else ""
    return others({s: tuple(d[s][k][1] for k in ("software", "32")) for s in d if "software" in d[s] and "32" in d[s]}, lang, megabytes, first=("theirs", "от авторов")) + "\n\n" + said(
        lang, "The packages of its authors also hold Buddy and the PHP it runs on%s: ours do not.", "В пакетах авторов есть ещё Buddy и PHP для него%s: у нас их нет.") % size


# the systems of the tables that have all four: that of the pictures first
FOUR = ("ubuntu-24.04", "ubuntu-22.04", "debian-12", "debian-13")


def price(what, i):
    """What the gain of a picture costs, on every system: of the same job, at the same quality (facts.quality()); i - 0: the size, 1:
    the time."""
    def f(lang):
        import charts
        q = facts.quality()
        if not all(what in q[s] for s in FOUR):
            return None
        text, noise = ((charts.size_of, .005), (charts.ms, charts.NOISE))[i]
        out = [line(["", said(lang, "theirs", "из системы"), said(lang, "ours", "от нас")]), "|---|--:|--:|"]
        for s in FOUR:
            v = [q[s][what].get(side, (None, None))[i] for side in ("distribution", "azsupport")]
            out.append(line([LABEL[s]] + marks(v, [said(lang, "cannot", "не умеет") if x is None else text(x, lang) for x in v], noise)))
        return "\n".join(out)
    return f


def slower(s):
    """Ours with -preset 6 against the encoder of the distribution: how much bigger the file, how much longer the time."""
    x = facts.quality()[s]["av1-6"]
    return tuple(x["azsupport"][i] / x["distribution"][i] - 1 for i in (0, 1))


def weighed(size, time, lang):
    """The two differences in words: "a file 5% smaller, in the same time"."""
    import charts
    s, w, same = 100 * abs(size), 100 * abs(time), (abs(size) < .005, abs(time) < charts.NOISE)
    if lang == "en":
        return "%s, %s" % ("the same file" if same[0] else "a file %.0f%% %s" % (s, "larger" if size > 0 else "smaller"), "in the same time" if same[1] else "%.0f%% %s" % (w, "later" if time > 0 else "sooner"))
    return "%s, %s" % ("файл такой\u00a0же" if same[0] else "файл на\u00a0%.0f\u00a0%% %s" % (s, "больше" if size > 0 else "меньше"), "время то\u00a0же" if same[1] else "%s на\u00a0%.0f\u00a0%%" % ("дольше" if time > 0 else "быстрее", w))


def preset(lang):
    """The sentence under the video: ours at the preset that makes the file of the distribution."""
    import charts
    q = facts.quality()[charts.ONE]
    if not {"distribution", "azsupport"} <= set(q.get("av1-6", {})):
        return None
    size, time = slower(charts.ONE)
    if size < .03 and time < -charts.NOISE:
        a = said(lang, "is no larger than Ubuntu's", "не больше, чем у\u00a0Ubuntu") if size < .005 else said(lang, "is only %.0f%% larger than Ubuntu's", "лишь на\u00a0%.0f\u00a0%% больше, чем у\u00a0Ubuntu") % (100 * size)
        return said(lang, "With `-preset 6` the file %s, and still ready %.0f%% sooner.", "С\u00a0`-preset 6` файл %s, и\u00a0всё равно готов на\u00a0%.0f\u00a0%% быстрее.") % (a, 100 * -time)
    return said(lang, "With `-preset 6`: %s.", "С\u00a0`-preset 6`: %s.") % weighed(size, time, lang)


def elsewhere(lang):
    """The gain of the video on the other systems, and the slower preset there."""
    import charts
    q = facts.quality()
    rest = [s for s in FOUR if s != charts.ONE and {"distribution", "azsupport"} <= set(q[s].get("av1", {}))]
    if not rest or charts.ONE not in q:
        return None
    pair = lambda s: "%s → %s" % tuple(charts.number(q[s]["av1"][side][1] / 1000, lang, 1) for side in ("distribution", "azsupport")) + said(lang, "\u00a0s", "\u00a0с")
    aom = [s for s in rest if q[s]["av1"]["encoder"] == "aom"]
    out = said(lang, "On the other systems, theirs → ours: ", "На других системах, из\u00a0системы → от\u00a0нас: ") + ", ".join("%s\u00a0— %s" % (LABEL[s], pair(s)) for s in rest) + "."
    if aom:
        out += said(lang, " %s has no SVT-AV1: its libaom there, at the fastest of its good mode.", " В\u00a0%s нет SVT-AV1: там её libaom, на самой быстрой ступени обычного режима.") % " and ".join(LABEL[s] for s in aom)
    svt = [s for s in rest if s not in aom]
    if svt:
        out += said(lang, " With `-preset 6`: ", " С\u00a0`-preset 6`: ") + "; ".join("%s\u00a0— %s" % (LABEL[s], weighed(*slower(s), lang)) for s in svt) + "."
    return out


# the tasks of tools/measure/speed.py in words
TASKS = {"start-ffmpeg": ("ffmpeg starts", "запуск ffmpeg"), "start-magick": ("ImageMagick starts", "запуск ImageMagick"), "photo-jpeg-360": ("large photo to JPEG, 360 px", "большое фото в JPEG, 360 px"),
         "photo-jpeg-1280": ("large photo to JPEG", "большое фото в JPEG"), "photo-webp-1280": ("large photo to WebP", "большое фото в WebP"), "photo-avif-1280": ("large photo to AVIF", "большое фото в AVIF"),
         "heic-jpeg-1280": ("photo HEIC to JPEG", "фото HEIC в JPEG"), "heic-jpeg-1280-plugin": ("the same with `libheif-plugin-libde265`", "то же с `libheif-plugin-libde265`"),
         "thumbs24": ("24 thumbnails in JPEG", "24 превью в JPEG"), "frame-jpeg-640": ("frame of a video to JPEG", "кадр видео в JPEG"), "x264-720p": ("video to H.264, 720p", "видео в H.264, 720p"),
         "x264-1080p": ("video to H.264, 1080p", "видео в H.264, 1080p"), "av1-720p": ("video to AV1, 720p", "видео в AV1, 720p")}


def work(lang):
    """What the two pictures do not show, on their system: the time of the same command, and of WebP, AVIF and H.264 the time and the
    file at the same quality."""
    import charts
    d, q = facts.speed()[charts.ONE], facts.quality()[charts.ONE]
    if not d or "h264" not in q:
        return None
    out = [line(["", said(lang, "from Ubuntu", "из Ubuntu"), said(lang, "from us", "от нас")]), "|---|--:|--:|"]
    for task in ("start-ffmpeg", "photo-jpeg-1280", "thumbs24", "heic-jpeg-1280", "frame-jpeg-640"):
        x = d[task + "-plugin"] if task + "-plugin" in d else d[task]
        v = [x[side].get("wall") for side in ("distribution", "azsupport")]
        out.append(line([said(lang, *TASKS[task])] + marks(v, [said(lang, "cannot open it", "не открывает") if y is None else charts.ms(y, lang) for y in v], charts.NOISE)))
    for what, en, ru in (("webp", "photo to WebP", "фото в WebP"), ("avif", "photo to AVIF", "фото в AVIF"), ("h264", "video to H.264", "видео в H.264")):
        a, b = q[what]["distribution"], q[what]["azsupport"]
        t, z = marks((a[1], b[1]), [charts.ms(x[1], lang) for x in (a, b)], charts.NOISE), marks((a[0], b[0]), [charts.size_of(x[0], lang) for x in (a, b)], .005)
        out.append(line([said(lang, en, ru)] + ["%s, %s" % x for x in zip(t, z)]))
    return "\n".join(out)


def left(lang):
    """Where the libraries besides glibc come from, how many CVE are known of what is inside and what became of them, what is open, a
    line per library, and whether it could be built in; nothing open or one library alone: a sentence, no table."""
    import charts
    if not facts.points():
        return None
    rest = [x for x in facts.from_system() if x != "glibc"]
    names = facts.listed(rest, lang)
    first = said(lang, "The other libraries are inside the programs and are renewed with the package", "Остальные библиотеки — внутри программ и обновляются вместе с пакетом")
    if rest:
        first += said(lang, "; %s still come%s from the system" % (names, "" if len(rest) > 1 else "s"), "; из системы пока %s %s" % ("берутся" if len(rest) > 1 else "берётся", names))
    first += "."
    # what the sources know of each, and what of it is not simply fixed in our version
    known = sum(int(re.search(r"(\d+) CVE known", v).group(1)) for k, v in facts.points().items() if k.startswith("component "))
    own = [r for r in facts.table("cve/azsupport") if r["system"] == charts.ONE and r["how"] != "the library of the system"]
    patched, other = (sum(r["how"] in x for r in own) for x in (("patch",), ("not in this build", "not affected")))
    n = lambda v: charts.number(v, lang)
    first += said(lang, " %s CVEs are known of them and of the programs themselves: %s are fixed in our versions, %s closed by our patches, %s do not concern this build ([the reason of each](facts/cve/azsupport.tsv)).",
                  " О них и о самих программах известно %s CVE: исправлены в наших версиях — %s, закрыты нашими заплатками — %s, не касаются этой сборки — %s ([причина у каждой](facts/cve/azsupport.tsv)).") % (
        n(known), n(known - patched - other - sum(r["state"] == "open" for r in own)), n(patched), n(other))
    rows = [r for r in facts.table("cve/left") if r["library"] != "glibc"]
    if not rows:
        return first + said(lang, " Nothing is open.", " Открытых нет.")
    if len(rows) == 1 and len({rows[0][s] for s in facts.SYSTEMS.values()}) == 1:
        r, v = rows[0], rows[0][charts.ONE]
        return first + " %s (%s): %s." % (said(lang, "One is open", "Открыта одна") if v == "1" else said(lang, "%s are open", "Открыто %s") % v, LIBRARY[lang].get(r["library"], r["library"]), r["why_" + lang].rstrip("."))
    can = {"no": said(lang, "no: ", "нет: "), "yes": said(lang, "yes: ", "да: "), "inside": ""}
    out = [first, "", said(lang, "How much is open in each, and whether it could be built in; one number is the same on all four systems:",
                                   "Сколько открыто в каждой и можно ли её вшить; одно число — на всех четырёх системах одинаково:"), "",
           line([said(lang, "Library", "Библиотека"), said(lang, "Open", "Открыто"), said(lang, "Could it be built in?", "Можно ли вшить?")]), "|---|---|---|"]
    for r in rows:
        n = [r[s] for s in facts.SYSTEMS.values()]
        # one number where it is the same on the four systems, or on the two of a distribution
        text = n[0]
        if len(set(n)) > 1:
            d = [(LABEL[s].split("\u00a0"), x) for s, x in zip(facts.SYSTEMS.values(), n)]
            text = ", ".join(("%s\u00a0—\u00a0%s" % (a[0][0], a[1]) if a[1] == b[1] else ", ".join(
                "%s\u00a0—\u00a0%s" % ("\u00a0".join(y[0]) if y is a or a[1] == "0" else y[0][1], y[1]) for y in (a, b) if y[1] != "0")) for a, b in (d[:2], d[2:]) if (a[1], b[1]) != ("0", "0"))
        out.append(line([LIBRARY[lang].get(r["library"], r["library"]), text, can[r["built_in"]] + r["why_" + lang]]))
    return "\n".join(out)


CASES = [("svg-as-png", "an SVG named `photo.png`: the text of a file of the server is drawn into the picture", "SVG под именем `photo.png`: в картинке — текст файла сервера"),
         ("postscript-as-jpg", "PostScript named `photo.jpg`: Ghostscript runs it", "PostScript под именем `photo.jpg`: его выполняет Ghostscript"),
         ("concat-as-mp4", "a list named `video.mp4`: another video of the server comes out", "список под именем `video.mp4`: на выходе — другое видео сервера"),
         ("text-file", "the name `text:<file>` in place of a picture: the file is drawn", "имя `text:<файл>` вместо картинки: файл нарисован"),
         ("msl-script", "the name `msl:<file>` in place of a picture: a script of ImageMagick writes files", "имя `msl:<файл>` вместо картинки: сценарий ImageMagick пишет файлы")]


def uploads(lang):
    """The files that are not what their name says: which packages of the distributions do what they were made for."""
    rows = facts.table("uploads")
    if not rows:
        return None
    if any(r["side"] == "azsupport" and r["result"] == "done" for r in rows):
        sys.exit("tables.py: facts/uploads.tsv: one of our programs did what a disguised file was made for: the text of the page says none does")
    out = [line([said(lang, "What the site is sent", "Что прислали сайту"), said(lang, "Works with the packages of", "Срабатывает у пакетов")]), "|---|---|"]
    for case, en, ru in CASES:
        who = [LABEL[s] for s in facts.SYSTEMS.values() if any(r["system"] == s and r["side"] == "distribution" and r["case"] == case and r["result"] == "done" for r in rows)]
        out.append(line([said(lang, en, ru), ", ".join(who) if who else said(lang, "none", "ни у кого")]))
    return "\n".join(out)


def distribution(lang, two, rows):
    """The table of a distribution: rows [(text, function of a system)]."""
    return "\n".join([line([said(lang, "What", "Что")] + [LABEL[s] for s in two]), "|---|---|---|"] + [line([text] + [f(s) for s in two]) for text, f in rows])


def parts(s):
    """The CVE of the count above (without glibc) by state and by mark; each number a function of the set."""
    his = facts.cve()[s]["distribution"]
    return his, lambda key: len(his[key] - his["glibc"])


def oldest(his):
    ids = his["counted"]
    year = int(facts.points()["counted"][:4]) - 3
    first = min(ids, key=lambda x: [int(y) for y in re.findall(r"\d+", x)])
    return "%d; %s" % (sum(int(x.split("-")[1]) <= year for x in ids), first)


def package(lang, s, name):
    v, day, later = facts.versions()[(s, "distribution", name)]
    if s.startswith("ubuntu"):
        text = said(lang, "the last free update of %s", "последнее бесплатное обновление — %s") if later else said(lang, "no free update since its package of %s", "с пакета от %s бесплатных обновлений нет")
        v += ", " + text % day if day else ""
    elif day:
        v += said(lang, " of %s", " от %s") % day
    return v + (said(lang, "; no ImageMagick\u00a07", "; ImageMagick\u00a07 нет") if name == "imagemagick" and v.startswith("6.") else "")


def crosscheck(lang):
    def f(s):
        x = facts.extra()[s]
        return said(lang, "%d (and possibly %d more)", "%d (и возможно ещё %d)") % (x["affected"], x["possible"])
    return f


def years(lang):
    y = int(facts.points()["counted"][:4]) - 3
    return said(lang, "\u2014 with numbers of %d and older; the oldest" % y, "— с номерами %d года и старше; самая старая" % y)


def ubuntu(lang):
    if not facts.table("versions") or not facts.points():
        return None
    marks = lambda s: ", ".join("`%s` %d" % (m, parts(s)[1]("mark:" + m)) for m in ("critical", "high", "medium", "low", "negligible") if parts(s)[1]("mark:" + m)).replace("` ", "`\u00a0") + (
        said(lang, ", none %d", ", без приоритета %d") % parts(s)[1]("mark:") if parts(s)[1]("mark:") else "")
    nofix = lambda s: len(parts(s)[0]["vulnerable"] - parts(s)[0]["pro"] - parts(s)[0]["glibc"])
    return distribution(lang, ("ubuntu-22.04", "ubuntu-24.04"), [
        ("[ffmpeg](https://launchpad.net/ubuntu/+source/ffmpeg)", lambda s: package(lang, s, "ffmpeg")),
        ("[ImageMagick](https://launchpad.net/ubuntu/+source/imagemagick)", lambda s: package(lang, s, "imagemagick")),
        (said(lang, "Open CVEs: fixed, but only for the subscribers of Ubuntu Pro", "Открытые CVE: исправлены, но только для подписчиков Ubuntu Pro"), lambda s: parts(s)[1]("pro")),
        (said(lang, "\u2014 fixed nowhere, not even in Pro", "— не исправлены нигде, даже в Pro"), nofix),
        (said(lang, "\u2014 the priority Ubuntu gives them", "— какой приоритет им даёт Ubuntu"), marks),
        (years(lang), lambda s: oldest(parts(s)[0])),
        (said(lang, "Beyond this count: not evaluated by Ubuntu yet (needs-triage)", "Сверх этого счёта: Ubuntu их ещё не оценила (needs-triage)"), lambda s: len(parts(s)[0]["not-evaluated"])),
        (said(lang, "Beyond this count: not counted by Ubuntu's tracker, but the data of Debian or the CVE record show this version affected ([our cross-check](facts/cve/extra.tsv))",
              "Сверх этого счёта: трекер Ubuntu их не считает, а по данным Debian или записи CVE эта версия затронута ([наша сверка](facts/cve/extra.tsv))"), crosscheck(lang))])


def debian(lang):
    if not facts.table("versions") or not facts.points():
        return None
    mark = lambda m: lambda s: parts(s)[1]("mark:" + m)
    return distribution(lang, ("debian-12", "debian-13"), [
        ("[ffmpeg](https://tracker.debian.org/pkg/ffmpeg)", lambda s: package(lang, s, "ffmpeg")),
        ("[ImageMagick](https://tracker.debian.org/pkg/imagemagick)", lambda s: package(lang, s, "imagemagick")),
        (said(lang, "Open CVEs, by the marks of Debian: none yet", "Открытые CVE, по пометкам Debian: пометки ещё нет"), mark("")),
        (said(lang, "\u2014 `no-dsa`: too minor for an advisory of its own", "— `no-dsa`: слишком мелкая для своего бюллетеня"), mark("no-dsa")),
        (said(lang, "\u2014 `postponed`: to be fixed together with something more important", "— `postponed`: исправят вместе с чем-то более важным"), mark("postponed")),
        (said(lang, "\u2014 `ignored`: will not be fixed in this release", "— `ignored`: исправлять в этом выпуске не будут"), mark("ignored")),
        (years(lang), lambda s: oldest(parts(s)[0])),
        (said(lang, "Beyond this count: `unimportant`, by the judgement of Debian the built packages are not affected", "Сверх этого счёта: `unimportant`, по оценке Debian, на собранные пакеты не влияет"), mark("unimportant")),
        (said(lang, "Beyond this count: not counted by Debian's tracker, but the data of Ubuntu or the CVE record show this version affected ([our cross-check](facts/cve/extra.tsv))",
              "Сверх этого счёта: трекер Debian их не считает, а по данным Ubuntu или записи CVE эта версия затронута ([наша сверка](facts/cve/extra.tsv))"), crosscheck(lang))])


TABLES = {"holes": holes, "libraries": libraries, "space": space, "photo": price("jpg", 1), "video": price("av1", 0), "preset": preset, "elsewhere": elsewhere, "work": work,
          "manticore": manticore, "glibc": glibc, "left": left, "uploads": uploads, "ubuntu": ubuntu, "debian": debian}


# --- facts/speed.md -------------------------------------------------------------------------------

SSIM2 = "https://github.com/cloudinary/ssimulacra2"
VMAF = "https://github.com/Netflix/vmaf"
VMAF_SCALE = "https://medium.com/netflix-techblog/vmaf-the-journey-continues-44b51ee9ed12"


def speed_page(lang):
    """facts/speed.md, facts/speed.ru.md: every format and every task on the four systems."""
    import charts
    sp, q = facts.speed(), facts.quality()
    if not any(sp.values()) or not any(q.values()):
        return None
    t = lambda en, ru: said(lang, en, ru)
    sysv = {(r["system"], r["part"], r["key"]): r["value"] for r in facts.table("systems")}
    S = list(facts.SYSTEMS.values())
    head = lambda first: [line([first] + [LABEL[s] for s in S]), "|---|---|---|---|---|"]
    tasks = list(dict.fromkeys(k for s in S for k in sp[s]))

    def pair(a, b):
        """Theirs and ours: one text where it is the same."""
        return a if a == b else "%s → %s" % (a or "—", b or "—")

    o = [t("# Time, size and memory", "# Время, размер и память"), "", t("**English** · [Русский](speed.ru.md)", "[English](speed.md) · **Русский**"), "",
         t("The programs of the distribution against ours, in turn, on one machine of GitHub for each system, in a clean container of it with every update "
           "([measure.yml](../.github/workflows/measure.yml)). Ours are the packages for x86-64-v3, as the installation takes them on such a processor. First the distribution, then ours; a number alone is the same on both sides.",
           "Программы дистрибутива против наших, по очереди, на одной машине GitHub для каждой системы, в её чистом контейнере со всеми обновлениями "
           "([measure.yml](../.github/workflows/measure.yml)). Наши — пакеты для x86-64-v3, какие и ставятся на таком процессоре. Сначала дистрибутив, потом наши; одно число — одинаково у обоих."), "",
         line([t("System", "Система"), t("Table", "Таблица"), t("Machine", "Машина"), t("Measured", "Замер"), t("Run", "Прогон")]), "|---|---|---|---|---|"]
    for s in S:
        for part, name in (("encode", t("the same quality", "то же качество")), ("speed", t("the same command", "та же команда"))):
            o.append(line([LABEL[s], name, "%s, %s %s" % (sysv[(s, part, "processor")].replace("(R)", ""), sysv[(s, part, "threads")], t("threads", "потока")), sysv[(s, part, "measured")],
                           "[%s](%s)" % (sysv[(s, part, "run")].rsplit("/", 1)[1], sysv[(s, part, "run")])]))

    # --- one job, one quality
    o += ["", t("## Time and size at the same quality", "## Время и размер при том же качестве"), "",
          t("The pictures of the page and the last three lines of its table of other work. Both numbers are of one job ([encode.py](../tools/measure/encode.py)): every file is made several times, the two sides in turn, and its time is the median; "
            "its quality is measured afterwards, on one machine with one decoder ([score.py](../tools/measure/score.py)). The size and the time at a quality lie between the two files next to it.",
            "Картинки страницы и последние три строки её таблицы другой работы. Оба числа — из одной работы ([encode.py](../tools/measure/encode.py)): каждый файл делается несколько раз, две стороны по очереди, его время — медиана; "
            "качество меряется потом, на одной машине и одним декодером ([score.py](../tools/measure/score.py)). Размер и время при нужном качестве лежат между двумя соседними файлами."), "",
          t("- Photos: the 24 of the Kodak suite, 768×512, the mean of one. The quality: [SSIMULACRA2](%s) %d of 100, high: with no original beside it the loss is not noticed.",
            "- Фото: 24 снимка набора Kodak, 768×512, среднее на один. Качество: [SSIMULACRA2](%s) %d из 100, высокое: без оригинала рядом потерь не заметно.") % (SSIM2, facts.SSIM),
          t("- Videos: 100 frames of 1080p of pedestrian_area, tractor and crowd_run of Xiph.org, ten seconds in all, encoded from copies without loss. The quality: [VMAF](%s) %d; its scale goes [from 20, bad, to 100, excellent](%s).",
            "- Видео: по 100 кадров 1080p из pedestrian_area, tractor и crowd_run с Xiph.org, вместе десять секунд, кодируются из копий без потерь. Качество: [VMAF](%s) %d; её шкала — [от 20, плохо, до 100, отлично](%s).") % (VMAF, facts.VMAF, VMAF_SCALE),
          t("- WebP: at `-quality 75`, where the two sides write the same file. ImageMagick of Ubuntu 24.04 writes every WebP at it, whatever `-quality` says.",
            "- WebP: с `-quality 75`, где обе стороны пишут один и тот же файл. ImageMagick из Ubuntu 24.04 любой WebP сжимает так, что бы ни стояло в `-quality`."),
          t("- AV1: SVT-AV1 at `-preset 8` on both sides. Ubuntu 22.04 has none: its libaom there, `%s`, the fastest its good mode goes.",
            "- AV1: SVT-AV1 с `-preset 8` у обеих сторон. В Ubuntu 22.04 его нет: там её libaom, `%s`, быстрее его обычный режим не умеет.") % "-cpu-used 8 -row-mt 1", ""] + head(t("Format", "Формат"))
    cell = lambda x: x and "%s, %s" % (charts.size_of(x[0], lang), charts.ms(x[1], lang))
    for what, name in (("jpg", "JPEG"), ("webp", "WebP"), ("avif", "AVIF"), ("h264", "H.264, `-preset medium`"), ("av1", "AV1"), ("av1-6", t("AV1, ours at `-preset 6`", "AV1, наш с `-preset 6`"))):
        o.append(line([name] + [pair(cell(q[s].get(what, {}).get("distribution")), cell(q[s].get(what, {}).get("azsupport"))) for s in S]))
    o += ["", t("The encoders of the distribution: ", "Кодеры дистрибутива: ") + "; ".join(
        "%s — %s" % (LABEL[s], ", ".join("%s %s" % (r["key"].split()[1], facts.upstream(r["value"])) for r in facts.table("systems") if r["system"] == s and r["part"] == "encode" and re.match(r"package lib(x264|svtav1enc|aom|webp7|jpeg)", r["key"]))) for s in S) + ".", "",
        t("Ours: x264, SVT-AV1 (video and AVIF), libwebp and mozjpeg of [inside.tsv](inside.tsv), the same on every system.", "Наши: x264, SVT-AV1 (видео и AVIF), libwebp и mozjpeg из [inside.tsv](inside.tsv), одинаковые на всех системах.")]

    # --- one command
    o += ["", t("## The same command", "## Та же команда"), "",
          t("What a server waits for, [speed.py](../tools/measure/speed.py): the same command of both sides. Of JPEG, AVIF and AV1 the two have another encoder, and the same setting is not the same quality: for those the table above. "
            "The large photo has 9.4 megapixels (4608×2048) and becomes 1280 px wide; the video is 12 seconds of 1080p; the thumbnails are 24 photos of 768×512, a program for each, one after the other.",
            "Чего ждёт сервер, [speed.py](../tools/measure/speed.py): одна и та же команда у обеих сторон. У JPEG, AVIF и AV1 кодеры разные, и та же настройка — ещё не то же качество: для них — таблица выше. "
            "Большое фото — 9,4 мегапикселя (4608×2048), на выходе 1280 px в ширину; видео — 12 секунд 1080p; превью — 24 снимка 768×512, на каждый — своя программа, одна за другой.")]

    def every(title, key, text, note):
        o.extend(["", "### " + title, "", note, ""] + head(t("Task", "Задача")))
        for task in tasks:
            cells = []
            for s in S:
                a, b = (sp[s].get(task, {}).get(side, {}) for side in ("distribution", "azsupport"))
                cells.append("" if not a and not b else pair(t("does not open it", "не открывает") if "none" in a else text(a[key]) if a.get(key) is not None else None, text(b[key]) if b.get(key) is not None else None))
            if any(cells):
                o.append(line([t(*TASKS[task])] + cells))

    every(t("Time", "Время"), "wall", lambda v: charts.ms(v, lang), t("From the start of the program to its end, the median of the rounds.", "От запуска программы до её конца, медиана запусков."))
    every(t("Time of the processor", "Время процессора"), "cpu", lambda v: charts.ms(v, lang), t("All threads together: what the work costs a server that has more to do. Our ImageMagick works in one thread.",
          "Все потоки вместе: во что работа обходится серверу, который занят и другим. Наш ImageMagick работает в один поток."))
    every(t("Memory", "Память"), "rss", lambda v: charts.number(v, lang) + t("\u00a0MB", "\u00a0МБ"), t("The most the program held at once.", "Сколько программа держала самое большее."))
    o += ["", t("### The spread of the rounds", "### Разброс запусков"), "", t("The longest less the shortest, in % of the median; in brackets how many rounds.", "Самый долгий минус самый короткий, в % медианы; в скобках — сколько запусков."), ""] + head(t("Task", "Задача"))
    spread = lambda x: "%.0f%% (%d)" % (x["spread"], x["rounds"]) if "spread" in x else "—"
    for task in tasks:
        o.append(line([t(*TASKS[task])] + ["%s → %s" % tuple(spread(sp[s][task].get(side, {})) for side in ("distribution", "azsupport")) if task in sp[s] else "" for s in S]))

    # --- the commands: ours of every task, and those of the distribution that are another one but for the path
    his, seen = [], set()
    plain = lambda x: re.sub(r"\b(distribution|azsupport)\.", "x.", re.sub(r"^\S+/(magick|convert|ffmpeg)\b", lambda m: "ffmpeg" if m[1] == "ffmpeg" else "magick", x))
    o += ["", t("### The commands", "### Команды"), "", "```"]
    for task in [x for x in tasks if not x.endswith("-plugin")]:
        o.append(next(sp[s][task]["azsupport"]["command"] for s in S if "command" in sp[s][task].get("azsupport", {})))
        seen.add(plain(o[-1]))
        his += [(s, x) for s in S for x in [sp[s][task].get("distribution", {}).get("command")] if x and plain(x) not in seen]
    o += ["```", "", t("The other side is the same with `/usr/bin` (`convert` where it is ImageMagick 6)", "Другая сторона — то же с `/usr/bin` (`convert`, где это ImageMagick 6)") + (
        t("; but AV1 on ", "; но AV1 в ") + "; ".join("%s: `%s`" % (LABEL[s], x[x.index("-c:v"):x.index(" -an")]) for s, x in his if "-c:v" in x) if his else "") + ".", "",
        t("Every round: [speed.tsv](speed.tsv); every file, its time and its quality: [images.tsv](images.tsv), [videos.tsv](videos.tsv); the pictures and the videos: [inputs.tsv](inputs.tsv).",
          "Каждый запуск — [speed.tsv](speed.tsv); каждый файл, его время и качество — [images.tsv](images.tsv), [videos.tsv](videos.tsv); картинки и ролики — [inputs.tsv](inputs.tsv)."), "", facts.brand("CR_FOOT")]
    return "\n".join(o) + "\n"


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        sys.exit(__doc__)
    numbers, old = facts.numbers(), []
    for page, lang in (("README.md", "en"), ("README.ru.md", "ru"), ("facts/README.md", "en"), ("facts/README.ru.md", "ru")):
        p = os.path.join(facts.ROOT, page)
        text = open(p, encoding="utf-8").read()

        def table(m):
            if m.group(1) not in TABLES:
                sys.exit("tables.py: %s: no table %s" % (page, m.group(1)))
            t = TABLES[m.group(1)](lang)
            return m.group(0) if t is None else "<!--table:%s-->\n%s\n<!--/table-->" % (m.group(1), t)

        def number(m):
            v = numbers.get(m.group(1))
            return m.group(0) if v is None else "<!--n:%s-->%s<!--/n-->" % (m.group(1), v[lang == "ru"])

        new = NUMBER.sub(number, TABLE.sub(table, text))
        # a line that begins with a mark is a block of HTML of its own for GitHub, not a line of the paragraph
        bad = [i for i, x in enumerate(new.split("\n"), 1) if x.lstrip().startswith("<!--n:")]
        if bad:
            sys.exit("tables.py: %s: the lines %s begin with a mark: move it into the line" % (page, ", ".join(map(str, bad))))
        if new != text:
            old.append(page)
            if not check:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(new)
    for name, lang in (("speed.md", "en"), ("speed.ru.md", "ru")):
        p, new = os.path.join(facts.FACTS, name), speed_page(lang)
        if new and (not os.path.exists(p) or open(p, encoding="utf-8").read() != new):
            old.append("facts/" + name)
            if not check:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(new)
    for x in facts.claims():
        print("the text of the pages says, and facts/ do not any more: %s" % x)
    if check:
        for p in old:
            print("not as facts/ are: %s" % p)
        sys.exit(1 if old else 0)
    print("tables.py: %s" % (", ".join(old) + " changed" if old else "nothing changed"))


if __name__ == "__main__":
    main()
