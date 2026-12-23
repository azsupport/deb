#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""facts.py - the tables of facts/ and the numbers of the pages (README.md, README.ru.md, charts/) counted from them.

  python3 -I tools/facts.py take <run of measure.yml> [...]   the results of a run into facts/, from the logs of its jobs
                                                              (gh api; a run of some parts changes the tables of those only)
  python3 -I tools/facts.py take --dir <directory>            the same from unpacked results: <directory>/<part>-<system>/
  python3 -I tools/facts.py numbers                           key<TAB>English<TAB>Russian: every number of the pages

The tables (facts/README.md says what each column is): systems, install, elf, formats, uploads, manticore, manticore-elf,
speed, inputs, images, videos; facts/cve/, inside and checks come with the builds, from who makes them. Python alone, nothing of others.
"""
import base64
import collections
import csv
import io
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACTS = os.path.join(ROOT, "facts")
REPO = "azsupport/deb"
# the results of a job are named <part>-<system>
SYSTEMS = collections.OrderedDict([("ubuntu22", "ubuntu-22.04"), ("ubuntu24", "ubuntu-24.04"), ("debian12", "debian-12"), ("debian13", "debian-13")])
LABEL = {"ubuntu-22.04": "Ubuntu 22.04", "ubuntu-24.04": "Ubuntu 24.04", "debian-12": "Debian 12", "debian-13": "Debian 13"}
SHORT = {"ubuntu-22.04": "2204", "ubuntu-24.04": "2404", "debian-12": "12", "debian-13": "13"}
# the names of the libraries for a reader, in the order they are told; one that is not here goes last, under its own name
NAMES = collections.OrderedDict([("svt-av1", "SVT-AV1"), ("dav1d", "dav1d"), ("mozjpeg", "mozjpeg"), ("libwebp", "libwebp"), ("zlib", "zlib"), ("x264", "x264"), ("fdk-aac", "fdk-aac"),
                                 ("libheif", "libheif"), ("libde265", "libde265"), ("libpng1.6", "libpng"), ("freetype", "FreeType"), ("fontconfig", "Fontconfig"), ("expat", "Expat"),
                                 ("lcms2", "Little CMS"), ("bzip2", "bzip2"), ("gcc", "GCC")])
STAMP = re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT[\d:.]+Z ")


def rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE))


def table(name):
    p = os.path.join(FACTS, name + ".tsv")
    return rows(p) if os.path.exists(p) else []


# --- take -----------------------------------------------------------------------------------------

def gh(*a):
    p = subprocess.run(["gh", "api"] + list(a), capture_output=True, text=True, errors="replace")
    if p.returncode:
        sys.exit("facts.py: gh api %s: %s" % (a[0], (p.stderr or p.stdout).strip()[:300]))
    return p.stdout


def unpack(run, to):
    """The results that the jobs of a run printed into their logs (measure.yml), each into <to>/<name>/."""
    n = 0
    for job in gh("repos/%s/actions/runs/%s/jobs?per_page=100" % (REPO, run), "--jq", ".jobs[] | [.id, .conclusion, .name] | @tsv").splitlines():
        jid, end, name = job.split("\t")
        if end != "success":
            print("%s: %s: nothing taken" % (name, end or "not done"))
            continue
        lines = [STAMP.sub("", x) for x in gh("repos/%s/actions/jobs/%s/logs" % (REPO, jid)).split("\n")]
        at = [i for i, x in enumerate(lines) if x.startswith("-----BEGIN RESULTS ")]
        if not at:
            continue
        end = next(i for i in range(at[-1], len(lines)) if lines[i].startswith("-----END RESULTS"))
        d = os.path.join(to, lines[at[-1]].strip("- ").split(" ")[-1])
        os.makedirs(d, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(base64.b64decode("".join(lines[at[-1] + 1:end]))), mode="r:xz") as t:
            t.extractall(d, filter="data")
        n += 1
    return n


def write(name, cols, new, old_part=None):
    """facts/<name>.tsv: the new lines in the place of those of the same systems (old_part: of the same part too)."""
    if not new:
        return
    p = os.path.join(FACTS, name + ".tsv")
    ids = {(r["system"], r.get("part")) if old_part else r["system"] for r in new}
    keep = [r for r in table(name) if ((r["system"], r.get("part")) if old_part else r["system"]) not in ids]
    order = list(SYSTEMS.values()) + ["inputs", "score"]
    out = sorted(keep + new, key=lambda r: order.index(r["system"]))
    with open(p, "w", encoding="utf-8") as f:
        f.write("\t".join(cols) + "\n")
        f.writelines("\t".join(str(r.get(c) or "") for c in cols) + "\n" for r in out)
    print("facts/%s.tsv: %d lines" % (name, len(out)))


def take(d):
    parts = collections.defaultdict(dict)
    for n in sorted(os.listdir(d)):
        m = re.match(r"(facts|speed|encode)-(\w+)$", n)
        if m and m.group(2) in SYSTEMS:
            parts[m.group(1)][SYSTEMS[m.group(2)]] = os.path.join(d, n)
        elif n in ("inputs", "score"):
            parts[n][n] = os.path.join(d, n)
    os.makedirs(FACTS, exist_ok=True)
    # a table that a run of before did not make has no lines
    read = lambda s, d_, n: [dict(r, system=s) for r in rows(os.path.join(d_, n))] if os.path.exists(os.path.join(d_, n)) else []
    sysrows = [dict(r, part=p) for p in parts for s, x in parts[p].items() if os.path.exists(os.path.join(x, "system.tsv")) for r in read(s, x, "system.tsv")]
    if sysrows:
        write("systems", ["system", "part", "key", "value"], sysrows, old_part=True)
    f = parts["facts"]
    if f:
        def every(n):
            return [r for s, x in f.items() for r in read(s, x, n)]
        write("install", ["system", "side", "what", "recommended", "packages", "download_bytes", "installed_kb", "command"], every("install.tsv"))
        root = {(r["system"], r["side"], r["program"], r["file"]) for r in every("loads.tsv")}
        e = every("elf.tsv")
        for r in e:
            own = (r["system"], r["side"], r["program"], r["file"]) in root
            r["kind"] = "library" if not own else "program" if "/bin/" in r["file"] else "module"
        write("elf", ["system", "side", "program", "kind", "file", "package", "source", "version", "bytes", "type", "relro", "bind_now", "ssp", "fortify", "cet", "execstack", "runpath"], e)
        # the filters of the distribution are not counted anywhere; those of ours are the proof of what is not built
        lists = [r for r in every("lists.tsv") if r["kind"] != "filters" or r["side"] == "azsupport"]
        for r in lists:
            # of the coders of ImageMagick what they do (r: read, w: write); the words of ffmpeg about a name are its own
            r["mode"] = r["detail"] if r["program"] == "imagemagick" else ""
        write("formats", ["system", "side", "program", "kind", "name", "mode"], lists)
        write("uploads", ["system", "side", "case", "command", "exit", "result", "detail"], every("uploads.tsv"))
        write("versions", ["system", "side", "package", "version", "day", "archive"], every("versions.tsv"))
        write("calls", ["system", "side", "file", "function"], every("calls.tsv"))
        write("playback", ["system", "side", "source", "what", "profile", "pixels", "range", "plays"], every("playback.tsv"))
        write("manticore-service", ["system", "side", "what", "value"], every("manticore-service.tsv"))
        for x in f.values():
            if os.path.exists(os.path.join(x, "image.tsv")):
                shutil.copy(os.path.join(x, "image.tsv"), os.path.join(FACTS, "manticore-image.tsv"))
        write("manticore", ["system", "side", "package", "version", "download_bytes", "installed_kb"], every("manticore-packages.tsv"))
        write("manticore-elf", ["system", "side", "package", "file", "bytes", "type", "relro", "bind_now", "ssp", "fortify", "cet", "execstack", "runpath", "openssl"], every("manticore-elf.tsv"))
    if parts["speed"]:
        write("speed", ["system", "task", "side", "round", "wall_ms", "cpu_ms", "rss_kb", "bytes", "command"], [r for s, x in parts["speed"].items() for r in read(s, x, "speed.tsv")])
    if parts["inputs"]:
        write("inputs", ["system", "name", "bytes", "sha256", "what"], read("inputs", parts["inputs"]["inputs"], "inputs.tsv"))
    if parts["score"]:
        for n, cols in (("images", ["system", "side", "photo", "format", "quality", "bytes", "wall_ms", "cpu_ms", "rounds", "ssimulacra2"]),
                        ("videos", ["system", "side", "clip", "codec", "settings", "bytes", "wall_ms", "cpu_ms", "rounds", "vmaf", "psnr_y"])):
            new = rows(os.path.join(parts["score"]["score"], n + ".tsv"))
            for r in new:
                r["system"] = SYSTEMS.get(r["system"], r["system"])
            write(n, cols, new)


# --- the numbers ----------------------------------------------------------------------------------

def median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def cve():
    """{system: {side: {state: set of CVE}}}: open (glibc: those of them in glibc, the library of the system that both sides
    load), not-evaluated; of the distribution also each state of its lines, mark:<mark>, the marks of the open ones, and counted,
    the open ones without glibc and without those it calls unimportant; of ours own - inside our programs, system - in the
    libraries of the system that they load."""
    d = collections.OrderedDict()
    ours = table("cve/azsupport")
    for s in SYSTEMS.values():
        his = collections.defaultdict(set)
        for r in table("cve/" + s):
            his["not-evaluated" if r["state"] == "not-evaluated" else "open"].add(r["cve"])
            his[r["state"]].add(r["cve"])
            if r["state"] != "not-evaluated":
                his["mark:" + (r["mark"] if r["mark"] != "?" else "")].add(r["cve"])
                if r["package"] == "glibc":
                    his["glibc"].add(r["cve"])
                elif r["mark"] != "unimportant":
                    # by the word of Debian those do not affect the packages it has built
                    his["counted"].add(r["cve"])
        his["not-evaluated"] -= his["open"]
        mine = collections.defaultdict(set)
        for r in ours:
            if r["system"] == s and r["state"] in ("open", "pro", "vulnerable"):
                mine["open"].add(r["cve"])
                mine["system" if r["how"] == "the library of the system" else "own"].add(r["cve"])
                if r["package"] == "glibc":
                    mine["glibc"].add(r["cve"])
            elif r["system"] == s and r["state"] == "not-evaluated":
                mine["not-evaluated"].add(r["cve"])
        mine["own"] -= mine["system"]
        mine["not-evaluated"] -= mine["open"]
        d[s] = {"distribution": his, "azsupport": mine}
    return d


def holes():
    """{system: (the open CVE of the distribution, ours)}, without those of glibc: one file for both, the same on both sides. Of the
    distribution without those it says do not affect what it built (unimportant); of ours those too."""
    c = cve()
    return {s: (len(c[s]["distribution"]["counted"]), len(c[s]["azsupport"]["open"] - c[s]["distribution"]["glibc"])) for s in c if c[s]["distribution"]["open"]}


def decided(s):
    """Whether every known CVE of what our packages have or bring (glibc apart) is counted as open or closed for a reason."""
    return not any(r["state"] == "not-evaluated" or r["why"].startswith("not looked at") for r in table("cve/azsupport") if r["system"] == s and r["package"] != "glibc")


def points():
    """What the CVE were counted from: counted (the day), ubuntu, debian, the builds of ours."""
    return {r["what"]: r["value"] for r in table("cve/points")}


def libraries():
    """{system: (theirs, ours)}: the projects of others whose code ffmpeg and ImageMagick load or have inside, by the source
    packages, each once: not the libraries and the modules of the two programs themselves; what is built in counts too."""
    name = lambda s: re.sub(r"^gcc-\d+$", "gcc", s)
    d = {s: {"distribution": set(), "azsupport": set()} for s in SYSTEMS.values()}
    for r in table("elf"):
        if r["kind"] != "program":
            d[r["system"]][r["side"]].add(name(r["source"]))
    for r in table("inside"):
        if not r["program"].startswith("manticore"):
            d[r["system"]]["azsupport"].add(name(r["name"]))
    own = {"ffmpeg", "imagemagick"}
    return collections.OrderedDict((s, (len(x["distribution"] - own), len(x["azsupport"] - own))) for s, x in d.items() if x["distribution"])


def brand(form):
    """A line of our copyright, by its form in tools/azbsd-brand.mk, the one place of our names (DEB: that of the .deb)."""
    with open(os.path.join(ROOT, "tools/azbsd-brand.mk"), encoding="utf-8") as f:
        v = dict(re.findall(r"^([A-Z][A-Z0-9_]*)=[ \t]*(.*)$", f.read(), re.M))
    return re.sub(r"\{([A-Z]+)\}", lambda m: v["CR_LICENSE" if m[1] == "LICENSE" else "DEB_" + m[1]], v[form])


def from_system():
    """The libraries that our programs load of the system, by the source packages of the files (gcc-14 is gcc): glibc first."""
    x = {re.sub(r"^gcc-\d+$", "gcc", r["source"]) for r in table("elf") if r["side"] == "azsupport" and r["kind"] != "program"}
    return sorted(x, key=lambda s: (s != "glibc", s != "gcc", s))


def listed(names, lang, cpp=("the C++ library (GCC)", "библиотека C++ (GCC)")):
    """Names in a row, the last after an "and"."""
    x = [cpp[lang == "ru"] if s == "gcc" else NAMES.get(s, s) for s in names]
    return (", ".join(x[:-1]) + (" and " if lang == "en" else " и ") if len(x) > 1 else "") + x[-1] if x else ""


def versions():
    """{(system, side, package): (upstream version, day of the package, whether it came after the release)}; ImageMagick with
    its own number of the patch, 6.9.11-60."""
    d = {}
    for r in table("versions"):
        v = upstream(r["version"])
        if "imagemagick" in r["package"]:
            v = re.sub(r"^(\d+\.\d+\.\d+)\.(\d+)$", r"\1-\2", v)
        d[(r["system"], r["side"], r["package"])] = (v, dmy(r["day"]) if r["day"] else "", bool(re.search(r"-(updates|security)", r["archive"])))
    return d


def extra():
    """{system: {"affected", "possible": how many}}: the cross-check, each CVE once."""
    d = {s: {"affected": set(), "possible": set()} for s in SYSTEMS.values()}
    for r in table("cve/extra"):
        d[r["system"]][r["class"]].add(r["cve"])
    return {s: {"affected": len(x["affected"]), "possible": len(x["possible"] - x["affected"])} for s, x in d.items()}


def install(recommended="yes"):
    """{system: {side: {what: (packages, bytes to download, bytes on the disk)}}}, as apt does it by default; "no": without the
    packages it recommends."""
    d = collections.OrderedDict((s, {"distribution": {}, "azsupport": {}}) for s in SYSTEMS.values())
    for r in table("install"):
        if r["recommended"] == recommended:
            d[r["system"]][r["side"]][r["what"]] = (int(r["packages"]), int(r["download_bytes"]), int(r["installed_kb"]) * 1024)
    return d


def speed():
    """{system: {task: {side: {"wall", "cpu": ms, "rss": MB, "bytes": the medians; "rounds", "spread": the longest less the
    shortest in % of the median, "command"}}}}; {"none": why} for a side that does not do the task."""
    r = collections.OrderedDict((s, collections.OrderedDict()) for s in SYSTEMS.values())
    lines = collections.OrderedDict()
    for x in table("speed"):
        lines.setdefault((x["system"], x["task"], x["side"]), []).append(x)
    for (s, task, side), v in lines.items():
        if not v[0]["wall_ms"]:
            r[s].setdefault(task, {})[side] = {"none": v[0]["command"]}
            continue
        wall = [float(x["wall_ms"]) for x in v]
        rss = [float(x["rss_kb"]) for x in v if x["rss_kb"]]
        r[s].setdefault(task, {})[side] = {
            "wall": median(wall), "cpu": median([float(x["cpu_ms"]) for x in v]), "rss": max(rss) / 1024 if rss else None,
            "bytes": median([float(x["bytes"] or 0) for x in v]), "rounds": len(v), "spread": 100 * (max(wall) - min(wall)) / median(wall),
            "command": v[0]["command"]}
    return r


# the quality the sizes are compared at: SSIMULACRA2 of a photo (70: high quality), VMAF of a video
SSIM, VMAF = 70, 90


def at(points, q):
    """The size and the time at the quality q: between the two files next to it, the logarithm of the size and the time in
    proportion; None when no file is better or none worse. points: [(quality, bytes, ms)]."""
    p = sorted(points)
    for (q0, b0, t0), (q1, b1, t1) in zip(p, p[1:]):
        if q0 <= q <= q1 and q1 > q0:
            k = (q - q0) / (q1 - q0)
            return math.exp(math.log(b0) + (math.log(b1) - math.log(b0)) * k), t0 + (t1 - t0) * k
    return None


def quality():
    """{system: {what: {side: (bytes, ms)}}}: the size and the time of one job, the same files at the same quality (encode.py):
    jpg, avif - the mean photo at SSIM; h264, av1 - the three clips together at VMAF; av1-6 - ours with -preset 6 against the
    same of the distribution; webp - the mean photo at -quality 75, where the two write the same file. A side that cannot is not
    there; "encoder": that of AV1 of the distribution."""
    pics, clips, fixed = (collections.defaultdict(list) for _ in range(3))
    for x in table("images"):
        v = (float(x["ssimulacra2"]), int(x["bytes"]), float(x["wall_ms"]))
        if x["format"] != "webp":
            pics[(x["system"], x["format"], x["side"], x["photo"])].append(v)
        elif x["quality"] == "75":
            fixed[(x["system"], "webp", x["side"])].append(v[1:])
    encoder = {}
    for x in table("videos"):
        m = re.search(r"-preset (\d+)", x["settings"]) if x["codec"] == "av1" else None
        clips[(x["system"], x["codec"] + ("-" + m.group(1) if m and m.group(1) != "8" else ""), x["side"], x["clip"])].append((float(x["vmaf"]), int(x["bytes"]), float(x["wall_ms"])))
        if x["codec"] == "av1" and x["side"] == "distribution":
            encoder[x["system"]] = re.search(r"-c:v lib([a-z0-9]+)", x["settings"]).group(1)
    out = collections.OrderedDict((s, collections.OrderedDict()) for s in SYSTEMS.values())
    for src, q, mean in ((pics, SSIM, True), (clips, VMAF, False)):
        for s, what, side in dict.fromkeys(k[:3] for k in src):
            v = [at(src[k], q) for k in src if k[:3] == (s, what, side)]
            if all(v):
                out[s].setdefault(what, {})[side] = tuple(sum(x[i] for x in v) / (len(v) if mean else 1) for i in (0, 1))
    for (s, what, side), v in fixed.items():
        out[s].setdefault(what, {})[side] = tuple(sum(x[i] for x in v) / len(v) for i in (0, 1))
    for s in out:
        for what in [x for x in out[s] if x.startswith("av1-")]:
            if "distribution" in out[s]["av1"]:
                out[s][what]["distribution"] = out[s]["av1"]["distribution"]
        if s in encoder:
            out[s]["av1"]["encoder"] = encoder[s]
    return out


def manticore():
    """{system: {"software"|"32"|"14": (bytes to download, bytes on the disk, version)}}"""
    d = collections.OrderedDict((s, {}) for s in SYSTEMS.values())
    for r in table("manticore"):
        k = {"distribution": "sphinx", "manticore-software": "software"}.get(r["side"]) or re.search(r"manticore(\d+)", r["package"]).group(1)
        a = d[r["system"]].get(k, (0, 0, r["version"]))
        d[r["system"]][k] = (a[0] + int(r["download_bytes"]), a[1] + int(r["installed_kb"]) * 1024, a[2])
    return d


def numbers():
    """{key: (English, Russian)}: every number of the pages that comes from facts/."""
    n = {}

    def put(key, v, digits=0):
        s = v if isinstance(v, str) else "{:,.{}f}".format(v, digits)
        n[key] = (s, s if isinstance(v, str) else s.replace(",", "\u00a0").replace(".", ","))

    def percent(key, v, form="%.0f"):
        n[key] = (form % v + "%", form % v + "\u00a0%")

    # the CVE: facts/cve/
    c = cve()
    if points() and any(c[s]["distribution"]["open"] for s in c):
        put("cve_day", dmy(points()["counted"]))
        put("ubuntu_day", dmy(points()["counted"]))
        put("debian_day", dmy(points()["counted"]))
        years = lambda ids: sorted(ids, key=lambda x: [int(y) for y in re.findall(r"\d+", x)])
        for s in c:
            his, k = c[s]["distribution"], ("ubuntu_" if s.startswith("ubuntu") else "debian_") + SHORT[s]
            # as the bars of the chart: without glibc, whose CVE stand apart
            n_of = lambda ids: len(ids - his["glibc"])
            if s.startswith("ubuntu"):
                put(k + "_pro", n_of(his["pro"]))
                put(k + "_nofix", n_of(his["vulnerable"] - his["pro"]))
                put(k + "_later", len(his["not-evaluated"]))
            for m in ("critical", "high", "medium", "low", "negligible") if s.startswith("ubuntu") else ("unimportant", "ignored", "postponed", "no-dsa"):
                put("%s_%s" % (k, m.replace("-", "")), n_of(his["mark:" + m]))
            put(k + "_nomark", n_of(his["mark:"]))
            put(k + "_old", sum(int(x.split("-")[1]) <= int(points()["counted"][:4]) - 3 for x in his["counted"]))
            put(k + "_oldest", years(his["counted"])[0])
        # ours, and ours with every CVE counted as open of which we say that it does not concern the build
        h = holes()["ubuntu-24.04"]
        put("theirs_2404", h[0])
        put("ours_2404", h[1])
        put("ours_unjudged", h[1] + sum(r["how"] in ("not in this build", "not affected") for r in table("cve/azsupport") if r["system"] == "ubuntu-24.04"))
        g = [r for r in table("cve/glibc") if r["debian-12"]]
        put("glibc_12_fixed13", sum(r["fixed_13"] not in ("", "not listed") for r in g))
        old = [r["cve"].split("-")[1] for r in g if r["debian-12"] == "unimportant"]
        if old:
            put("glibc_old", "%s\u2013%s" % (min(old), max(old)))
    # the versions of ours
    v = {k[2]: x[0] for k, x in versions().items() if k[1] == "azsupport"}
    if v:
        put("v_ffmpeg", v["azsupport-ffmpeg"])
        put("v_imagemagick", v["azsupport-imagemagick7"].split("-")[0])
    m = manticore()
    for line in ("32", "14"):
        w = {re.search(r"manticore\d+(-columnar)?$", r["package"]).group(1) or "": upstream(r["version"]) for r in table("manticore") if r["side"] == "azsupport" and ("manticore" + line) in r["package"]}
        if w:
            put("v_manticore" + line, w[""])
            put("v_columnar" + line, w["-columnar"])
            for key, i in (("down", 0), ("disk", 1)):
                x = [round(m[s][line][i] / 1e6) for s in m if line in m[s]]
                put("manticore%s_%s" % (line, key), "%d\u2013%d" % (min(x), max(x)) if min(x) != max(x) else str(x[0]))
    e = [dict(r, name=os.path.basename(r["file"])) for r in table("manticore-elf")]
    if e:
        kind = lambda r: "searchd" if r["name"] == "searchd" else "prog" if "/bin/" in r["file"] else "lib"
        for k in ("searchd", "prog", "lib"):
            x = [int(r["fortify"] or 0) for r in e if r["side"] == "azsupport" and kind(r) == k]
            put("fortify_" + k, "%d\u2013%d" % (min(x), max(x)) if min(x) != max(x) else str(x[0]))
        for k, name in (("searchd", "searchd"), ("php", "manticore-executor")):
            x = {r["openssl"].split()[1] for r in e if r["side"] == "manticore-software" and r["name"] == name and r["openssl"]}
            if x:
                put("theirs_openssl_" + k, " / ".join(sorted(x)))
        x = {r["version"] for r in table("manticore") if r["side"] == "manticore-software" and r["package"] == "manticore"} or {r["version"] for r in table("manticore") if r["side"] == "manticore-software"}
        put("theirs_manticore", " / ".join(sorted({upstream(v) for v in x})))
        # 32.1.3-26112010-9d4cd4df2: the day and the hour of its commit
        put("theirs_manticore_day", " / ".join(sorted({"%s.%s.20%s" % (m.group(3), m.group(2), m.group(1)) for m in (re.search(r"-(\d\d)(\d\d)(\d\d)\d\d-", v) for v in x) if m})))
    x = [r["value"].split(":") for r in table("manticore-service") if r["side"] == "manticore-software" and r["what"] == "user"]
    for key, i in (("uid", 2), ("gid", 3)) if x else ():
        ids = sorted(int(y[i]) for y in x)
        put("theirs_" + key, "%d\u2013%d" % (ids[0], ids[-1]) if ids[0] != ids[-1] else str(ids[0]))
    image = {r["key"]: r["value"] for r in table("manticore-image")}
    if image:
        put("image_day", dmy(image["created"]))
        put("image_size", int(image["bytes"]) / 1e6)
    for r in table("inside"):
        if r["program"] == "manticore32":
            put("v_" + r["name"], r["version"])
    # what is inside ffmpeg and ImageMagick, with the versions (one list of sources for the four systems), and what is not
    w = collections.OrderedDict((r["name"], (r["program"], r["version"])) for r in table("inside") if not r["program"].startswith("manticore") and r["name"] not in ("ffmpeg", "imagemagick"))
    order = lambda s: (list(NAMES).index(re.sub(r"^gcc-\d+$", "gcc", s)) if re.sub(r"^gcc-\d+$", "gcc", s) in NAMES else len(NAMES), s)
    for key, programs in (("both", "ffmpeg, imagemagick"), ("ffmpeg", "ffmpeg"), ("imagemagick", "imagemagick")):
        x = []
        for s in sorted(w, key=order):
            # libgcc is in both programs, the C++ library in ImageMagick alone
            gcc = s.startswith("gcc-")
            if ("imagemagick" if gcc else w[s][0]) == programs:
                x.append(["%s\u00a0%s" % (("the C++ library of GCC", "библиотека C++ из GCC")[i] if gcc else NAMES.get(s, s), w[s][1]) for i in (0, 1)])
        if x:
            n["inside_" + key] = tuple(", ".join(y[i] for y in x) for i in (0, 1))
    s = from_system()
    if s:
        n["system_libs"] = ("glibc alone", "одна glibc") if s == ["glibc"] else (listed(s, "en"), listed(s, "ru"))
    # how many checks a build passed before it was published
    x = table("checks")
    if x:
        for key in ("ffmpeg", "imagemagick", "manticore"):
            y = [int(r["passed"]) for r in x if r["package"].startswith("azsupport-" + key)]
            put("checks_" + key, "%d\u2013%d" % (min(y), max(y)) if min(y) != max(y) else str(y[0]))
    # what the programs read and write: facts/formats.tsv
    f = collections.defaultdict(set)
    for r in table("formats"):
        f[(r["side"], r["system"], r["program"], r["kind"])].add(r["name"])
    if f:
        for key, program, kind in (("demuxers", "ffmpeg", "demuxers"), ("decoders", "ffmpeg", "decoders"), ("encoders", "ffmpeg", "encoders"), ("protocols", "ffmpeg", "protocols-input"),
                                   ("coders", "imagemagick", None)):
            kinds = {k[3] for k in f if k[2] == program} if kind is None else {kind}
            v = {side: [len(set().union(*(f[(side, s, program, k)] for k in kinds))) for s in SYSTEMS.values()] for side in ("distribution", "azsupport")}
            put(key + "_his", "%d\u2013%d" % (min(v["distribution"]), max(v["distribution"])))
            put(key + "_ours", max(v["azsupport"]))
    # speed and size: Ubuntu 24.04, the system of the charts
    s, q = speed()["ubuntu-24.04"], quality()["ubuntu-24.04"]
    if s:
        for side, x in (("his", "distribution"), ("ours", "azsupport")):
            put("photo_rss_" + side, s["photo-avif-1280"][x]["rss"])
            put("x264_rss_" + side, s["x264-720p"][x]["rss"])
        percent("photo_cpu_less", 100 * (1 - s["photo-jpeg-1280"]["azsupport"]["cpu"] / s["photo-jpeg-1280"]["distribution"]["cpu"]))
    # of one job at one quality: how much smaller or larger the file of ours is, how much sooner or later it is ready, in %
    for what, x in q.items():
        if {"distribution", "azsupport"} <= set(x):
            for key, i in (("size", 0), ("time", 1)):
                percent("%s_%s" % (what.replace("-", "_"), key), 100 * (x["azsupport"][i] / x["distribution"][i] - 1), "%+.0f")
    return n


def claims():
    """What the text of the pages says in words, not in a number: the sentences that the tables no longer bear out."""
    bad = []

    def say(ok, text):
        if not ok:
            bad.append(text)

    m, e, u = table("manticore-elf"), table("elf"), table("uploads")
    if m:
        ours, soft, sphinx = ([r for r in m if r["side"] == x] for x in ("azsupport", "manticore-software", "distribution"))
        base = lambda r: os.path.basename(r["file"])
        for col, what in (("bind_now", "full RELRO"), ("ssp", "the stack protector")):
            say(all(r[col] == "yes" for r in ours), "every program and library of our Manticore has %s" % what)
        say(all(int(r["fortify"] or 0) > 0 for r in ours), "every program and library of our Manticore calls _FORTIFY_SOURCE functions")
        say(all(r["bind_now"] == "no" for r in soft if base(r) != "manticore-executor" and "embed" not in base(r)), "no program and no library of Manticore Software but the embeddings has full RELRO")
        say(all((r["ssp"] == "yes") == (r["system"].startswith("ubuntu") and "/bin/" in r["file"] or "embed" in base(r)) for r in soft if base(r) != "manticore-executor"),
            "of Manticore Software the programs for Ubuntu and the embeddings alone have the stack protector")
        say(all((r["bind_now"] == "yes") == r["system"].startswith("ubuntu") and r["ssp"] == "yes" for r in sphinx), "Sphinx: full RELRO on Ubuntu, not on Debian; the stack protector everywhere")
        fort = lambda rows_: {int(r["fortify"] or 0) for r in rows_}
        say(fort(r for r in sphinx if base(r) == "searchd") == {12, 13}, "Sphinx: 12 to 13 _FORTIFY_SOURCE functions in searchd")
        say(all(fort(r for r in soft if base(r) == "searchd" and r["system"].startswith(d)) == {n} for d, n in (("ubuntu", 2), ("debian", 0))) and
            fort(r for r in soft if "/bin/" in r["file"] and base(r) not in ("searchd", "manticore-executor")) == {0} and fort(r for r in soft if "embed" in base(r)) == {7},
            "Manticore Software: 2 _FORTIFY_SOURCE functions in searchd on Ubuntu, 0 on Debian, 0 in the other programs, 7 in the embeddings")
        say(not any(r["cet"] for r in soft) and not any(r["cet"] for r in ours if r["system"].startswith("debian")) and all(r["cet"] for r in ours if r["system"] == "ubuntu-24.04" and "embed" not in base(r)),
            "CET: none of Manticore Software, ours on Ubuntu")
    v = collections.defaultdict(list)
    for r in table("manticore-service"):
        v[(r["side"], r["what"])].append(r["value"])
    if v:
        his, mine = (lambda what, s=s: v[(s, what)] or [""] for s in ("manticore-software", "azsupport"))
        say(all("weekly" in x and "rotate 10;" in x and "copytruncate" in x for x in his("logs")) and all("daily" in x and "rotate 14;" in x and "USR1" in x for x in mine("logs")), "the logs: theirs weekly, 10, copytruncate; ours daily, 14, reopened")
        say(all(x.endswith(" 644") for x in his("rights of the config")) and all("manticore.conf root:manticore 640" in x for x in mine("rights of the config")), "the rights of the config: 644 and 640")
        say(all(x.count(" 755") == 2 for x in his("rights of the data and the logs")) and all(x.count(" 750") == 2 for x in mine("rights of the data and the logs")), "the rights of the data and the logs: 755 and 750")
        say(not any(":312:" in x for x in his("user")) and all(":312:312:" in x for x in mine("user")), "the user manticore: 312 with ours, the ids the system gives with theirs")
        say(all("vm.max_map_count=262144" in x for x in his("sysctl file")), "Manticore Software sets vm.max_map_count to 262144 on every system")
    image = {r["key"]: r["value"] for r in table("manticore-image")}
    if image and m:
        say(image["package"].split()[1] in {r["version"] for r in table("manticore") if r["side"] == "manticore-software"} and image["system"].startswith("Ubuntu 24.04"), "the Docker image has the same package as the repository, on Ubuntu 24.04")
    if e:
        ours = [r for r in e if r["side"] == "azsupport" and r["kind"] == "program"]
        say(ours and all(r["bind_now"] == "yes" and r["ssp"] == "yes" and r["type"] == "DYN" and int(r["fortify"] or 0) for r in ours), "each of our programs is a PIE with full RELRO, the stack protector and _FORTIFY_SOURCE")
        say(not any(r["package"].startswith("azsupport") for r in e if r["side"] == "azsupport" and r["kind"] != "program"), "our programs load the libraries of the system alone")
    i = collections.defaultdict(set)
    for r in table("inside"):
        i[(r["program"], r["name"])].add((r["system"], r["version"]))
    say(all(len({v for _, v in x}) == 1 and len(x) == len(SYSTEMS) for x in i.values()), "the libraries inside our programs are of the same versions on the four systems: the page names one")
    if u:
        say(not any(r["side"] == "azsupport" and r["result"] == "done" for r in u), "our programs refuse every disguised file")
    x = speed()["ubuntu-24.04"]
    if x:
        w = {k: {i: v["azsupport"][i] / v["distribution"][i] for i in ("wall", "cpu", "rss") if v["distribution"].get(i)} for k, v in x.items() if "none" not in v["distribution"]}
        say(w["thumbs24"]["wall"] > 1 and w["thumbs24"]["cpu"] > .95, "24 thumbnails: Ubuntu is sooner, and ours take no less of the processor")
        say(w["photo-jpeg-1280"]["wall"] > 1 and w["photo-jpeg-1280"]["cpu"] < 1, "a large photo to JPEG: a longer wait with ours, less work for the processor")
        say(w["photo-webp-1280"]["wall"] > 1, "WebP of a large photo takes longer with ours")
        say(w["photo-avif-1280"]["rss"] > 1 and w["x264-720p"]["rss"] < 1, "our ImageMagick needs more memory, our ffmpeg less")
        say("none" in x["heic-jpeg-1280"]["distribution"] and "wall" in x.get("heic-jpeg-1280-plugin", {}).get("distribution", {}), "Ubuntu 24.04 opens HEIC with the package libheif-plugin-libde265 alone, which apt does not install with ImageMagick")
    q = quality()
    if all(q.values()):
        size, time = ({s: {k: v["azsupport"][i] / v["distribution"][i] for k, v in x.items() if {"distribution", "azsupport"} <= set(v)} for s, x in q.items()} for i in (0, 1))
        say(all(size[s]["jpg"] < .995 and time[s]["jpg"] > 1.05 for s in q), "a photo in JPEG: at one quality the file of ours is smaller and takes longer, on every system")
        say(all(max(x) < min(x) * 1.01 for x in ([q[s]["jpg"][side][0] for s in q] for side in ("distribution", "azsupport"))), "the files in JPEG are of the same size on the four systems")
        say(all(time[s].get("av1", 2) < .95 and size[s].get("av1", 0) > 1.005 for s in q), "a video in AV1: at one quality ours is ready sooner and the file is larger, on every system")
        say(size["ubuntu-24.04"]["avif"] > 1.005 and time["ubuntu-24.04"]["avif"] < .95, "AVIF of ours at one quality: sooner, a larger file")
        say(time["ubuntu-24.04"]["webp"] > 1, "WebP of a small photo takes longer with ours too, by little")
        files = collections.defaultdict(set)
        for r in table("images"):
            if r["format"] == "webp" and r["quality"] == "75":
                files[(r["system"], r["photo"])].add((r["bytes"], r["ssimulacra2"]))
        say(all(len(v) == 1 for v in files.values()), "WebP at -quality 75 is the same file from both sides")
        files = collections.defaultdict(set)
        for r in table("images"):
            if r["format"] == "webp":
                files[(r["system"], r["side"], r["photo"])].add(r["bytes"])
        say(all((len(v) == 1) == (k[:2] == ("ubuntu-24.04", "distribution")) for k, v in files.items()), "ImageMagick of Ubuntu 24.04, and it alone, writes every WebP at one quality")
    x = collections.defaultdict(list)
    for r in table("checks"):
        x[r["package"]].append(r)
    if x:
        say(len(x) == 4 and all(len({(r["system"], r["level"]) for r in v}) == 2 * len(SYSTEMS) and all(r["failed"] == "0" and int(r["passed"]) for r in v) for v in x.values()),
            "each of the eight builds of a package passed every check before it was published")
    p = table("playback")
    if p:
        say(all(r["plays"] == ("yes" if r["side"] == "azsupport" else "no") for r in p), "of a source in 10 bits or 4:2:2 ours make a video that plays everywhere, the distributions one that does not")
    f = {(r["system"], r["kind"], r["name"]) for r in table("formats") if r["side"] == "azsupport" and r["program"] == "ffmpeg"}
    say(not any(k == "encoders" and x in ("libx265", "libvpx", "libvpx-vp9", "libopus", "opus", "libmp3lame") for _, k, x in f), "our ffmpeg has no encoder of VP9, Opus and MP3, and HEVC by the graphics card alone")
    say(not any(k in ("demuxers", "muxers") and x in ("hls", "dash", "srt", "webvtt") for _, k, x in f), "our ffmpeg has no HLS, DASH and subtitles")
    return bad


def dmy(iso):
    return "%s.%s.%s" % (iso[8:10], iso[5:7], iso[:4])


def upstream(v):
    v = re.sub(r"^\d+:", "", v)
    return re.sub(r"[+~-].*$", "", v)


def main():
    a = sys.argv[1:]
    if a == ["numbers"]:
        for k, v in sorted(numbers().items()):
            print("%s\t%s\t%s" % (k, v[0], v[1]))
    elif len(a) == 3 and a[0] == "take" and a[1] == "--dir":
        take(a[2])
    elif len(a) >= 2 and a[0] == "take" and all(x.isdigit() for x in a[1:]):
        for run in a[1:]:
            with tempfile.TemporaryDirectory() as t:
                print("run %s: the results of %d jobs" % (run, unpack(run, t)))
                take(t)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
