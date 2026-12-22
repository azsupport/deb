#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""speed.py <inputs> <speed.tsv> [task,...]: the same work by the programs of the distribution and by ours, on one machine, one after
the other: the time, the processor time, the memory, the size of the result.

Each task is one process as a site starts it (thumbs24: 24 of them), the two sides in turn, their order changed in every
round; a first run of each is not counted (the files come from the disk then). wall_ms - from the start of the process to
its end; cpu_ms - the processor time of all its threads; rss_kb - the most memory it held, from /usr/bin/time in rounds of
their own; bytes - the file written. The same command is not the same quality where the two sides have another encoder (JPEG,
AVIF, AV1): encode.py and score.py compare those at one quality.
"""
import os
import re
import shutil
import subprocess
import sys
import time

FF = {"distribution": "/usr/bin/ffmpeg", "azsupport": "/usr/local/bin/ffmpeg"}
Q = ["-nostdin", "-hide_banner", "-loglevel", "error", "-y"]
# libaom, the encoder of AV1 of a distribution without SVT-AV1 (Ubuntu 22.04), at the fastest its good mode goes, by the quality
AOM = ["-c:v", "libaom-av1", "-cpu-used", "8", "-row-mt", "1", "-b:v", "0"]


def magick():
    """The command of each side: magick of ImageMagick 7, convert of ImageMagick 6."""
    d = "/usr/bin/magick" if os.path.exists("/usr/bin/magick") else "/usr/bin/convert"
    return {"distribution": d, "azsupport": "/usr/local/bin/magick"}


def encoders(ff):
    return set(re.findall(r"^ V\S+ (\S+)", subprocess.run([ff, "-hide_banner", "-encoders"], capture_output=True, text=True).stdout, re.M))


def once(cmds):
    """wall and processor time of the commands, one after the other."""
    t, cpu = time.perf_counter_ns(), 0.0
    for cmd in cmds:
        null = os.open(os.devnull, os.O_RDWR)
        pid = os.posix_spawn(cmd[0], cmd, os.environ, file_actions=[(os.POSIX_SPAWN_DUP2, null, 0), (os.POSIX_SPAWN_DUP2, null, 1), (os.POSIX_SPAWN_DUP2, null, 2)])
        _, status, ru = os.wait4(pid, 0)
        os.close(null)
        if os.waitstatus_to_exitcode(status):
            return None
        cpu += ru.ru_utime + ru.ru_stime
    return (time.perf_counter_ns() - t) / 1e6, cpu * 1e3


def rss(cmds):
    top = 0
    for cmd in cmds:
        r = subprocess.run(["/usr/bin/time", "-f", "rss %M"] + cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors="replace")
        m = re.findall(r"^rss (\d+)$", r.stderr, re.M)
        top = max(top, int(m[-1]) if m else 0)
    return top


def main():
    inp, res = os.path.abspath(sys.argv[1]), sys.argv[2]
    only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    w = "/tmp/speed"
    os.makedirs(w, exist_ok=True)
    im = magick()
    photo, heic, clip = (os.path.join(inp, x) for x in ("photo.jpg", "photo.heic", "upload.mp4"))
    kodak = [os.path.join(inp, "kodak", "%02d.png" % i) for i in range(1, 25)]
    # the 24 photos as JPEG, what a site has to make thumbnails of
    small = []
    for k in kodak:
        o = os.path.join(w, os.path.basename(k)[:-3] + "jpg")
        subprocess.run([im["distribution"], k, "-strip", "-quality", "90", o], check=True)
        small.append(o)
    enc = {s: encoders(FF[s]) for s in FF}
    # the encoder of AV1 of each side for a video of a site: SVT-AV1 where it is there
    av1 = {s: ["-c:v", "libsvtav1", "-preset", "8", "-crf", "35"] if "libsvtav1" in enc[s] else AOM + ["-crf", "35"] if "libaom-av1" in enc[s] else None for s in FF}

    def o(side, ext):
        return os.path.join(w, "%s.%s" % (side, ext))

    # task: (rounds, {side: ([commands], output)})
    tasks = [
        ("start-ffmpeg", 30, lambda s: ([[FF[s], "-hide_banner", "-version"]], None)),
        ("start-magick", 30, lambda s: ([[im[s], "-version"]], None)),
        ("photo-jpeg-360", 9, lambda s: ([[im[s], photo, "-resize", "360x", "-strip", "-quality", "85", o(s, "jpg")]], o(s, "jpg"))),
        ("photo-jpeg-1280", 9, lambda s: ([[im[s], photo, "-resize", "1280x", "-strip", "-quality", "85", o(s, "jpg")]], o(s, "jpg"))),
        # 75: ImageMagick of Ubuntu 24.04 writes every WebP at it, whatever it is asked for
        ("photo-webp-1280", 9, lambda s: ([[im[s], photo, "-resize", "1280x", "-strip", "-quality", "75", o(s, "webp")]], o(s, "webp"))),
        ("photo-avif-1280", 5, lambda s: ([[im[s], photo, "-resize", "1280x", "-strip", "-quality", "60", o(s, "avif")]], o(s, "avif"))),
        ("heic-jpeg-1280", 5, lambda s: ([[im[s], heic, "-resize", "1280x", "-strip", "-quality", "85", o(s, "jpg")]], o(s, "jpg"))),
        ("thumbs24", 9, lambda s: ([[im[s], p, "-resize", "360x", "-strip", "-quality", "85", o(s, "jpg")] for p in small], o(s, "jpg"))),
        ("frame-jpeg-640", 15, lambda s: ([[FF[s]] + Q + ["-ss", "2", "-i", clip, "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "3", "-update", "1", o(s, "jpg")]], o(s, "jpg"))),
        ("x264-720p", 5, lambda s: ([[FF[s]] + Q + ["-i", clip, "-vf", "scale=-2:720", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-an", o(s, "mp4")]], o(s, "mp4"))),
        ("x264-1080p", 5, lambda s: ([[FF[s]] + Q + ["-i", clip, "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-an", o(s, "mp4")]], o(s, "mp4"))),
        ("av1-720p", 5, lambda s: ([[FF[s]] + Q + ["-i", clip, "-vf", "scale=-2:720"] + av1[s] + ["-an", o(s, "mp4")]], o(s, "mp4")) if av1[s] else None),
    ]
    f = open(res, "w", encoding="utf-8")
    f.write("task\tside\tround\twall_ms\tcpu_ms\trss_kb\tbytes\tcommand\n")
    for name, rounds, make in tasks:
        if only and name not in only:
            continue
        plan = {}
        for s in FF:
            t = make(s)
            if t is None:
                f.write("%s\t%s\t\t\t\t\t\tnot in this package\n" % (name, s))
                print("%s %s: not in this package" % (name, s), flush=True)
                continue
            # the files of the runs before go: what is there after is of this run
            if t[1] and os.path.exists(t[1]):
                os.remove(t[1])
            if once(t[0]) is None or (t[1] and not (os.path.exists(t[1]) and os.path.getsize(t[1]))):
                r = subprocess.run(t[0][0], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
                why = (r.stderr.strip().splitlines() or ["exit %d" % r.returncode])[-1][:200]
                f.write("%s\t%s\t\t\t\t\t\tfails: %s\n" % (name, s, why.replace("\t", " ").replace(inp + "/", "")))
                print("%s %s fails: %s" % (name, s, why), flush=True)
                continue
            plan[s] = t
        size = {s: os.path.getsize(plan[s][1]) if plan[s][1] else "" for s in plan}
        mem = {s: [rss(plan[s][0]) for _ in range(3)] for s in plan}
        got = {s: [] for s in plan}
        for n in range(rounds):
            order = list(plan) if n % 2 == 0 else list(plan)[::-1]
            for s in order:
                got[s].append(once(plan[s][0]))
        for s in plan:
            cmd = " ".join(os.path.basename(x) if x.startswith((inp, w)) else x for x in plan[s][0][0]) + (" (and 23 more)" if len(plan[s][0]) > 1 else "")
            for n, g in enumerate(got[s]):
                f.write("%s\t%s\t%d\t%.2f\t%.2f\t%s\t%s\t%s\n" % (name, s, n + 1, g[0], g[1], mem[s][n] if n < 3 else "", size[s], cmd))
            m = sorted(g[0] for g in got[s])[len(got[s]) // 2]
            c = sorted(g[1] for g in got[s])[len(got[s]) // 2]
            print("%-16s %-12s wall %9.1f ms  cpu %9.1f ms  %8d KB  %s bytes" % (name, s, m, c, max(mem[s]), size[s]), flush=True)
        f.flush()
    f.close()
    shutil.rmtree(w)


if __name__ == "__main__":
    main()
