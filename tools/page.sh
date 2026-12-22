#!/bin/sh
# Copyright (c) aZsupport.com, https://azsupport.com (BSD-2-Clause)
# tools/page.sh <README> <output> <en|ru> - a page of https://deb.azsupport.dev from README.md or README.ru.md: drawn by the
# markdown API of GitHub in its mode markdown, as it draws a README (the mode gfm of the comments makes every line break of the
# text a <br>: 04.12.2026; GH_TOKEN of the run), with the copyright of aZsupport.com, the key and the builds of the site. The
# charts of the page are charts/ of this repository, which tools/build.sh copies to /charts/ of the site; the page is light or
# dark as its reader has it, and so are they. A README that cannot be drawn leaves a short page with a link to it.
#
# Environment: KEY (the fingerprint of the key), KEY_UID (its user ID, as HTML), BUILT (the time), VERS (the versions, as
# HTML); BODY=<file>: the page drawn already (a preview where the API does not answer).
set -u
md="${1:?usage: sh tools/page.sh <README> <output> <en|ru>}" html="${2:?}" lang="${3:?}"
w="$(mktemp -d "${RUNNER_TEMP:-/tmp}/page.XXXXXX")" || exit 1
if [ "$lang" = ru ]; then
    foot="© <a href=\"https://azsupport.com\">aZsupport.com</a> — аренда, настройка и администрирование выделенных веб-серверов на FreeBSD и Linux с 2004 года."
    keyl="Ключ: <code>${KEY:-}</code> (${KEY_UID:-}). Собрано ${BUILT:-}:"
    miss="README не отрисован: <a href=\"https://github.com/azsupport/deb/blob/main/README.ru.md\">README.ru.md</a>."
else
    foot="© <a href=\"https://azsupport.com\">aZsupport.com</a>: lease, setup and administration of FreeBSD and Linux dedicated web servers since 2004."
    keyl="The key: <code>${KEY:-}</code> (${KEY_UID:-}). Built ${BUILT:-}:"
    miss="The README is not drawn: <a href=\"https://github.com/azsupport/deb/blob/main/README.md\">README.md</a>."
fi
mkdir -p "$(dirname "$html")" || exit 1
if [ -n "${BODY:-}" ]; then
    cp "$BODY" "$w/body.html" || exit 1
elif ! gh api -X POST markdown -F "text=@$md" -f mode=markdown -f context=azsupport/deb > "$w/body.html" 2> "$w/body.err" ||
        ! grep -q '<h1' "$w/body.html"; then
    echo "::warning title=apt::$md not drawn: $(head -c 200 "$w/body.err")"
    printf '<h1>deb.azsupport.dev</h1>\n<p>%s</p>\n' "$miss" > "$w/body.html"
fi
# the links of the README: the other language, the charts of the site, the files of this repository on GitHub; the anchors
# of the headings without the prefix GitHub gives them in its pages, on the heading itself: the API
# puts the id on an empty <a class="anchor"> after it, which only the CSS of GitHub shows, and a
# link of the contents to an element not drawn goes nowhere (04.12.2026, on an iPhone)
sed -E -e 's#<div class="markdown-heading"><(h[1-6])([^>]*)>(.*)</\1><a id="(user-content-)?([^"]*)" class="anchor"[^>]*>(<span[^>]*></span>)?</a>#<div class="markdown-heading"><\1 id="\5"\2>\3</\1>#' \
    -e 's#href="README\.ru\.md"#href="/ru/"#g' -e 's#href="README\.md"#href="/"#g' \
    -e 's#(src|srcset|href)="charts/#\1="/charts/#g' \
    -e 's#href="([^"\#/:][^":]*)"#href="https://github.com/azsupport/deb/blob/main/\1"#g' \
    -e 's#(id|name)="user-content-#\1="#g' "$w/body.html" > "$w/body2.html" || exit 1
n="$(grep -c 'class="anchor"' "$w/body2.html")"
[ "$n" = 0 ] || echo "::warning title=apt::$md: $n headings keep their id on <a class=\"anchor\"> (a new form of the markdown API?): the links of the contents go there"
{
    cat <<EOF
<!DOCTYPE html>
<html lang="$lang"><head><meta charset="utf-8"><title>deb.azsupport.dev</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<style>
:root{--ink:#1f2328;--soft:#59636e;--paper:#fff;--link:#0969da;--line:#d1d9e0;--shade:#f6f8fa;--code:#818b981f}
@media (prefers-color-scheme:dark){:root{--ink:#f0f6fc;--soft:#9198a1;--paper:#0d1117;--link:#4493f8;--line:#3d444d;--shade:#151b23;--code:#656c7633}}
body{font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;color:var(--ink);background:var(--paper);max-width:62rem;margin:2rem auto;padding:0 1rem;overflow-wrap:break-word}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
h1,h2{border-bottom:1px solid var(--line);padding-bottom:.3em}h1,h2,h3{line-height:1.25;margin:1.5em 0 1em}
code{font:85% ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--code);padding:.2em .4em;border-radius:6px}
pre{background:var(--shade);padding:16px;overflow:auto;border-radius:6px;line-height:1.45}pre code{background:none;padding:0;font-size:85%}
table{border-collapse:collapse;display:block;width:max-content;max-width:100%;overflow:auto;margin:0 0 16px}
th,td{border:1px solid var(--line);padding:6px 13px}th{background:var(--shade);font-weight:600}tr:nth-child(2n){background:var(--shade)}
picture{display:block;margin:0 0 16px}img{max-width:100%;height:auto}
@media (max-width:640px){table{font-size:14px;line-height:1.4}th,td{padding:4px 7px}td code,th code{padding:.1em .25em}}
footer{margin-top:3rem;border-top:1px solid var(--line);padding-top:1rem;color:var(--soft);font-size:90%}
</style>
</head><body>
EOF
    cat "$w/body2.html"
    printf '<footer>\n<p>%s</p>\n<p>%s%s</p>\n</footer>\n</body></html>\n' "$foot" "$keyl" "${VERS:-}"
} > "$html"
