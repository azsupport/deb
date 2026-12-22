#!/usr/bin/env python3
# Copyright (c) aZsupport.com, https://azsupport.com (BSD-2-Clause)
"""tables.py - the tables and the numbers of the pages that come from facts/ (tools/facts.py): in README.md and README.ru.md
the text from <!--table:NAME--> to <!--/table-->, and every number between <!--n:KEY--> and <!--/n--> whose key
tools/facts.py knows (its command numbers); a number of another key stays as it is. And facts/speed.md and speed.ru.md, the
measurements of speed and size of every system.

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


def others(values, lang, text=str, first=("theirs", "из системы"), noise=0):
    """The systems that the picture beside it does not show: {system: (theirs, ours)}, in the unit of the picture; the better side
    bold, both where they are the same; None: that side cannot do it."""
    import charts
    out = [line(["", said(lang, *first), said(lang, "ours", "от нас")]), "|---|--:|--:|"]
    for s in facts.SYSTEMS.values():
        if s != charts.ONE and s in values:
            v = values[s]
            good = [v[i] is not None and (v[1 - i] is None or v[i] <= v[1 - i] * (1 + noise)) for i in (0, 1)]
            out.append(line([LABEL[s]] + [("**%s**" if good[i] else "%s") % (said(lang, "cannot", "не умеет") if v[i] is None else text(v[i])) for i in (0, 1)]))
    return "\n".join(out)


def holes(lang):
    return others(facts.holes(), lang) if facts.points() else None


def libraries(lang):
    d = facts.files()
    return others({s: tuple(d[s][side]["both"]["libraries"] for side in ("distribution", "azsupport")) for s in d if d[s]["distribution"]}, lang)


def space(lang):
    d = facts.install()
    return others({s: tuple(d[s][side]["both"][2] / 1e6 for side in ("distribution", "azsupport")) for s in d if d[s]["distribution"]}, lang, lambda v: "%d" % round(v))


def times(task, unit):
    """The time of a task on the other systems, in the unit of its picture: s or ms."""
    def f(lang):
        import charts
        d = facts.speed()
        if not any(d.values()):
            return None
        text = (lambda v: charts.number(v / 1000, lang, 1)) if unit == "s" else (lambda v: "%d" % round(v))
        return others({s: tuple(d[s][task][side].get("wall") for side in ("distribution", "azsupport")) for s in d if task in d[s]}, lang, text, noise=charts.NOISE)
    return f


def manticore(lang):
    d = facts.manticore()
    return others({s: tuple(d[s][k][1] / 1e6 for k in ("software", "32")) for s in d if "software" in d[s] and "32" in d[s]}, lang, lambda v: "%d" % round(v), first=("theirs", "от авторов"))


def left(lang):
    """Where the libraries besides glibc come from, what is open in them in our packages, a line per library, and whether it could be
    built in; nothing open or one library alone: a sentence, no table."""
    if not facts.points():
        return None
    # what our programs still load of the system, by the source packages of the files (gcc-14 is gcc)
    rest = sorted({re.sub(r"-\d+$", "", r["source"]) for r in facts.table("elf") if r["side"] == "azsupport" and r["kind"] != "program"} - {"glibc"}, key=lambda x: (x != "gcc", x))
    names = [LIBRARY[lang].get(x, x) for x in rest]
    names = said(lang, " and ", " и ").join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)
    first = said(lang, "The other libraries are inside the programs and are renewed with the package", "Остальные библиотеки — внутри программ и обновляются вместе с пакетом")
    if rest:
        first += said(lang, "; %s still come%s from the system" % (names, "" if len(rest) > 1 else "s"), "; из системы пока %s %s" % ("берутся" if len(rest) > 1 else "берётся", names))
    first += ". "
    rows = [r for r in facts.table("cve/left") if r["library"] != "glibc"]
    if not rows:
        return first + said(lang, "Nothing is open now, in them or in the programs themselves: every known CVE is closed, [with the reason of each](facts/cve/azsupport.tsv).",
                            "Сейчас ни в них, ни в самих программах ничего не открыто: каждая известная CVE закрыта, [с причиной у каждой](facts/cve/azsupport.tsv).")
    if len(rows) == 1 and len({rows[0][s] for s in facts.SYSTEMS.values()}) == 1:
        r, n = rows[0], rows[0]["ubuntu-24.04"]
        return first + "%s (%s): %s." % (said(lang, "One is open", "Открыта одна") if n == "1" else said(lang, "%s are open", "Открыто %s") % n, LIBRARY[lang].get(r["library"], r["library"]), r["why_" + lang].rstrip("."))
    can = {"no": said(lang, "no: ", "нет: "), "yes": said(lang, "yes: ", "да: "), "inside": ""}
    out = [first.strip(), "", said(lang, "How much is open in each, and whether it could be built in; one number is the same on all four systems:",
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
    ids = his["open"] - his["glibc"]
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
        (said(lang, "Open CVEs by the marks of Debian: `unimportant`", "Открытые CVE по пометкам Debian: `unimportant`"), mark("unimportant")),
        (said(lang, "\u2014 `ignored`: will not be fixed in this release", "— `ignored`: исправлять в этом выпуске не будут"), mark("ignored")),
        ("\u2014 `postponed`" if lang == "en" else "— `postponed`", mark("postponed")), ("\u2014 `no-dsa`" if lang == "en" else "— `no-dsa`", mark("no-dsa")),
        (said(lang, "\u2014 without a mark", "— без пометки"), mark("")),
        (years(lang), lambda s: oldest(parts(s)[0])),
        (said(lang, "Beyond this count: not counted by Debian's tracker, but the data of Ubuntu or the CVE record show this version affected ([our cross-check](facts/cve/extra.tsv))",
              "Сверх этого счёта: трекер Debian их не считает, а по данным Ubuntu или записи CVE эта версия затронута ([наша сверка](facts/cve/extra.tsv))"), crosscheck(lang))])


def verdict(his, ours, lang, more, less, same):
    """Ours against theirs in words: "2.4 times faster", "14% smaller", "78% longer"; under 5% it is the same."""
    if abs(ours / his - 1) < .05:
        return same
    if ours < his:
        if his / ours >= 2:
            x = his / ours
            return less[1] % ("%.0f" % x if x >= 10 else ("%.1f" % x).replace(".", "," if lang == "ru" else "."))
        return less[0] % (100 * (1 - ours / his))
    if ours / his >= 2:
        return more[1] % ("%.1f" % (ours / his)).replace(".", "," if lang == "ru" else ".")
    return more[0] % (100 * (ours / his - 1))


def speed(lang):
    """The time of the same work on Ubuntu 24.04, and which side is better, in words, without what the pictures and the text above
    it say already. The four systems: facts/speed.md."""
    import charts
    d = facts.speed()[charts.ONE]
    if not d:
        return None
    shown = {"av1-720p", "thumbs24", "x264-720p"}
    out = [line(["", said(lang, "from Ubuntu", "из Ubuntu"), said(lang, "from us", "от нас"), said(lang, "ours is", "у нас")]), "|---|--:|--:|--:|"]
    for task, en, ru in charts.TASKS:
        if task in shown:
            continue
        a, b = d[task]["distribution"], d[task]["azsupport"]
        if "none" in a:
            out.append(line([said(lang, en, ru), said(lang, "cannot read it", "не открывает"), charts.ms(b["wall"], lang), said(lang, "**possible**", "**можно**")]))
            continue
        v = verdict(a["wall"], b["wall"], lang, (said(lang, "%.0f%% longer", "на %.0f%% дольше"), said(lang, "%s times longer", "в %s раза дольше")),
                    (said(lang, "**%.0f%% faster**", "**на %.0f%% быстрее**"), said(lang, "**%s times faster**", "**в %s раза быстрее**")), said(lang, "the same", "так же"))
        out.append(line([said(lang, en, ru), charts.ms(a["wall"], lang), charts.ms(b["wall"], lang), v]))
    return "\n".join(out)


def size(lang):
    """The size of a file at the same quality on Ubuntu 24.04, and which side is better, in words."""
    import charts
    q = facts.quality()[charts.ONE]
    if not q:
        return None
    out = [line([said(lang, "a file of the same quality", "файл того же качества"), said(lang, "from Ubuntu", "из Ubuntu"), said(lang, "from us", "от нас"), said(lang, "ours is", "наш")]), "|---|--:|--:|--:|"]
    for k, en, ru in (("jpg", "photo, JPEG", "фото, JPEG"), ("webp", "photo, WebP", "фото, WebP"), ("avif", "photo, AVIF", "фото, AVIF"), ("h264", "video, H.264", "видео, H.264"), ("av1", "video, AV1", "видео, AV1")):
        r = q.get(k)
        if not r:
            continue
        if r["distribution"] is None:
            out.append(line([said(lang, en, ru), said(lang, "one size at any `-quality`", "один при любом `-quality`") if k == "webp" else said(lang, "no encoder", "нет кодера"),
                             charts.size_of(r["azsupport"], lang), said(lang, "**obeys `-quality`**", "**слушает `-quality`**") if k == "webp" else said(lang, "**possible**", "**можно**")]))
            continue
        v = verdict(r["distribution"], r["azsupport"], lang, (said(lang, "%.0f%% bigger", "на %.0f%% больше"), said(lang, "%s times bigger", "в %s раза больше")),
                    (said(lang, "**%.0f%% smaller**", "**на %.0f%% меньше**"), said(lang, "**%s times smaller**", "**в %s раза меньше**")), said(lang, "the same", "такой же"))
        out.append(line([said(lang, en, ru), charts.size_of(r["distribution"], lang), charts.size_of(r["azsupport"], lang), v]))
    return "\n".join(out)


TABLES = {"holes": holes, "libraries": libraries, "space": space, "video": times("av1-720p", "s"), "photo": times("thumbs24", "ms"), "manticore": manticore, "glibc": glibc, "left": left, "uploads": uploads, "speed": speed, "size": size, "ubuntu": ubuntu, "debian": debian}


# --- facts/speed.md -------------------------------------------------------------------------------

def speed_page(lang):
    """facts/speed.md, facts/speed.ru.md: every task and every format on the four systems."""
    import charts
    sp, q = facts.speed(), facts.quality()
    if not any(sp.values()):
        return None
    t = lambda en, ru: said(lang, en, ru)
    sysv = {(r["system"], r["part"], r["key"]): r["value"] for r in facts.table("systems")}
    names = dict((k, (en, ru)) for k, en, ru in charts.TASKS)
    names.update({"start-magick": ("ImageMagick starts", "запуск ImageMagick"), "photo-jpeg-360": ("photo to JPEG, 360 px", "фото в JPEG, 360 px"), "x264-1080p": ("video to H.264, 1080p", "видео в H.264, 1080p")})
    S = list(facts.SYSTEMS.values())
    none = lambda why: t("no encoder", "нет кодера") if why.startswith("not in") else t("fails", "не открывает")
    o = [t("# Speed, memory and the size at the same quality", "# Скорость, память и размер при том же качестве"), "",
         t("**English** · [Русский](speed.ru.md)", "[English](speed.md) · **Русский**"), "",
         t("The programs of the distribution against ours, in turn, on one machine of GitHub for each system, in a clean container of it with every update "
           "([measure.yml](../.github/workflows/measure.yml), [speed.py](../tools/measure/speed.py), [encode.py](../tools/measure/encode.py), [score.py](../tools/measure/score.py)). First the distribution, then ours; a number alone is the same on both sides.",
           "Программы дистрибутива против наших, по очереди, на одной машине GitHub для каждой системы, в её чистом контейнере со всеми обновлениями "
           "([measure.yml](../.github/workflows/measure.yml), [speed.py](../tools/measure/speed.py), [encode.py](../tools/measure/encode.py), [score.py](../tools/measure/score.py)). Сначала дистрибутив, потом наши; одно число — одинаково у обоих."), "",
         line([t("System", "Система"), t("Machine", "Машина"), t("Measured", "Замер"), t("Run", "Прогон")]), "|---|---|---|---|"]
    for s in S:
        o.append(line([LABEL[s], "%s, %s %s" % (sysv[(s, "speed", "processor")].replace("(R)", ""), sysv[(s, "speed", "threads")], t("threads", "потока")), sysv[(s, "speed", "measured")],
                       "[%s](%s)" % (sysv[(s, "speed", "run")].rsplit("/", 1)[1], sysv[(s, "speed", "run")])]))

    def pair(a, b, text):
        x, y = text(a) if a is not None else None, text(b) if b is not None else None
        return x if x == y else "%s → %s" % (x or "—", y or "—")

    def tasks(title, key, text, note):
        o.extend(["", "## " + title, "", note, "", line([t("Task", "Задача")] + [LABEL[s] for s in S]), "|---|---|---|---|---|"])
        for task in dict.fromkeys(k for s in S for k in sp[s]):
            cells = []
            for s in S:
                a, b = sp[s][task].get("distribution", {}), sp[s][task].get("azsupport", {})
                if "none" in a:
                    cells.append("%s → %s" % (none(a["none"]), text(b[key])) if b.get(key) is not None else "—")
                else:
                    cells.append(pair(a.get(key), b.get(key), text) if a.get(key) is not None or b.get(key) is not None else None)
            if any(cells):
                o.append(line([t(*names[task])] + [c or "" for c in cells]))

    tasks(t("Time", "Время"), "wall", lambda v: charts.ms(v, lang), t("From the start of the program to its end, the median of the rounds. The photo has 9.4 megapixels (4608×2048) and becomes 1280 px wide; the video is 12 seconds of 1080p; "
          "the thumbnails are 24 photos of 768×512, a program for each, one after the other.",
          "От запуска программы до её конца, медиана запусков. Фото — 9,4 мегапикселя (4608×2048), на выходе 1280 px в ширину; видео — 12 секунд 1080p; превью — 24 снимка 768×512, на каждый — своя программа, одна за другой."))
    tasks(t("Time of the processor", "Время процессора"), "cpu", lambda v: charts.ms(v, lang), t("All threads together: what the work costs a server that has more to do. Our ImageMagick works in one thread.", "Все потоки вместе: во что работа обходится серверу, который занят и другим. Наш ImageMagick работает в один поток."))
    tasks(t("Memory", "Память"), "rss", lambda v: charts.number(v, lang) + t("\u00a0MB", "\u00a0МБ"), t("The most the program held at once.", "Сколько программа держала самое большее."))
    o += ["", t("## The spread of the rounds", "## Разброс запусков"), "", t("The longest less the shortest, in % of the median; in brackets how many rounds.", "Самый долгий минус самый короткий, в % медианы; в скобках — сколько запусков."), "",
          line([t("Task", "Задача")] + [LABEL[s] for s in S]), "|---|---|---|---|---|"]
    for task in dict.fromkeys(k for s in S for k in sp[s]):
        o.append(line([t(*names[task])] + ["%s → %s" % tuple("—" if "none" in x else "%.0f%% (%d)" % (x["spread"], x["rounds"]) for x in (sp[s][task]["distribution"], sp[s][task]["azsupport"])) for s in S]))
    o += ["", t("## Size at the same quality", "## Размер при том же качестве"), "",
          t("Photos: the 24 of the Kodak suite, each encoded at ten or eleven qualities; the size at SSIMULACRA2 %d (high quality) lies between the two files next to it, the mean of the photos. Videos: three clips of 100 frames of 1080p "
            "(pedestrian_area, tractor, crowd_run of Xiph.org) at six CRF; the size at VMAF %d, the three together. In brackets how much bigger or smaller ours is." % (facts.SSIM, facts.VMAF),
            "Фото: 24 снимка набора Kodak, каждый — в десяти-одиннадцати качествах; размер при SSIMULACRA2 %d (высокое качество) — между двумя соседними файлами, среднее снимков. Видео: три ролика по 100 кадров 1080p "
            "(pedestrian_area, tractor, crowd_run с Xiph.org) в шести CRF; размер при VMAF %d, все три вместе. В скобках — насколько наш больше или меньше." % (facts.SSIM, facts.VMAF)), "",
          line([t("Format", "Формат")] + [LABEL[s] for s in S]), "|---|---|---|---|---|"]
    say = {"jpg": "JPEG", "webp": "WebP", "avif": "AVIF", "h264": t("H.264, `-preset medium`", "H.264, `-preset medium`"), "av1": "AV1, `-preset 8`"}
    for p in sorted({k for s in S for k in q[s] if k.startswith("av1-") and k != "av1-8"}, reverse=True):
        say[p] = t("AV1, ours at `-preset %s`, the distribution at 8", "AV1, наш с `-preset %s`, дистрибутив с 8") % p[4:]
    for what, name in say.items():
        cells = []
        for s in S:
            r = q[s].get(what)
            if r is None:
                cells.append("—")
                continue
            his = r["distribution"] or (q[s]["av1"]["distribution"] if what.startswith("av1-") else None)
            wall = lambda x: ""
            if what.startswith("av1"):
                w0, w1 = q[s]["av1"]["wall"]["distribution"], r["wall"]["azsupport"]
                wall = lambda x: t("; the time ×%.2f", "; время ×%.2f") % (w1 / w0) if w0 else ""
            if his is None:
                cells.append(("%s → %s" % (t("one size alone, whatever `-quality`", "один размер при любом `-quality`") if what == "webp" else t("no encoder", "нет кодера"), charts.size_of(r["azsupport"], lang))))
            else:
                d = 100 * (r["azsupport"] / his - 1)
                cells.append(pair(his, r["azsupport"], lambda v: charts.size_of(v, lang)) + (" (%+.0f%%%s)" % (d, wall(0)) if abs(d) >= .5 or wall(0) else ""))
        o.append(line([name] + [c.replace(".", ",") if lang == "ru" and "×" in c else c for c in cells]))
    made = collections.OrderedDict((sysv[(s, "encode", "run")], sysv.get((s, "encode", "measured"), "")[:10]) for s in S if (s, "encode", "run") in sysv)
    o += ["", t("Encoded and compared by ", "Закодировано и сравнено: ") + ", ".join("[%s](%s)" % (r.rsplit("/", 1)[1], r) + (t(" of ", " от ") + facts.dmy(d) if d else "") for r, d in made.items()) + t(
        ", the two sides in turn on one machine for each system; the times are those of all the files of a row together.", ", две стороны по очереди на одной машине для каждой системы; время — всех файлов строки вместе.")] if made else []
    o += ["", t("The encoders of the distribution: ", "Кодеры дистрибутива: ") + "; ".join(
        "%s — %s" % (LABEL[s], ", ".join("%s %s" % (r["key"].split()[1], facts.upstream(r["value"])) for r in facts.table("systems") if r["system"] == s and r["part"] == "encode" and re.match(r"package lib(x264|svtav1enc|aom|webp7|jpeg)", r["key"]))) for s in S) + ".", "",
        t("Ours: x264, SVT-AV1 (video and AVIF), libwebp and mozjpeg of [inside.tsv](inside.tsv), the same on every system.", "Наши: x264, SVT-AV1 (видео и AVIF), libwebp и mozjpeg из [inside.tsv](inside.tsv), одинаковые на всех системах."), "",
        t("## The commands", "## Команды"), "", "```"]
    for task in dict.fromkeys(k for s in S for k in sp[s]):
        o.append(next(sp[s][task]["azsupport"]["command"] for s in S if "command" in sp[s][task].get("azsupport", {})))
    o += ["```", "", t("The other side is the same with `/usr/bin`. Every round: [speed.tsv](speed.tsv); every file and its quality: [images.tsv](images.tsv), [videos.tsv](videos.tsv); the pictures and the videos: [inputs.tsv](inputs.tsv).",
                      "Другая сторона — то же с `/usr/bin`. Каждый запуск — [speed.tsv](speed.tsv); каждый файл и его качество — [images.tsv](images.tsv), [videos.tsv](videos.tsv); картинки и ролики — [inputs.tsv](inputs.tsv)."), "", "© [aZsupport.com](https://azsupport.com)"]
    return "\n".join(o) + "\n"


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        sys.exit(__doc__)
    numbers, old = facts.numbers(), []
    for page, lang in (("README.md", "en"), ("README.ru.md", "ru")):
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
