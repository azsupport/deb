#!/usr/bin/env python3
# Copyright (c) aZsupport.com, https://azsupport.com (BSD-2-Clause)
"""facts.py - the tables of facts/ and the numbers of the pages (README.md, README.ru.md, charts/) counted from them.

  python3 -I tools/facts.py take <run of measure.yml> [...]   the results of a run into facts/, from the logs of its jobs
                                                              (gh api; a run of some parts changes the tables of those only)
  python3 -I tools/facts.py take --dir <directory>            the same from unpacked results: <directory>/<part>-<system>/
  python3 -I tools/facts.py numbers                           key<TAB>English<TAB>Russian: every number of the pages

The tables (facts/README.md says what each column is): systems, install, elf, formats, uploads, manticore, manticore-elf,
speed, inputs, images, videos; facts/cve/ comes from the count of the CVE. Python alone, nothing of others.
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
        for n, cols in (("images", ["system", "side", "photo", "format", "quality", "bytes", "ssimulacra2"]),
                        ("videos", ["system", "side", "clip", "codec", "settings", "bytes", "wall_ms", "cpu_ms", "vmaf", "psnr_y"])):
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
    load), not-evaluated; of the distribution also each state of its lines, and mark:<mark>, the marks of the open ones; of
    ours own - inside our programs, system - in the libraries of the system that they load."""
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


def files():
    """{system: {side: {program or "both": {"libraries", "files", "nonow"}}}}: what ffmpeg and ImageMagick load."""
    d = collections.OrderedDict((s, {"distribution": {}, "azsupport": {}}) for s in SYSTEMS.values())
    e = table("elf")
    for s in d:
        for side in d[s]:
            r = [x for x in e if x["system"] == s and x["side"] == side]
            for p in ("ffmpeg", "imagemagick", "both"):
                q = {x["file"]: x for x in r if p in ("both", x["program"])}.values()
                libs = [x for x in q if x["kind"] != "program"]
                d[s][side][p] = {"files": len(q), "libraries": len(libs), "nonow": sum(x["bind_now"] == "no" for x in libs)}
    return d


def inside():
    """How many libraries are built into our programs."""
    return len({r["name"] for r in table("inside")} - {"ffmpeg", "imagemagick"})


def install():
    """{system: {side: {what: (packages, bytes to download, bytes on the disk)}}}, as apt does it by default."""
    d = collections.OrderedDict((s, {"distribution": {}, "azsupport": {}}) for s in SYSTEMS.values())
    for r in table("install"):
        if r["recommended"] == "yes":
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
    """The size at the quality q: between the two files next to it, the logarithm of the size in proportion; None when no file
    is better or none worse. points: [(quality, bytes)]."""
    p = sorted(points)
    for (q0, b0), (q1, b1) in zip(p, p[1:]):
        if q0 <= q <= q1 and q1 > q0:
            return math.exp(math.log(b0) + (math.log(b1) - math.log(b0)) * (q - q0) / (q1 - q0))
    return None


def quality():
    """{system: {what: {"distribution", "azsupport": bytes at the same quality, "ratio": ours to theirs (the median, the least,
    the most), "wall": {side: ms to make the files}}}}: jpg, webp, avif - the mean photo at SSIM; h264, av1 and av1-<preset> -
    the three clips together at VMAF. A side that has one file for every quality (or no encoder) is None."""
    pics, clips = collections.defaultdict(list), collections.defaultdict(list)
    for x in table("images"):
        pics[(x["system"], x["format"], x["side"], x["photo"])].append((float(x["ssimulacra2"]), int(x["bytes"])))
    time = collections.Counter()
    for x in table("videos"):
        m = re.search(r"-preset (\d+)", x["settings"])
        for what in [x["codec"]] if x["codec"] != "av1" else ["av1-" + m.group(1)] + (["av1"] if m.group(1) == "8" else []):
            clips[(x["system"], what, x["side"], x["clip"])].append((float(x["vmaf"]), int(x["bytes"])))
            time[(x["system"], what, x["side"])] += float(x["wall_ms"])
    out = collections.OrderedDict((s, collections.OrderedDict()) for s in SYSTEMS.values())
    for src, q, kind in ((pics, SSIM, "mean"), (clips, VMAF, "sum")):
        names = sorted({k[3] for k in src})
        for s in out:
            for what in dict.fromkeys(k[1] for k in src):
                size = {}
                for side in ("distribution", "azsupport"):
                    v = [at(src[(s, what, side, n)], q) if len(set(src[(s, what, side, n)])) > 1 else None for n in names]
                    size[side] = v if all(v) else None
                if not any(size.values()):
                    continue
                r = {side: (sum(v) / (len(v) if kind == "mean" else 1) if v else None) for side, v in size.items()}
                r["wall"] = {side: time[(s, what, side)] for side in size}
                if all(size.values()):
                    ratio = sorted(a / b for a, b in zip(size["azsupport"], size["distribution"]))
                    r["ratio"] = (median(ratio), ratio[0], ratio[-1])
                    r["all"] = r["azsupport"] / r["distribution"]
                out[s][what] = r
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

    # the CVE: facts/cve/
    c = cve()
    points = {r["what"]: r["value"] for r in table("cve/points")}
    if points and any(c[s]["distribution"]["open"] for s in c):
        put("cve_day", dmy(points["counted"]))
        put("ubuntu_day", dmy(points["counted"]))
        put("debian_day", dmy(points["counted"]))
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
            put(k + "_old", sum(int(x.split("-")[1]) <= int(points["counted"][:4]) - 3 for x in his["open"] - his["glibc"]))
            put(k + "_oldest", years(his["open"] - his["glibc"])[0])
        g = [r for r in table("cve/glibc") if r["debian-12"]]
        put("glibc_12_fixed13", sum(r["fixed_13"] not in ("", "not listed") for r in g))
        old = [r["cve"].split("-")[1] for r in g if r["debian-12"] == "unimportant"]
        if old:
            put("glibc_old", "%s\u2013%s" % (min(old), max(old)))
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
            put("photo_cpu_" + side, s["photo-jpeg-1280"][x]["cpu"])
            put("photo_rss_" + side, s["photo-avif-1280"][x]["rss"])
            put("x264_rss_" + side, s["x264-720p"][x]["rss"])
    if q:
        put("jpeg_smaller", 100 * (1 - q["jpg"]["all"]))
        put("avif_bigger", 100 * (q["avif"]["all"] - 1))
        put("av1_bigger", 100 * (q["av1"]["all"] - 1))
    return n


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
