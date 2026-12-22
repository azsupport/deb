#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""encode.py <inputs> <directory>: one job for the time and for the size. Every photo of the Kodak suite as JPEG, WebP and AVIF
by ImageMagick, and the three clips as H.264 and AV1 by ffmpeg, over the qualities a site uses, by the programs of the
distribution and by ours: each file is made several times, the two sides in turn, their order changed in every round, and the time
is the median of the rounds. score.py measures the quality of the files afterwards, all of them on one machine with one decoder:
so the time and the size of a page are those of the same files at the same quality.

  <directory>/files/...   the files, one of each content (their name is the start of their SHA-256)
  <directory>/images.tsv  side, photo, format, quality, bytes, SHA-256, wall_ms and cpu_ms of the encoding (medians), rounds
  <directory>/videos.tsv  side, clip, codec, settings, bytes, SHA-256, wall_ms, cpu_ms, rounds
"""
import hashlib
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speed  # noqa: E402

# the qualities and the rounds
IMAGES = {"jpg": ((40, 50, 60, 65, 70, 75, 80, 85, 90, 95), 5), "webp": ((40, 50, 60, 65, 70, 75, 80, 85, 90, 95), 5),
          "avif": ((40, 50, 55, 60, 65, 70, 80), 3)}
CLIPS = ("pedestrian_area", "tractor", "crowd_run")
ROUNDS = 3
X264 = [("h264", ["-c:v", "libx264", "-preset", "medium"], (21, 24, 27, 30))]
# SVT-AV1 at 8, the preset of the comparison; a preset of a newer SVT-AV1 is a faster one, so ours also takes 6: what it gives
# in the time the distribution takes. libaom, where a distribution has no SVT-AV1: at the fastest its good mode goes
SVT = {"distribution": ("8",), "azsupport": ("8", "6")}
SVT_CRF, AOM_CRF = (34, 41, 48, 55), (27, 34, 41, 48, 55)


def plans(side, ff):
    """[(codec, options, the CRF)] of a side."""
    enc = speed.encoders(ff)
    av1 = [("av1", ["-c:v", "libsvtav1", "-preset", p], SVT_CRF) for p in SVT[side]] if "libsvtav1" in enc else [("av1", speed.AOM, AOM_CRF)] if "libaom-av1" in enc else []
    out = X264 + av1
    for codec, opt, _ in [p for p in out if p[1][1] not in enc]:
        sys.exit("%s: ffmpeg has no %s" % (side, opt[1]))
    if not av1:
        print("%s: ffmpeg has no encoder of AV1" % side, flush=True)
    return out


def middle(v):
    v = sorted(v)
    return v[len(v) // 2]


def main():
    inp, d = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    files = os.path.join(d, "files")
    os.makedirs(files, exist_ok=True)
    im = speed.magick()
    w = "/tmp/encode"
    os.makedirs(w, exist_ok=True)

    def keep(path, ext):
        """The file by its content: the same bytes of two sides or systems are one file."""
        with open(path, "rb") as f:
            h = hashlib.sha256(f.read()).hexdigest()
        n = os.path.getsize(path)
        to = os.path.join(files, "%s.%s" % (h[:32], ext))
        if os.path.exists(to):
            os.remove(path)
        else:
            shutil.move(path, to)
        return n, h

    def race(jobs, ext, rounds, what):
        """The jobs {name: command, the output last} in turn: {name: (bytes, SHA-256, wall, cpu)}; None for one whose first run
        fails. A run of each before the rounds is not counted: the files come from the disk then."""
        o = os.path.join(w, "o." + ext)
        got, first = {}, {}
        for n in range(rounds + 1):
            for name in list(jobs) if n % 2 else list(jobs)[::-1]:
                if name in first and first[name] is None:
                    continue
                if os.path.exists(o):
                    os.remove(o)
                t = speed.once([jobs[name] + [o]])
                if t is None or not os.path.exists(o) or not os.path.getsize(o):
                    if n:
                        sys.exit("%s: %s fails in round %d" % (name, what, n))
                    first[name] = None
                elif not n:
                    first[name] = keep(o, ext)
                else:
                    got.setdefault(name, []).append(t)
        return {x: first[x] + (middle(y[0] for y in got[x]), middle(y[1] for y in got[x])) if first[x] else None for x in jobs}

    out = open(os.path.join(d, "images.tsv"), "w", encoding="utf-8")
    out.write("side\tphoto\tformat\tquality\tbytes\tsha256\twall_ms\tcpu_ms\trounds\n")
    for fmt, (qs, rounds) in IMAGES.items():
        sides = dict(im)
        for i in range(1, 25):
            for q in qs:
                r = race({s: [im[s], os.path.join(inp, "kodak", "%02d.png" % i), "-strip", "-quality", str(q)] for s in sides}, fmt, rounds, "%s q%d of photo %d" % (fmt, q, i))
                for s, x in r.items():
                    if x is None:
                        if i > 1 or q != qs[0]:
                            sys.exit("%s: %s q%d of photo %d fails" % (s, fmt, q, i))
                        print("%s: ImageMagick writes no %s" % (s, fmt), flush=True)
                        del sides[s]
                        continue
                    out.write("%s\t%02d\t%s\t%d\t%d\t%s\t%.2f\t%.2f\t%d\n" % ((s, i, fmt, q) + x + (rounds,)))
        out.flush()
        print("%s: %d qualities of 24 photos, %d rounds: %s" % (fmt, len(qs), rounds, ", ".join(sides)), flush=True)
    out.close()

    out = open(os.path.join(d, "videos.tsv"), "w", encoding="utf-8")
    out.write("side\tclip\tcodec\tsettings\tbytes\tsha256\twall_ms\tcpu_ms\trounds\n")
    todo = [(s,) + p for s, ff in speed.FF.items() for p in plans(s, ff)]
    for codec in dict.fromkeys(p[1] for p in todo):
        # every way of the codec in turn: the distribution, ours, ours at its slower preset
        ways = [p for p in todo if p[1] == codec]
        for clip in CLIPS:
            for crf in sorted({c for p in ways for c in p[3]}):
                r = race({(s, " ".join(opt)): [speed.FF[s]] + speed.Q + ["-i", os.path.join(inp, clip + ".mp4"), "-pix_fmt", "yuv420p"] + opt + ["-crf", str(crf), "-an"] for s, _, opt, crfs in ways if crf in crfs},
                         "mp4", ROUNDS, "%s crf %d of %s" % (codec, crf, clip))
                for (s, opt), v in r.items():
                    if v is None:
                        sys.exit("%s: %s -crf %d of %s fails" % (s, opt, crf, clip))
                    out.write("%s\t%s\t%s\t%s -crf %d\t%d\t%s\t%.1f\t%.1f\t%d\n" % ((s, clip, codec, opt, crf) + v + (ROUNDS,)))
            out.flush()
        print("%s, %d rounds: %s" % (codec, ROUNDS, "; ".join("%s %s" % (s, " ".join(opt)) for s, _, opt, _ in ways)), flush=True)
    out.close()
    shutil.rmtree(w)


if __name__ == "__main__":
    main()
