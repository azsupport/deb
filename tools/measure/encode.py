#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""encode.py <inputs> <directory>: the files whose size at the same quality is compared: every photo of the Kodak suite as
JPEG, WebP and AVIF by ImageMagick, and the three clips as H.264 and AV1 by ffmpeg, over the qualities a site uses, by the
programs of the distribution and by ours. score.py measures their quality afterwards, all of them on one machine with one
decoder.

  <directory>/files/...   the files, one of each content (their name is the start of their SHA-256)
  <directory>/images.tsv  side, photo, format, quality, bytes, SHA-256
  <directory>/videos.tsv  side, clip, codec, settings, bytes, SHA-256, wall_ms and cpu_ms of the encoding (one run)
"""
import hashlib
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speed  # noqa: E402

IMAGES = {"jpg": (40, 50, 60, 65, 70, 75, 80, 85, 90, 95), "webp": (40, 50, 60, 65, 70, 75, 80, 85, 90, 95),
          "avif": (20, 30, 40, 45, 50, 55, 60, 65, 70, 80, 90)}
CLIPS = ("pedestrian_area", "tractor", "crowd_run")
X264 = (18, 21, 24, 27, 30, 33)
AV1 = (20, 27, 34, 41, 48, 55)
# the presets of SVT-AV1: 8 is that of the comparison; a preset of a newer SVT-AV1 is a faster one, so ours also takes the two
# slower ones: what it gives in the time the distribution takes
PRESETS = {"distribution": ("8",), "azsupport": ("8", "7", "6")}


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

    out = open(os.path.join(d, "images.tsv"), "w", encoding="utf-8")
    out.write("side\tphoto\tformat\tquality\tbytes\tsha256\n")
    for side in speed.FF:
        for fmt, qs in IMAGES.items():
            done = 0
            for i in range(1, 25):
                for q in qs:
                    o = os.path.join(w, "o." + fmt)
                    t = speed.once([[im[side], os.path.join(inp, "kodak", "%02d.png" % i), "-strip", "-quality", str(q), o]])
                    if t is None or not os.path.exists(o) or not os.path.getsize(o):
                        if not done:
                            break
                        sys.exit("%s: %s q%d of photo %d fails" % (side, fmt, q, i))
                    n, h = keep(o, fmt)
                    out.write("%s\t%02d\t%s\t%d\t%d\t%s\n" % (side, i, fmt, q, n, h))
                    done += 1
                if not done:
                    print("%s: ImageMagick writes no %s" % (side, fmt), flush=True)
                    break
            print("%s %s: %d files" % (side, fmt, done), flush=True)
    out.close()
    out = open(os.path.join(d, "videos.tsv"), "w", encoding="utf-8")
    out.write("side\tclip\tcodec\tsettings\tbytes\tsha256\twall_ms\tcpu_ms\n")
    for side, ff in speed.FF.items():
        enc = speed.encoders(ff)
        for codec, crfs, opt in [("h264", X264, ["-c:v", "libx264", "-preset", "medium"])] + [("av1", AV1, ["-c:v", "libsvtav1", "-preset", p]) for p in PRESETS[side]]:
            if opt[1] not in enc:
                print("%s: ffmpeg has no %s" % (side, opt[1]), flush=True)
                continue
            for clip in CLIPS:
                for crf in crfs:
                    o = os.path.join(w, "o.mp4")
                    t = speed.once([[ff] + speed.Q + ["-i", os.path.join(inp, clip + ".mp4"), "-pix_fmt", "yuv420p"] + opt + ["-crf", str(crf), "-an", o]])
                    if t is None:
                        sys.exit("%s: %s crf %d of %s fails" % (side, codec, crf, clip))
                    n, h = keep(o, "mp4")
                    out.write("%s\t%s\t%s\t%s\t%d\t%s\t%.1f\t%.1f\n" % (side, clip, codec, " ".join(opt[2:] + ["-crf", str(crf)]), n, h, t[0], t[1]))
            print("%s %s: done" % (side, " ".join([codec] + opt[2:])), flush=True)
    out.close()
    shutil.rmtree(w)


if __name__ == "__main__":
    main()
