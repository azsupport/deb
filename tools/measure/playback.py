#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""playback.py <playback.tsv>: what "ffmpeg -i <upload> -c:v libx264 out.mp4" makes of videos that phones, cameras and
screen recorders give, by the ffmpeg of the distribution and by ours: the profile of H.264, the format of the pixels and
their range. Phones, browsers and Safari play H.264 in 8 bits 4:2:0 up to the profile High.

The sources are made here by the ffmpeg of the distribution (a second of its test picture, 1280x720).
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speed  # noqa: E402

SOURCES = [
    ("hdr-10-bit", "HEVC in 10 bits, as phones film HDR", ["-c:v", "libx265", "-x265-params", "log-level=error", "-pix_fmt", "yuv420p10le"]),
    ("10-bit", "H.264 in 10 bits", ["-c:v", "libx264", "-pix_fmt", "yuv420p10le"]),
    ("422", "H.264 4:2:2, as cameras write", ["-c:v", "libx264", "-pix_fmt", "yuv422p"]),
    ("444", "H.264 4:4:4, as screen recorders write", ["-c:v", "libx264", "-pix_fmt", "yuv444p"]),
    ("full-range", "H.264 in the full range, as some phones write", ["-c:v", "libx264", "-pix_fmt", "yuvj420p", "-color_range", "pc"]),
]


def main():
    w = "/tmp/playback"
    os.makedirs(w, exist_ok=True)
    os.chdir(w)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        f.write("side\tsource\twhat\tprofile\tpixels\trange\tplays\n")
        for name, what, opt in SOURCES:
            subprocess.run([speed.FF["distribution"]] + speed.Q + ["-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=25:duration=1"] + opt + [name + ".mp4"], check=True)
            for side, ff in speed.FF.items():
                o = "o-%s-%s.mp4" % (side, name)
                r = subprocess.run([ff] + speed.Q + ["-i", name + ".mp4", "-c:v", "libx264", "-preset", "veryfast", o], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
                if r.returncode:
                    f.write("%s\t%s\t%s\t\t\t\tfails: %s\n" % (side, name, what, (r.stderr.strip().splitlines() or ["?"])[-1][:160]))
                    continue
                p = subprocess.run(["/usr/bin/ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=profile,pix_fmt,color_range", "-of", "json", o], capture_output=True, text=True, check=True)
                x = json.loads(p.stdout)["streams"][0]
                ok = x["pix_fmt"] == "yuv420p" and x.get("color_range") != "pc"
                f.write("%s\t%s\t%s\t%s\t%s\t%s\t%s\n" % (side, name, what, x.get("profile", ""), x["pix_fmt"], x.get("color_range", ""), "yes" if ok else "no"))
                print("%-12s %-11s %s %s %s: %s" % (side, name, x.get("profile"), x["pix_fmt"], x.get("color_range"), "plays" if ok else "does not play everywhere"))


if __name__ == "__main__":
    main()
