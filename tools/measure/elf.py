#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""elf.py <loads.tsv> <elf.tsv> <calls.tsv>: the libraries that ffmpeg and ImageMagick load, those of the distribution and
ours, and what readelf says of each file.

The files looked at (the same list as that of the counts of CVE, tools/debian-cve-gather.sh of azsupport/php-src): of the
distribution ffmpeg and ffprobe; the program of ImageMagick (convert-im6.q16, magick-im7.q16 on Debian 13), every coder and
filter module of it, the plugins of libheif, and gs (Ghostscript, which it starts for PostScript and PDF); of ours ffmpeg,
ffprobe and magick, which have no modules. ldd names the libraries each of them loads, at every level.

  loads.tsv  side, program, file, library: a line for each library a file loads
  calls.tsv  side, file, function: every function that our programs call in the libraries of the system (the undefined
             symbols of readelf --dyn-syms), those of C++ in words
  elf.tsv    side, program, file, package, source (its source package), version, bytes, and of readelf: type (DYN:
             position independent), relro (the segment GNU_RELRO), bind_now (BIND_NOW or NOW in the flags: with relro the
             full RELRO), ssp (it calls __stack_chk_fail), fortify (how many functions __*_chk it calls), cet (the note of
             x86: IBT, SHSTK), execstack (GNU_STACK with E), runpath
"""
import collections
import glob
import os
import re
import subprocess
import sys

LIB = "/usr/lib/x86_64-linux-gnu"


def out(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace").stdout


def roots():
    """{(side, program): [files]}"""
    r = collections.OrderedDict()
    ff = [p for p in ("/usr/bin/ffmpeg", "/usr/bin/ffprobe") if os.path.exists(p)]
    if ff:
        r[("distribution", "ffmpeg")] = ff
    im = sorted(glob.glob("/usr/bin/magick-im7.q*") + glob.glob("/usr/bin/convert-im6.q*"))
    if im:
        mods = sorted(glob.glob(LIB + "/ImageMagick-[67].*/modules-*/coders/*.so") +
                      glob.glob(LIB + "/ImageMagick-[67].*/modules-*/filters/*.so"))
        plug = sorted(glob.glob(LIB + "/libheif/plugins/*.so"))
        r[("distribution", "imagemagick")] = im[:1] + mods + plug + [p for p in ("/usr/bin/gs",) if os.path.exists(p)]
    ours = [p for p in ("/usr/local/bin/ffmpeg", "/usr/local/bin/ffprobe") if os.path.exists(p)]
    if ours:
        r[("azsupport", "ffmpeg")] = ours
    if os.path.exists("/usr/local/bin/magick"):
        r[("azsupport", "imagemagick")] = ["/usr/local/bin/magick"]
    return r


def libs(f):
    return sorted(set(re.findall(r"=> (/\S+)", out("ldd", f))))


OWNERS = {}


def owner(path):
    """The package a file belongs to and its version; the libraries of a merged /usr are known to dpkg by one of two names."""
    if path not in OWNERS:
        real = os.path.realpath(path)
        for p in (path, real, "/usr" + path, re.sub(r"^/usr(?=/lib)", "", path), re.sub(r"^/usr(?=/lib)", "", real)):
            m = re.match(r"([^:,\s]+)", out("dpkg-query", "-S", p))
            if m:
                pkg = m.group(1)
                OWNERS[path] = (pkg,) + tuple(out("dpkg-query", "-W", "-f", "${source:Package}\t${Version}\n", pkg).split("\n")[0].split("\t"))
                break
        else:
            OWNERS[path] = ("?", "", "")
    return OWNERS[path]


def undefined(f):
    return [re.sub(r"@.*", "", x.split()[7]) for x in out("readelf", "--dyn-syms", "-W", f).splitlines()
            if len(x.split()) >= 8 and x.split()[6] == "UND"]


def readelf(f):
    head, segs, dyn, notes = out("readelf", "-hW", f), out("readelf", "-lW", f), out("readelf", "-dW", f), out("readelf", "-nW", f)
    syms = undefined(f)
    typ = re.search(r"Type:\s+(\w+)", head)
    now = bool(re.search(r"\(BIND_NOW\)|\(FLAGS\).*BIND_NOW|\(FLAGS_1\).*\bNOW\b", dyn))
    cet = sorted(set(re.findall(r"\b(?:IBT|SHSTK)\b", " ".join(re.findall(r"x86 feature: (.*)", notes)))))
    rp = re.search(r"\((?:RUNPATH|RPATH)\).*\[(.*)\]", dyn)
    stack = re.search(r"GNU_STACK.*?\s(R?W?E?)\s+0x\w+\s*$", segs, re.M)
    return {"type": typ.group(1) if typ else "?", "relro": "yes" if "GNU_RELRO" in segs else "no", "bind_now": "yes" if now else "no",
            "ssp": "yes" if "__stack_chk_fail" in syms else "no",
            "fortify": str(len({s for s in syms if re.match(r"__\w+_chk$", s)})), "cet": ", ".join(cet),
            "execstack": "yes" if stack and "E" in stack.group(1) else "no", "runpath": rp.group(1) if rp else ""}


def main():
    loads, elfs = open(sys.argv[1], "w", encoding="utf-8"), open(sys.argv[2], "w", encoding="utf-8")
    cols = ["type", "relro", "bind_now", "ssp", "fortify", "cet", "execstack", "runpath"]
    loads.write("side\tprogram\tfile\tlibrary\n")
    elfs.write("side\tprogram\tfile\tpackage\tsource\tversion\tbytes\t%s\n" % "\t".join(cols))
    with open(sys.argv[3], "w", encoding="utf-8") as f:
        f.write("side\tfile\tfunction\n")
        for (side, _), files in roots().items():
            for x in files if side == "azsupport" else []:
                names = subprocess.run(["c++filt"], input="\n".join(sorted(set(undefined(x)))), capture_output=True, text=True).stdout
                f.writelines("%s\t%s\t%s\n" % (side, x, y) for y in names.split("\n") if y)
    known = {}
    for (side, prog), files in roots().items():
        every = collections.OrderedDict((f, 1) for f in files)
        for f in files:
            for x in libs(f):
                loads.write("%s\t%s\t%s\t%s\n" % (side, prog, f, x))
                every[x] = 1
        n = 0
        for f in every:
            if f not in known:
                known[f] = readelf(f)
            pkg, src, ver = owner(f)
            elfs.write("%s\t%s\t%s\t%s\t%s\t%s\t%d\t%s\n" % (side, prog, f, pkg, src, ver, os.path.getsize(f), "\t".join(known[f][c] for c in cols)))
            n += known[f]["bind_now"] == "no"
        print("%s %s: %d files, %d of them libraries; %d without BIND_NOW" % (side, prog, len(every), len(every) - len(files), n))


if __name__ == "__main__":
    main()
