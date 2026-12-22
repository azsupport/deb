#!/usr/bin/env python3
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
"""check-cve.py - the lists of the open CVE of the distributions (facts/cve/) held against their public sources, by anyone:

  python3 -I tools/check-cve.py debian-12 [--json FILE]    (or debian-13)
      counts them again: the open CVE of the security tracker of Debian (its JSON, about 100 MB, or FILE) of every source
      package that facts/elf.tsv says ffmpeg and imagemagick load; what the list has more or less is printed. The tracker goes
      on: a list of days ago differs by what has changed since then
  python3 -I tools/check-cve.py ubuntu-24.04 [--sample N]  (or ubuntu-22.04)
      each line of the list (or N of them, by chance) against the record of Canonical it is from: a fix that only the
      subscribers of Ubuntu Pro get, in the notice (osv/usn); no fix at all, in the record of the CVE (osv/cve)

Exit status: 0 the same, 1 a difference. Python alone.
"""
import argparse
import concurrent.futures
import json
import os
import random
import re
import sys
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts  # noqa: E402

TRACKER = "https://security-tracker.debian.org/tracker/data/json"
USN = "https://raw.githubusercontent.com/canonical/ubuntu-security-notices/main/osv/"
RELEASE = {"debian-12": "bookworm", "debian-13": "trixie"}
AGENT = {"User-Agent": "azsupport-deb-check/1"}


def get(url):
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except OSError:
            pass
    sys.exit("check-cve.py: %s does not come" % url)


def debian(system, path):
    tracker = json.load(open(path, encoding="utf-8")) if path else get(TRACKER)
    sources = {r["source"] for r in facts.table("elf") if r["system"] == system and r["side"] == "distribution" and r["source"]}
    now = {(p, c) for p in sources for c, x in tracker.get(p, {}).items() if c.startswith("CVE-") and x["releases"].get(RELEASE[system], {}).get("status") == "open"}
    ours = {(r["package"], r["cve"]) for r in facts.table("cve/" + system)}
    print("%s: %d source packages; open in the tracker %d CVE, in facts/cve/%s.tsv (%s) %d" % (
        system, len(sources), len({c for _, c in now}), system, facts.points()["counted"], len({c for _, c in ours})))
    count = {c for p, c in now if p != "glibc" and tracker[p][c]["releases"][RELEASE[system]].get("urgency") != "unimportant"}
    print("  the count of the page, without glibc and without those marked unimportant: in the tracker %d, on the page %d" % (len(count), facts.holes()[system][0]))
    for what, x in (("in the tracker alone", now - ours), ("in the list alone", ours - now)):
        for p, c in sorted(x):
            print("  %s: %s %s" % (what, p, c))
    return now == ours


def ubuntu(system, sample):
    rows = facts.table("cve/" + system)
    if sample:
        rows = random.sample(rows, min(sample, len(rows)))
    release = system[len("ubuntu-"):] + ":LTS"

    def one(r):
        year = r["cve"].split("-")[1]
        if r["state"] == "pro":
            name = r["notice"].rsplit("/", 1)[1]
            d = get(USN + "usn/%s.json" % name)
            hit = d and any(a["package"]["name"] == r["package"] and a["package"]["ecosystem"] == "Ubuntu:Pro:" + release and
                            any(e.get("fixed") == r["fixed_in"] for x in a["ranges"] for e in x["events"]) for a in d["affected"])
            named = d and re.search(r"\b%s\b" % r["cve"], json.dumps([d.get("upstream"), d.get("related"), d.get("details")]))
            return None if hit and named else "%s %s: %s does not say it is fixed in %s for Pro alone" % (r["package"], r["cve"], name, r["fixed_in"])
        d = get(USN + "cve/%s/UBUNTU-%s.json" % (year, r["cve"]))
        # an entry for the release, public or of Pro (universe has the second alone), and a fix in none of them
        e = [a for a in (d or {"affected": []})["affected"] if a["package"]["name"] == r["package"] and a["package"]["ecosystem"] in ("Ubuntu:" + release, "Ubuntu:Pro:" + release)]
        return None if e and not any("fixed" in x for a in e for y in a["ranges"] for x in y["events"]) else "%s %s: the record of Ubuntu does not have it open in %s" % (r["package"], r["cve"], system)

    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        bad = [x for x in ex.map(one, rows) if x]
    print("%s: %d lines of %d looked at, %d as their records say" % (system, len(rows), len(facts.table("cve/" + system)), len(rows) - len(bad)))
    print("  the count of the page, each CVE once, without glibc and without those Ubuntu has not evaluated: %d" % facts.holes()[system][0])
    for x in bad:
        print("  " + x)
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("system", choices=sorted(facts.LABEL))
    ap.add_argument("--json")
    ap.add_argument("--sample", type=int, default=0)
    a = ap.parse_args()
    sys.exit(0 if (debian(a.system, a.json) if a.system in RELEASE else ubuntu(a.system, a.sample)) else 1)


if __name__ == "__main__":
    main()
