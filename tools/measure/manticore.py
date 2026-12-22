#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""manticore.py <results>: the packages of Manticore Search that a server of this system can take: sphinxsearch of the
distribution, manticore of Manticore Software (repo.manticoresearch.com) and ours; nothing of them is installed or run.

  manticore-packages.tsv  side, package, version, bytes to download, KB on the disk
  manticore-elf.tsv       side, package, file, bytes, what readelf says of it (elf.py), and openssl: the version of an
                          OpenSSL compiled into the file
Run as root in the container of system.sh, after its packages (binutils).
"""
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elf  # noqa: E402

REPO = "https://repo.manticoresearch.com/manticore-repo.noarch.deb"
COLS = ["type", "relro", "bind_now", "ssp", "fortify", "cet", "execstack", "runpath"]
OPENSSL = re.compile(rb"OpenSSL \d+\.\d+\.\d+[a-z]?(?:-[a-z]+)? +\d+ [A-Z][a-z]+ \d{4}")


def sh(*cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace", **kw)


def main():
    out = os.path.abspath(sys.argv[1])
    sets = [("distribution", ["sphinxsearch"])]
    p = "/tmp/manticore-repo.deb"
    # its package of the repository wants curl or wget and gnupg
    if not sh("curl", "-fsSL", "--retry", "3", "-o", p, REPO).returncode and not sh("apt-get", "install", "-y", "-q", p).returncode:
        sh("apt-get", "update", "-q")
        sets.append(("manticore-software", ["manticore"]))
    else:
        print("no packages of Manticore Software: %s" % REPO)
    sets += [("azsupport", ["azsupport-manticore32", "azsupport-manticore32-columnar"]), ("azsupport", ["azsupport-manticore14", "azsupport-manticore14-columnar"])]
    fp, fe = (open(os.path.join(out, n), "w", encoding="utf-8") for n in ("manticore-packages.tsv", "manticore-elf.tsv"))
    fp.write("side\tpackage\tversion\tdownload_bytes\tinstalled_kb\n")
    fe.write("side\tpackage\tfile\tbytes\t%s\topenssl\n" % "\t".join(COLS))
    for side, names in sets:
        for name in names:
            w = "/tmp/m-" + name
            os.makedirs(w, exist_ok=True)
            # apt downloads as the user _apt: the directory is open to it
            os.chmod(w, 0o777)
            r = sh("apt-get", "download", name, cwd=w)
            debs = [x for x in os.listdir(w) if x.endswith(".deb")]
            if r.returncode or len(debs) != 1:
                print("%s: no %s: %s" % (side, name, (r.stderr.strip().splitlines() or ["?"])[-1]))
                continue
            deb = os.path.join(w, debs[0])
            field = lambda n: sh("dpkg-deb", "-f", deb, n).stdout.strip()
            fp.write("%s\t%s\t%s\t%d\t%s\n" % (side, name, field("Version"), os.path.getsize(deb), field("Installed-Size")))
            sh("dpkg-deb", "-x", deb, w + "/x")
            n = 0
            for d, _, files in sorted(os.walk(w + "/x")):
                for x in sorted(files):
                    f = os.path.join(d, x)
                    if os.path.islink(f):
                        continue
                    with open(f, "rb") as fh:
                        if fh.read(4) != b"\x7fELF":
                            continue
                        fh.seek(0)
                        m = OPENSSL.search(fh.read())
                    e = elf.readelf(f)
                    fe.write("%s\t%s\t%s\t%d\t%s\t%s\n" % (side, name, f[len(w) + 2:], os.path.getsize(f), "\t".join(e[c] for c in COLS), m.group(0).decode() if m else ""))
                    n += 1
            print("%s %s %s: %d bytes, %s KB, %d ELF files" % (side, name, field("Version"), os.path.getsize(deb), field("Installed-Size"), n))
            shutil.rmtree(w)
    fp.close()
    fe.close()


if __name__ == "__main__":
    main()
