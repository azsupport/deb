#!/bin/sh
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
# tools/page.sh <README> <output> <en|ru> - a page of https://deb.azsupport.dev from README.md or README.ru.md: drawn by the
# markdown API of GitHub in its mode markdown, as it draws a README (the mode gfm of the comments makes every line break of the
# text a <br>: 04.12.2026; GH_TOKEN of the run), with our copyright, the key and the builds of the site. The
# charts of the page are charts/ of this repository, which tools/build.sh copies to /charts/ of the site; the page is light or
# dark as its reader has it, and so are they. A README that cannot be drawn leaves a short page with a link to it.
#
# Environment: KEY (the fingerprint of the key), KEY_UID (its user ID, as HTML), BUILT (the time), VERS (the versions, as
# HTML); BODY=<file>: the page drawn already (a preview where the API does not answer).
set -u
# the letters of the text are those of UTF-8, whatever the machine has
export LC_ALL=C.UTF-8
md="${1:?usage: sh tools/page.sh <README> <output> <en|ru>}" html="${2:?}" lang="${3:?}"
w="$(mktemp -d "${RUNNER_TEMP:-/tmp}/page.XXXXXX")" || exit 1
# our name in the footer: tools/azbsd-brand.mk, a copy of the file of azsupport/ports, the one place of our names (DEB: that
# of the .deb and of this repository)
copyright="$(sh "$(dirname "$0")/azbsd-brand.sh" DEB CR_FOOT_HTML)" || exit 1
if [ "$lang" = ru ]; then
    foot="$copyright — аренда, настройка и администрирование выделенных веб-серверов на FreeBSD и Linux с 2004 года."
    keyl="Ключ: <code>${KEY:-}</code> (${KEY_UID:-}). Собрано ${BUILT:-}."
    list="Сборки на сайте"
    miss="README не отрисован: <a href=\"https://github.com/azsupport/deb/blob/main/README.ru.md\">README.ru.md</a>."
else
    foot="$copyright: lease, setup and administration of FreeBSD and Linux dedicated web servers since 2004."
    keyl="The key: <code>${KEY:-}</code> (${KEY_UID:-}). Built ${BUILT:-}."
    list="Builds on the site"
    miss="The README is not drawn: <a href=\"https://github.com/azsupport/deb/blob/main/README.md\">README.md</a>."
fi
# the builds of the site are one line that opens on a press, with their number; the id is inside, so that a link to #builds opens it
builds=""
[ -z "${VERS:-}" ] || builds="$(printf '<details><summary>%s: %d</summary>\n<p id="builds">%s</p></details>' "$list" "$(printf '%s' "$VERS" | grep -o '<code>' | grep -c .)" "${VERS#'<br>'}")"
# the two colours of the pictures, for the figures of the tables
colours="$(python3 -I "$(dirname "$0")/charts.py" --css)" || exit 1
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
# link of the contents to an element not drawn goes nowhere (04.12.2026, on an iPhone); a paragraph that is a link alone
# (how it was counted) is a small one. A picture and what follows it up to <br clear="left"> - its table, a line or two - are
# a pair: side by side on a wide page, as GitHub shows them too, one under the other on a phone. A short word of code (-strip) and a range (209–225) are never broken
sed -E -e 's#<div class="markdown-heading"><(h[1-6])([^>]*)>(.*)</\1><a id="(user-content-)?([^"]*)" class="anchor"[^>]*>(<span[^>]*></span>)?</a>#<div class="markdown-heading"><\1 id="\5"\2>\3</\1>#' \
    -e 's#href="README\.ru\.md"#href="/ru/"#g' -e 's#href="README\.md"#href="/"#g' \
    -e 's#(src|srcset|href)="charts/#\1="/charts/#g' \
    -e 's#href="([^"\#/:][^":]*)"#href="https://github.com/azsupport/deb/blob/main/\1"#g' \
    -e 's#(id|name)="user-content-#\1="#g' \
    -e 's#^<p( dir="auto")?>(<a [^>]*>[^<]*</a></p>)$#<p class="how">\2#' \
    -e 's#^<p( dir="auto")?>(<a [^>]*>)?<img align="left" ([^>]*)>(</a>)?</p>$#<div class="pair"><img \3>#' \
    -e 's#^<br clear="left">$#</div><!-- pair -->#' \
    -e 's#<code>([^<]{1,16})</code>#<code class="short">\1</code>#g' \
    -e '/<[^>]*[0-9]–[0-9][^>]*>/!s#[0-9]+–[0-9]+#<span class="short">&</span>#g' \
    -e '/^<td/{/href=/!s#CVE-[0-9]{4}-[0-9]{4,}#<span class="short">&</span>#g;}' "$w/body.html" > "$w/body1.html" || exit 1
# every cell with the name of its column: on a phone a table of three columns and more stands as a list, row by row. And code
# (inline, and the commands): a line of it ends at a space or after a slash, never inside a word - its pieces are kept whole,
# with a place to break between them; what is longer than a line of a phone (the key) may break anywhere
cat > "$w/page.awk" <<'EOF'
# how many letters of it a reader sees
function seen(x) { gsub(/&[a-z0-9#]+;/, "x", x); gsub(/[\200-\277]/, "", x); return length(x) }
function pieces(s, sep,    r, x) {
    while (s != "") {
        if (match(s, /^ +/)) { r = r substr(s, 1, RLENGTH); s = substr(s, RLENGTH + 1); continue }
        match(s, "^([a-z]+:/)?/*[^ " sep "]*[" sep "]*")
        x = substr(s, 1, RLENGTH); s = substr(s, RLENGTH + 1)
        r = r (seen(x) > 38 ? x : "<span class=\"short\">" x "</span>") (s ~ /^[^ ]/ ? "<wbr>" : "")
    }
    return r
}
function code(s, sep,    r, a, n) {
    while (match(s, /<code>[^<]*<\/code>/)) {
        a = RSTART; n = RLENGTH
        r = r substr(s, 1, a - 1) "<code>" pieces(substr(s, a + 6, n - 13), sep) "</code>"
        s = substr(s, a + n)
    }
    return r s
}
/<pre/ { pre = 1 }
/^<footer>/ { sep = "/=" }
/^<thead>/ { n = 0 }
/^<tr>/ { c = 0 }
/^<th[ >]/ { t = $0; gsub(/<[^>]*>/, "", t); gsub(/"/, "\\&quot;", t); h[++n] = t == "" || t ~ /[?:]$/ ? t : t ":" }
/^<td[ >]/ { if (h[++c] != "") $0 = "<td data-label=\"" h[c] "\"" substr($0, 4) }
pre { match($0, /^(.*<pre[^>]*>)?(<code[^>]*>)?/); a = substr($0, 1, RLENGTH); t = substr($0, RLENGTH + 1); print a (t ~ /</ ? t : pieces(t, "/")) }
/<\/pre>/ { pre = 0; next }
!pre { print code($0, sep ? sep : "/") }
EOF
# the bytes of a letter are counted as they are, whichever awk it is (gawk in a UTF-8 locale takes no [\200-\277])
code() { LC_ALL=C awk -f "$w/page.awk" "$@"; }
code "$w/body1.html" > "$w/body2.html" || exit 1
# a picture without its table and its <br clear="left"> (or a new form of the API): no pairs then, the table under its picture
if [ "$(grep -c '^<div class="pair">' "$w/body2.html")" != "$(grep -c '^</div><!-- pair -->' "$w/body2.html")" ]; then
    echo "::warning title=apt::$md: the pictures and the ends of their pairs do not match: the page is made without pairs"
    sed -e 's#^<div class="pair">\(.*\)$#<p>\1</p>#' -e 's#^</div><!-- pair -->$##' "$w/body2.html" > "$w/body1.html" && mv "$w/body1.html" "$w/body2.html" || exit 1
fi
n="$(grep -c 'class="anchor"' "$w/body2.html")"
[ "$n" = 0 ] || echo "::warning title=apt::$md: $n headings keep their id on <a class=\"anchor\"> (a new form of the markdown API?): the links of the contents go there"
{
    cat <<EOF
<!DOCTYPE html>
<html lang="$lang"><head><meta charset="utf-8"><title>deb.azsupport.dev</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<style>
:root{--ink:#1a1d21;--soft:#69717c;--paper:#fff;--line:#e6e9ed;--shade:#f5f6f8}
@media (prefers-color-scheme:dark){:root{--ink:#eef2f7;--soft:#969fad;--paper:#0d1117;--line:#262c36;--shade:#161b22}}
$colours
*{box-sizing:border-box}
body{font:16px/1.6 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;color:var(--ink);background:var(--paper);max-width:48rem;margin:2.5rem auto;padding:0 1rem;overflow-wrap:break-word;-webkit-text-size-adjust:100%}
h1,h2,h3{font-weight:600;line-height:1.22;letter-spacing:-.015em;text-wrap:balance}
h1{font-size:28px;margin:0 0 1rem}h2{font-size:24px;margin:3.5rem 0 .6rem}h3{font-size:17px;letter-spacing:-.005em;margin:2.2rem 0 .7rem}
p,ul,pre{margin:0 0 1rem}ul{padding-left:1.2rem}li{margin:.35rem 0}
a{color:inherit;text-decoration:underline;text-decoration-color:var(--soft);text-decoration-thickness:1px;text-underline-offset:.2em}a:hover{text-decoration-thickness:2px}
strong{font-weight:600}
code{font:85% ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--shade);padding:.2em .4em;border-radius:6px}.short{white-space:nowrap}
pre{background:var(--shade);padding:16px;white-space:pre-wrap;overflow-wrap:anywhere;border-radius:12px;line-height:1.5}pre code{background:none;padding:0;font-size:85%}
img{display:block;max-width:100%;height:auto}
/* a picture, and beside it its table, what there is to say and how it was counted: the width of the page is cut at its golden point */
.pair{display:grid;grid-template-columns:61.8% 1fr;grid-template-rows:auto auto auto auto 1fr;column-gap:28px;margin:0 0 20px}.pair>*{grid-column:2}.pair img{grid-column:1;grid-row:1/6;width:100%}
.pair table{margin:-7px 0 14px}.pair p,.pair+p:not(:has(+table)){margin:0 0 12px;color:var(--soft);font-size:14px}.pair .how{grid-row:5;align-self:end;margin:0}.pair th,.pair td{padding-right:12px}
/* what the gain of the picture costs: a table with a heading of its own */
.pair p:has(>strong:only-child){margin:-4px 0 8px;color:var(--ink);font-size:16px;line-height:1.3}.pair p+table{margin-top:0}
/* tables: hair lines alone, the figures of a column under each other */
table{display:block;width:max-content;max-width:100%;overflow:auto;border-collapse:collapse;margin:0 0 1.2rem;font-size:15px;line-height:1.5}
th,td{padding:10px 24px 10px 0;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th:last-child,td:last-child{padding-right:0}tbody tr:last-child td{border-bottom:0}
th{font-size:13px;font-weight:400;color:var(--soft);vertical-align:bottom;padding-bottom:7px}
/* the figures of the two sides: the better one blue, the worse one red, the same in the ink of the text */
[align=right]{text-align:right}td[align=right]{font-weight:500;font-variant-numeric:tabular-nums}td[align=right] strong{font-weight:500;color:var(--better)}td[align=right] em{font-style:normal;color:var(--worse)}
/* under a question: the line above its picture, the table as wide as the picture, the line below; the two lines after the first */
table:has(th[align=right]){display:table;width:100%}
p:has(+.pair),.markdown-heading:has(>h2)+p:has(+table [align=right]),
body>p:has(>strong:only-child)+p,body>p:has(>strong:only-child)+p+p,p.how{color:var(--soft);font-size:14px}
/* a table of four columns of text is wider than the page of text, in the middle */
table:has(tr>:nth-child(4)):not(:has([align=right])){--wide:min(62rem,100vw - 2rem);width:var(--wide);max-width:var(--wide);margin-left:calc((100% - var(--wide))/2)}
@media (min-width:641px){[align=right]{white-space:nowrap}}
@media (max-width:640px){.pair{display:block}.pair table{margin:20px 0}.pair p:has(>strong:only-child){margin:24px 0 4px}.pair p+table{margin:0 0 16px}body{margin-top:1.5rem}h1{font-size:24px}h2{font-size:22px;margin-top:3rem}th,td{padding-right:12px}table{font-size:14px}
table:has(tr>:nth-child(3)):not(:has([align=right])){--wide:100%;overflow:visible}table:has(tr>:nth-child(3)):not(:has([align=right])) :is(tbody,tr,td){display:block}
table:has(tr>:nth-child(3)):not(:has([align=right])) thead{display:none}table:has(tr>:nth-child(3)):not(:has([align=right])) tr{border-bottom:1px solid var(--line);padding:10px 0}
table:has(tr>:nth-child(3)):not(:has([align=right])) tr:last-child{border:0}table:has(tr>:nth-child(3)):not(:has([align=right])) td{border:0;padding:0}
table:has(tr>:nth-child(3)):not(:has([align=right])) td:first-child{font-weight:500}table:has(tr>:nth-child(3)):not(:has([align=right])) td+td::before{content:attr(data-label)" ";color:var(--soft)}}
footer{margin-top:4rem;border-top:1px solid var(--line);padding-top:1rem;color:var(--soft);font-size:14px}summary{width:max-content;padding:4px 0;cursor:pointer}summary:hover{color:var(--ink)}#builds{margin:.4rem 0 0}
</style>
</head><body>
EOF
    cat "$w/body2.html"
    printf '<footer>\n<p>%s</p>\n<p>%s</p>\n%s\n</footer>\n</body></html>\n' "$foot" "$keyl" "$builds" | code
} > "$html"
