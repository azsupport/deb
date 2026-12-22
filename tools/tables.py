#!/usr/bin/env python3
# Copyright (c) aZsupport.com, https://azsupport.com (BSD-2-Clause)
"""tables.py - the tables and the numbers of the pages that come from facts/ (tools/facts.py): in README.md and README.ru.md
the text from <!--table:NAME--> to <!--/table-->, and every number between <!--n:KEY--> and <!--/n--> whose key
tools/facts.py knows (its command numbers); a number of another key stays as it is.

  python3 -I tools/tables.py            all of them again
  python3 -I tools/tables.py --check    1 when a page is not as the tables are (nothing written)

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
    """What is open in glibc, a line per system: how many, how the distribution marks them, the old ones, those Debian 13 has
    fixed already."""
    rows = facts.table("cve/glibc")
    if not rows:
        return None
    # the lists of the systems have the columns of the table of glibc under their names
    out = [line([said(lang, "System", "Система"), said(lang, "Open", "Открыто"), said(lang, "The marks of the distribution", "Пометки дистрибутива"),
                 said(lang, "Of 2019 and older", "2019 года и старше"), said(lang, "Fixed in Debian 13 already", "Уже исправлены в Debian 13")]),
           "|---|---|---|---|---|"]
    for s in facts.SYSTEMS.values():
        here = [r for r in rows if r[s] and "not evaluated" not in r[s]]
        later = [r for r in rows if "not evaluated" in r[s]]
        n = collections.Counter("" if r[s] == "no mark" else r[s] for r in here)
        # a no-break space: a number stays with its mark
        marks = ["%s\u00a0%d" % ("`%s`" % m if m else said(lang, "no mark yet", "без пометки"), n[m]) for m in sorted(n, key=lambda m: (-n[m], MARKS.index(m)))]
        marks = ", ".join(marks) + (said(lang, "; %d more not evaluated yet", "; ещё не оценено %d") % len(later) if later else "")
        old = [r for r in here if int(r["cve"].split("-")[1]) <= 2019]
        fixed = [r for r in here if r["fixed_13"] and r["fixed_13"] != "not listed"]
        out.append(line([LABEL[s], len(here), marks, len(old), "" if s == "debian-13" else len(fixed)]))
    return "\n".join(out)


def left(lang):
    """What is open in our packages, a line per library, and whether it could be built in."""
    rows = facts.table("cve/left")
    if not rows:
        return None
    can = {"no": said(lang, "no: ", "нет: "), "yes": said(lang, "yes: ", "да: "), "inside": ""}
    out = [line([said(lang, "Library", "Библиотека")] + [LABEL[s] for s in facts.SYSTEMS.values()] + [said(lang, "Could it be built in?", "Можно ли вшить?")]),
           "|---|---|---|---|---|---|"]
    for r in rows:
        out.append(line([LIBRARY[lang].get(r["library"], r["library"])] + [r[s] if r[s] != "0" else "" for s in facts.SYSTEMS.values()] + [can[r["built_in"]] + r["why_" + lang]]))
    return "\n".join(out)


TABLES = {"glibc": glibc, "left": left}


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
        bad = [i for i, x in enumerate(new.split("\n"), 1) if x.startswith("<!--n:")]
        if bad:
            sys.exit("tables.py: %s: the lines %s begin with a mark: move it into the line" % (page, ", ".join(map(str, bad))))
        if new != text:
            old.append(page)
            if not check:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(new)
    if check:
        for p in old:
            print("not as facts/ are: %s" % p)
        sys.exit(1 if old else 0)
    print("tables.py: %s" % (", ".join(old) + " changed" if old else "nothing changed"))


if __name__ == "__main__":
    main()
