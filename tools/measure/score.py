#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""score.py <inputs> <directory of the encoded files of every system> <directory>: the quality of every file of encode.py
against its original, on one machine, with one decoder for each format.

  <directory>/images.tsv  system, side, photo, format, quality, bytes, wall_ms, cpu_ms, rounds, ssimulacra2 (100: the same
                          picture; about 90: no difference to see, 70: high, 50: medium quality)
  <directory>/videos.tsv  system, side, clip, codec, settings, bytes, wall_ms, cpu_ms, rounds, vmaf (0 to 100), psnr_y

In a container of Debian 13 with libjxl-devtools (ssimulacra2), libjpeg-turbo-progs (djpeg), webp (dwebp), libavif-bin
(avifdec), ffmpeg; vmaf - the program of github.com/Netflix/vmaf, release 3.0.0, its model vmaf_v0.6.1 (the path in VMAF).
A file is scored once, whoever made it: the same bytes have the same quality.
"""
import concurrent.futures
import csv
import json
import os
import re
import subprocess
import sys
import tempfile

Q = ["-nostdin", "-hide_banner", "-loglevel", "error", "-y"]


def image(job):
    path, ref = job
    with tempfile.TemporaryDirectory() as t:
        o = os.path.join(t, "o.png")
        ext = path.rsplit(".", 1)[1]
        if ext == "jpg":
            p = os.path.join(t, "o.ppm")
            subprocess.run(["djpeg", "-dct", "int", "-outfile", p, path], check=True)
            subprocess.run(["convert", p, "-strip", o], check=True)
        elif ext == "webp":
            subprocess.run(["dwebp", "-quiet", path, "-o", o], check=True)
        else:
            subprocess.run(["avifdec", "-j", "1", "-d", "8", path, o], check=True, stdout=subprocess.DEVNULL)
            subprocess.run(["convert", o, "-strip", o], check=True)
        r = subprocess.run(["ssimulacra2", ref, o], capture_output=True, text=True, check=True)
        return path, float(re.findall(r"-?\d+\.\d+", r.stdout)[-1])


def video(path, ref):
    with tempfile.TemporaryDirectory() as t:
        a, b, j = os.path.join(t, "ref.y4m"), os.path.join(t, "dis.y4m"), os.path.join(t, "o.json")
        for x in (a, b):
            os.mkfifo(x)
        ps = [subprocess.Popen(["ffmpeg"] + Q + ["-i", i, "-pix_fmt", "yuv420p", "-f", "yuv4mpegpipe", "-strict", "-1", o]) for i, o in ((ref, a), (path, b))]
        subprocess.run([os.environ["VMAF"], "-r", a, "-d", b, "--model", "version=vmaf_v0.6.1", "--feature", "psnr", "--threads", str(os.cpu_count()), "--json", "-o", j, "-q"], check=True)
        for p in ps:
            p.wait()
        d = json.load(open(j))["pooled_metrics"]
        return d["vmaf"]["mean"], d["psnr_y"]["mean"]


def main():
    inp, enc, d = (os.path.abspath(x) for x in sys.argv[1:4])
    os.makedirs(d, exist_ok=True)
    systems = sorted(x for x in os.listdir(enc) if os.path.isdir(os.path.join(enc, x)))
    read = lambda s, n: list(csv.DictReader(open(os.path.join(enc, s, n), encoding="utf-8"), delimiter="\t"))
    im, vi = {s: read(s, "images.tsv") for s in systems}, {s: read(s, "videos.tsv") for s in systems}
    jobs, refs = {}, {}
    for i in range(1, 25):
        # the reference without the chunks of the PNG: the colours of both are read the same way
        refs["%02d" % i] = os.path.join(d, "ref-%02d.png" % i)
        subprocess.run(["convert", os.path.join(inp, "kodak", "%02d.png" % i), "-strip", "-define", "png:exclude-chunks=all", refs["%02d" % i]], check=True)
    for s in systems:
        for r in im[s]:
            jobs.setdefault((r["sha256"], r["photo"]), (os.path.join(enc, s, "files", "%s.%s" % (r["sha256"][:32], r["format"])), refs[r["photo"]]))
    print("images: %d files, %d of them different" % (sum(len(x) for x in im.values()), len(jobs)), flush=True)
    keys = list(jobs)
    with concurrent.futures.ProcessPoolExecutor(os.cpu_count()) as ex:
        score = dict(zip(keys, (x[1] for x in ex.map(image, [jobs[k] for k in keys], chunksize=8))))
    with open(os.path.join(d, "images.tsv"), "w", encoding="utf-8") as f:
        f.write("system\tside\tphoto\tformat\tquality\tbytes\twall_ms\tcpu_ms\trounds\tssimulacra2\n")
        for s in systems:
            for r in im[s]:
                f.write("%s\t%.4f\n" % ("\t".join((s,) + tuple(r[x] for x in ("side", "photo", "format", "quality", "bytes", "wall_ms", "cpu_ms", "rounds"))), score[(r["sha256"], r["photo"])]))
    seen = {}
    with open(os.path.join(d, "videos.tsv"), "w", encoding="utf-8") as f:
        f.write("system\tside\tclip\tcodec\tsettings\tbytes\twall_ms\tcpu_ms\trounds\tvmaf\tpsnr_y\n")
        for s in systems:
            for r in vi[s]:
                if r["sha256"] not in seen:
                    seen[r["sha256"]] = video(os.path.join(enc, s, "files", r["sha256"][:32] + ".mp4"), os.path.join(inp, r["clip"] + ".mp4"))
                f.write("%s\t%.4f\t%.4f\n" % (("\t".join((s,) + tuple(r[x] for x in ("side", "clip", "codec", "settings", "bytes", "wall_ms", "cpu_ms", "rounds"))),) + seen[r["sha256"]]))
            f.flush()
    print("videos: %d files, %d of them different" % (sum(len(x) for x in vi.values()), len(seen)))
    for x in refs.values():
        os.remove(x)


if __name__ == "__main__":
    main()
