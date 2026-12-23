#!/bin/sh
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
# tools/measure/live.sh - whether https://deb.azsupport.com shows the pages and the pictures of this commit (measure.yml,
# parts=live: after a push to main). The two pages are made here as the site makes them (tools/page.sh) and compared with
# those that the site answers, up to the footer, which names the builds of the day; every picture byte by byte. Asked again
# for 25 minutes: the publication (apt.yml) takes a few, and GitHub Pages gives a file of before for up to ten more.
#
# Environment: GH_TOKEN (the markdown API), SITE_URL, TRIES (25, a minute apart). Exit status: 0 the same, 1 not.
set -u
url="${SITE_URL:-https://deb.azsupport.com}"
w="$(mktemp -d "${RUNNER_TEMP:-/tmp}/live.XXXXXX")" || exit 1
sh tools/page.sh README.md "$w/made/index.html" en && sh tools/page.sh README.ru.md "$w/made/ru/index.html" ru || exit 1
mkdir -p "$w/live/ru"
n=0
while :; do
    n=$((n + 1))
    bad=""
    for p in "" ru/; do
        curl -fsSL -o "$w/live/${p}index.html" "$url/$p" || { bad="$bad /$p"; continue; }
        sed '/^<footer>/,$d' "$w/made/${p}index.html" > "$w/a"
        sed '/^<footer>/,$d' "$w/live/${p}index.html" > "$w/b"
        cmp -s "$w/a" "$w/b" || bad="$bad /$p"
    done
    for f in charts/*.svg; do
        curl -fsSL -o "$w/x.svg" "$url/$f" && cmp -s "$w/x.svg" "$f" || bad="$bad /$f"
    done
    if [ -z "$bad" ]; then
        echo "$url shows the two pages and the $(ls charts/*.svg | wc -l) pictures of $(git rev-parse --short=10 HEAD), asked $n times; $(grep -o 'Built [0-9: -]* UTC' "$w/live/index.html")"
        exit 0
    fi
    [ "$n" -lt "${TRIES:-25}" ] || break
    sleep 60
done
echo "::error title=live::$url does not show $(git rev-parse --short=10 HEAD):$bad"
diff "$w/a" "$w/b" | head -n 20
exit 1
