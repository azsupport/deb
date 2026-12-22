#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""inputs.py <directory>: the pictures and the videos of the measurements, the same for every system.

  kodak/01.png ... 24.png  the 24 photos of the Kodak Lossless True Color Image Suite (768x512, 512x768), from a copy on
                           GitHub at a fixed commit, their SHA-256 checked
  photo.jpg                the 24 photos as one picture of 6 by 4 (the upright ones turned): 4608x2048, 9.4 megapixels, the
                           size a phone uploads; JPEG, quality 92, 4:2:0
  photo.heic               the same picture as the HEIC of a phone (x265, quality 60)
  <clip>.mp4               the first 100 frames of three test sequences of Xiph.org (1080p), without loss (x264 -qp 0): the
                           reference of the quality of the video encoders
  upload.mp4               the three clips one after the other, twelve seconds of 1080p at 25 frames a second, H.264 (x264,
                           CRF 18): what a visitor uploads
  inputs.tsv               name, bytes, SHA-256, what it is

Run in a container of Ubuntu 24.04 with ffmpeg, imagemagick, libheif-examples and libheif-plugin-x265 of Ubuntu: nothing of
the packages under test makes the inputs.
"""
import hashlib
import os
import subprocess
import sys
import urllib.request

KODAK = "https://raw.githubusercontent.com/MohamedBakrAli/Kodak-Lossless-True-Color-Image-Suite/dd2e1105fe8d9afe1120cd7e4c0e5e41f509a81b/PhotoCD_PCD0992/%02d.png"
XIPH = "https://media.xiph.org/video/derf/y4m/%s.y4m"
CLIPS = {"pedestrian_area": "pedestrian_area_1080p25", "tractor": "tractor_1080p25", "crowd_run": "crowd_run_1080p50"}
FRAMES = 100
HERE = os.path.dirname(os.path.abspath(__file__))
AGENT = {"User-Agent": "azsupport-deb-measure/1"}


def run(*cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def get(url, headers=None):
    for n in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=dict(AGENT, **(headers or {}))), timeout=300) as r:
                return r.read()
        except OSError as e:
            print("%s: %s (try %d)" % (url, e, n + 1), flush=True)
    sys.exit("no %s" % url)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sums(name):
    p = os.path.join(HERE, name)
    if not os.path.exists(p):
        return {}
    return {x.split()[1]: x.split()[0] for x in open(p, encoding="utf-8") if x.strip() and not x.startswith("#")}


def main():
    d = os.path.abspath(sys.argv[1])
    os.makedirs(os.path.join(d, "kodak"), exist_ok=True)
    known, rows = sums("inputs.sha256"), []

    def check(path, name, what):
        h = sha(path)
        if known.get(name, h) != h:
            sys.exit("%s: SHA-256 %s, not %s" % (name, h, known[name]))
        rows.append((name, os.path.getsize(path), h, what))

    photos = []
    for i in range(1, 25):
        p = os.path.join(d, "kodak", "%02d.png" % i)
        with open(p, "wb") as f:
            f.write(get(KODAK % i))
        check(p, "kodak/%02d.png" % i, "photo %d of the Kodak suite" % i)
        photos.append(p)
    # the picture of a camera: every photo on its side of 768x512, 6 by 4
    run("montage", *photos, "-rotate", "90<", "-geometry", "768x512+0+0", "-tile", "6x4", os.path.join(d, "photo.png"))
    size = subprocess.run(["identify", "-format", "%wx%h", os.path.join(d, "photo.png")], capture_output=True, text=True, check=True).stdout
    if size != "4608x2048":
        sys.exit("photo.png is %s, not 4608x2048" % size)
    run("convert", os.path.join(d, "photo.png"), "-strip", "-sampling-factor", "4:2:0", "-quality", "92", os.path.join(d, "photo.jpg"))
    run("heif-enc", "-q", "60", "-o", os.path.join(d, "photo.heic"), os.path.join(d, "photo.png"))
    rows.append(("photo.jpg", os.path.getsize(os.path.join(d, "photo.jpg")), sha(os.path.join(d, "photo.jpg")), "the 24 photos as one JPEG, 4608x2048, quality 92, 4:2:0"))
    rows.append(("photo.heic", os.path.getsize(os.path.join(d, "photo.heic")), sha(os.path.join(d, "photo.heic")), "the same picture as HEIC (x265, quality 60)"))
    os.remove(os.path.join(d, "photo.png"))
    # the clips: the header of the y4m and the first frames, by a range of the file
    lst = []
    for name, src in CLIPS.items():
        head = get(XIPH % src, {"Range": "bytes=0-255"})
        n = head.index(b"\n") + 1
        w, h = (int(next(x[1:] for x in head[:n].split() if x[:1] == k)) for k in (b"W", b"H"))
        # a frame: the line FRAME and 4:2:0 in 8 bits
        size = n + FRAMES * (6 + w * h * 3 // 2)
        data = get(XIPH % src, {"Range": "bytes=0-%d" % (size - 1)})
        if len(data) != size or data[n:n + 6] != b"FRAME\n" or data[size - w * h * 3 // 2 - 6:size - w * h * 3 // 2] != b"FRAME\n":
            sys.exit("%s: %d bytes, not %d frames of %dx%d" % (src, len(data), FRAMES, w, h))
        y = os.path.join(d, name + ".y4m")
        with open(y, "wb") as f:
            f.write(data)
        check(y, "%s.y4m" % name, "the first %d frames of %s of media.xiph.org" % (FRAMES, src))
        run("ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", y, "-c:v", "libx264", "-preset", "veryfast",
            "-qp", "0", os.path.join(d, name + ".mp4"))
        lst.append(y)
    # the upload: 25 frames a second, the frames of the clips one after the other
    run("ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *sum((["-r", "25", "-i", y] for y in lst), []),
        "-filter_complex", "".join("[%d:v]setsar=1[v%d];" % (i, i) for i in range(len(lst))) +
        "".join("[v%d]" % i for i in range(len(lst))) + "concat=n=%d:v=1[v]" % len(lst),
        "-map", "[v]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(d, "upload.mp4"))
    for y in lst:
        os.remove(y)
    for f, what in [(n + ".mp4", "%s without loss (x264 -qp 0)" % n) for n in CLIPS] + [("upload.mp4", "the three clips, 1080p, 25 frames a second, x264 CRF 18")]:
        rows.append((f, os.path.getsize(os.path.join(d, f)), sha(os.path.join(d, f)), what))
    with open(os.path.join(d, "inputs.tsv"), "w", encoding="utf-8") as f:
        f.write("name\tbytes\tsha256\twhat\n")
        for r in rows:
            f.write("%s\t%d\t%s\t%s\n" % r)
    print(open(os.path.join(d, "inputs.tsv"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
