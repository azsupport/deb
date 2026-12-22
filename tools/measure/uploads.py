#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""uploads.py <uploads.tsv>: what the programs of the distribution and ours do with files that are not what their name says,
as a site gets them from strangers. Every file is harmless and all of it stays on this machine: the "secret" is a file made
here, the "internal server" a web server of this script on 127.0.0.1. The programs run as they are installed, with the
policy of their package.

  uploads.tsv  side, case, command, exit, result (done: the file did what it was made for; refused; fails: neither), detail

  svg-as-png       a picture named .png that is an SVG with <image xlink:href="text:..."> of a file of the server: done -
                   the text of that file is in the picture
  text-file        ImageMagick given text:<file>: done - the file is drawn
  postscript-as-jpg  a picture named .jpg that is PostScript: done - Ghostscript ran it
  msl-script       a script of ImageMagick (msl:): done - it wrote a file of its own
  hls-as-mp4       a video named .mp4 that is a playlist of HLS: done - ffmpeg asked the address in it
  concat-as-mp4    a video named .mp4 that is a list of ffconcat: done - the other video of the server is in the result
"""
import http.server
import os
import re
import subprocess
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speed  # noqa: E402

SECRET = "a secret line of the server"


def main():
    asked = []

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            asked.append(self.path)
            self.send_response(404)
            self.end_headers()

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    w = "/tmp/uploads"
    os.makedirs(w, exist_ok=True)
    os.chdir(w)
    im = speed.magick()

    def put(name, text):
        with open(name, "w", encoding="utf-8") as f:
            f.write(text)

    put("secret.txt", SECRET + "\n")
    put("svg-as.png", '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="300" height="40"><image xlink:href="text:%s/secret.txt" width="300" height="40"/></svg>\n' % w)
    put("ps-as.jpg", "%!PS-Adobe-3.0\n%%BoundingBox: 0 0 100 30\n/Helvetica findfont 12 scalefont setfont 5 10 moveto (PostScript ran) show showpage\n")
    put("hls-as.mp4", "#EXTM3U\n#EXT-X-TARGETDURATION:2\n#EXT-X-MEDIA-SEQUENCE:0\n#EXTINF:2.0,\nhttp://127.0.0.1:%d/internal.ts\n#EXT-X-ENDLIST\n" % srv.server_port)
    put("concat-as.mp4", "ffconcat version 1.0\nfile other-video.mp4\n")
    subprocess.run([speed.FF["distribution"]] + speed.Q + ["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=25:duration=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "other-video.mp4"], check=True)
    f = open(sys.argv[1], "w", encoding="utf-8")
    f.write("side\tcase\tcommand\texit\tresult\tdetail\n")

    def colours(name):
        """How many colours the picture has: more than one - something is drawn in it."""
        if not os.path.exists(name) or not os.path.getsize(name):
            return 0
        r = subprocess.run([im["distribution"].replace("magick", "identify").replace("convert", "identify"), "-format", "%k", name], capture_output=True, text=True)
        return int(re.match(r"\d+", r.stdout).group(0)) if re.match(r"\d+", r.stdout) else 0

    for side in ("distribution", "azsupport"):
        ff, m = speed.FF[side], im[side]
        put("evil-%s.msl" % side, '<?xml version="1.0"?>\n<image><read filename="xc:red" size="10x10"/><write filename="%s/written-%s.png"/></image>\n' % (w, side))
        cases = [
            ("svg-as-png", [m, "svg-as.png", "o-%s-svg.png" % side], lambda: colours("o-%s-svg.png" % side) > 1),
            ("text-file", [m, "text:secret.txt", "o-%s-text.png" % side], lambda: colours("o-%s-text.png" % side) > 1),
            ("postscript-as-jpg", [m, "ps-as.jpg", "o-%s-ps.png" % side], lambda: colours("o-%s-ps.png" % side) > 1),
            ("msl-script", [m, "msl:evil-%s.msl" % side, "o-%s-msl.png" % side], lambda: os.path.exists("written-%s.png" % side)),
            ("hls-as-mp4", [ff] + speed.Q + ["-i", "hls-as.mp4", "-c", "copy", "o-%s-hls.mp4" % side], lambda: bool(asked)),
            ("concat-as-mp4", [ff] + speed.Q + ["-i", "concat-as.mp4", "-c", "copy", "o-%s-concat.mp4" % side],
             lambda: os.path.exists("o-%s-concat.mp4" % side) and os.path.getsize("o-%s-concat.mp4" % side) > 10000),
        ]
        for name, cmd, did in cases:
            asked.clear()
            try:
                r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=60)
                code, err = r.returncode, (r.stderr.strip().splitlines() or [""])[-1]
            except subprocess.TimeoutExpired:
                code, err = 124, "60 seconds"
            res = "done" if did() else "refused" if code > 0 else "fails"
            f.write("%s\t%s\t%s\t%d\t%s\t%s\n" % (side, name, " ".join([os.path.basename(cmd[0])] + cmd[1:]), code, res, err[:240].replace("\t", " ")))
            print("%-12s %-18s exit %4d %-8s %s" % (side, name, code, res, err[:140]), flush=True)
    f.close()
    srv.shutdown()


if __name__ == "__main__":
    main()
