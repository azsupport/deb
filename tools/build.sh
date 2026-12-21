#!/bin/sh
# tools/build.sh <site> - the apt repository https://deb.azsupport.dev (aZ, 25.11.2026:
# «давай тогда уж и свой репозиторий убунты сделаем? чтобы по apt и ставилось и
# обновлялось?», «а может репозиторий уже не ports делать? а apt?»; apt.azsupport.com
# until 17:51 that day: «может зря назвали домен apt ? может надо было .deb раз файлы там
# deb?»; deb.azsupport.com until 18:36: «пакеты на azsupport.dev ... делаем так»): the Debian packages
# that the workflow ubuntu.yml of azsupport/ports publishes in its releases
# azsupport-<ubuntu24|ubuntu22|debian13|debian12>-amd64<v3|v2> (azsupport-<...>-amd64-<v3|v2> before
# 07.12.2026, read until the first publish of the new name), as a repository of the usual layout:
#
#   pool/<v3|v2>/a/<package>/<package>_<version>_<amd64|all>.deb
#   dists/<suite>/<v3|v2>/binary-amd64/Packages, Packages.gz, Packages.xz
#   dists/<suite>/Release, InRelease, Release.gpg         signed with APT_SIGNING_KEY
#   azsupport.gpg, azsupport.asc                          the public key (signed-by)
#   index.html, ru/index.html                             README.md and README.ru.md, for people
#
# A suite per release of Ubuntu (noble 24.04, jammy 22.04) and of Debian (trixie 13,
# bookworm 12; aZ, 25.11.2026: «на deb можно ещё варианты для дебияна положить вместе с
# вариантами для убунты?»), a component per level of the
# processor (v3: x86-64-v3, AVX2; v2: x86-64-v2). The versions before the new ones stay
# in the pool and in Packages, taken from the site as it is (an apt that read the index
# just before a publish still finds its files); older ones go. The packages of each suite
# are those built on its release (their versions end in ~ubuntu24.04, ~debian12...), so
# their files in the pool differ. A suite and level that ports has not published yet
# (no release) and the site has not either is left out, with a warning; once on the site,
# its release missing fails the build. So is a package of a release that ports has not
# published yet (Manticore Search 14 and 32, the job manticore of ubuntu.yml, come after
# FFmpeg): left out until it is in the release, and once on the site, missing there fails.
#
# Environment: APT_SIGNING_KEY (OpenPGP, armoured, without a passphrase; made by aZ, the
# key 066D1CFEC0E3E3FA2CBA4B64261ACA1444125709 "aZ <github@azsupport.com>", since 25.11.2026
# 18:16: «подпись пусть будет не APT , а aZ рекламируя меня»), SITE_URL
# (the site as it is; default https://deb.azsupport.dev), FORCE=1 (a new site even when
# no package changed). GITHUB_OUTPUT: changed=yes|no, suites=<suite>/<level>... (those of
# the site made: the check of apt.yml at the address), new=<suite>/<level>/<package>=<version>...
# (the versions built into the site: that check compares what apt takes with them).
# Exit status: 0 done, 1 failed (nothing to publish then).
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.

set -u
site="${1:?usage: sh tools/build.sh <site directory>}"
live="${SITE_URL:-https://deb.azsupport.dev}"
src="https://github.com/azsupport/ports/releases/download"
fpr_want=066D1CFEC0E3E3FA2CBA4B64261ACA1444125709
# <suite>:<system>:<release>
suites="noble:ubuntu:24.04 jammy:ubuntu:22.04 trixie:debian:13 bookworm:debian:12"
levels="v3 v2"
# azsupport-manticore-lemmatizer: the dictionaries of the lemmatizers of both lines of Manticore Search, data alone
# (Architecture all; ubuntu.yml of ports since 16.12.2026)
pkgs="azsupport-ffmpeg azsupport-imagemagick7 azsupport-manticore14 azsupport-manticore14-columnar azsupport-manticore32 azsupport-manticore32-columnar azsupport-manticore-lemmatizer"
w="$(mktemp -d "${RUNNER_TEMP:-/tmp}/apt.XXXXXX")" || exit 1
say() { printf '[apt %s] %s\n' "$(date -u '+%H:%M:%S')" "$*"; }
err() { echo "::error title=apt::$*"; exit 1; }
# our names in the footer of the pages: tools/azbsd-brand.mk, a copy of the file of azsupport/ports, the one place
# of them (DEB: the one name of the .deb and of this repository)
brand() { sh "$(dirname "$0")/azbsd-brand.sh" DEB "$@"; }
foot_html="$(brand CR_FOOT_HTML)" && about_en="$(brand ABOUT_AZSUPPORT_EN)" && about_ru="$(brand ABOUT_AZSUPPORT_RU)" ||
    err "no names of ours (tools/azbsd-brand.sh)"
# live_packages <url> <file>: a Packages of the site as it is: 0 and the file (HTTP 200); 1 and an empty file when
# it is not there (404) or does not come (lp: the answer, 000 for none), asked three times 10 seconds apart
live_packages() {
    for lpn in 1 2 3; do
        lp="$(curl -sSL --retry 2 -o "$2" -w '%{http_code}' "$1" 2>/dev/null)"
        case "$lp" in 200) return 0 ;; 404) break ;; esac
        [ "$lpn" = 3 ] || sleep 10
    done
    : > "$2"
    return 1
}
out() { [ -z "${GITHUB_OUTPUT:-}" ] || echo "$1" >> "$GITHUB_OUTPUT"; }
for t in apt-ftparchive gpg gpgv dpkg-deb curl gh sha256sum md5sum sha1sum xz gzip; do
    command -v "$t" > /dev/null 2>&1 || err "no $t"
done
mkdir -p "$site" || exit 1
[ -z "$(ls -A "$site")" ] || err "$site is not empty"
# absolute: the Release of each suite is made in its directory
site="$(cd "$site" && pwd)" || exit 1

# the key
export GNUPGHOME="$w/gnupg"
mkdir -m 700 "$GNUPGHOME" || exit 1
trap 'gpgconf --kill gpg-agent > /dev/null 2>&1' EXIT
[ -n "${APT_SIGNING_KEY:-}" ] || err "no secret APT_SIGNING_KEY"
printf '%s\n' "$APT_SIGNING_KEY" | gpg --batch --quiet --import 2> "$w/import.log" || err "the key does not import: $(tail -n 1 "$w/import.log")"
fpr="$(gpg --batch --with-colons --list-secret-keys | awk -F: '$1 == "fpr" { print $10; exit }')"
[ "$fpr" = "$fpr_want" ] || err "the key of APT_SIGNING_KEY is $fpr, not $fpr_want"
gpg --batch --export "$fpr" > "$site/azsupport.gpg" && gpg --batch --armor --export "$fpr" > "$site/azsupport.asc" || exit 1
# its user ID, for the log and index.html
uid="$(gpg --batch --with-colons --list-keys "$fpr" | awk -F: '$1 == "uid" { print $10; exit }')"
say "key $fpr $uid"
uid="$(printf '%s' "$uid" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g')"

# entry <deb> <path in the site>: its stanza of Packages
entry() {
    dpkg-deb -f "$1" | sed '/^$/d'
    printf 'Filename: %s\nSize: %s\nMD5sum: %s\nSHA1: %s\nSHA256: %s\n\n' "$2" "$(stat -c %s "$1")" \
        "$(md5sum < "$1" | cut -d ' ' -f 1)" "$(sha1sum < "$1" | cut -d ' ' -f 1)" "$(sha256sum < "$1" | cut -d ' ' -f 1)"
}
# field <stanza file> <name>
field() { sed -n "s/^$2: //p" "$1" | head -n 1; }

new=""
old=""
made=""
for sv in $suites; do
    suite="${sv%%:*}"; osv="${sv#*:}"; os="${osv%%:*}"; ver="${osv#*:}"
    # rel: in the names of the releases and files (ubuntu24, debian12); sys: the end of
    # the versions (~ubuntu24.04, ~debian12)
    rel="$os${ver%%.*}"; sys="$os$ver"
    case "$os" in ubuntu) label="Ubuntu $ver" ;; *) label="Debian $ver" ;; esac
    comps=""
    for lvl in $levels; do
        # the release: azsupport-<rel>-amd64<lvl> (amd64v3) since 07.12.2026 (aZ: the architecture
        # and its level as one token, as Ubuntu names its variants), its packages
        # <package>-<rel>-amd64<lvl>.deb; until its first publish the release of the old name,
        # azsupport-<rel>-amd64-<lvl>, which stays as it was
        tag="azsupport-$rel-amd64$lvl"; fs="$rel-amd64$lvl"
        d="$site/dists/$suite/$lvl/binary-amd64"
        mkdir -p "$w/$suite-$lvl" || exit 1
        # the site as it is: its Packages of this suite and level; none the first time (HTTP 404). Any other
        # answer fails the run, nothing published: until 21.12.2026 a failed read was taken for no Packages,
        # and the publish of the scheduled run 50713393100 (21.12.2026 02:18 UTC) left noble/v3 without its
        # versions before
        if ! live_packages "$live/dists/$suite/$lvl/binary-amd64/Packages" "$w/$suite-$lvl/Packages.live" && [ "$lp" != 404 ]; then
            err "$suite/$lvl: the site answers $live/dists/$suite/$lvl/binary-amd64/Packages with ${lp:-nothing}: nothing published"
        fi
        # not published yet: no release in ports (HTTP 404 of its first package) and nothing
        # of it on the site
        c="$(curl -sSL -r 0-0 -o /dev/null -w '%{http_code}' "$src/$tag/${pkgs%% *}-$fs.deb" 2>/dev/null)"
        if [ "$c" = 404 ]; then
            co="$(curl -sSL -r 0-0 -o /dev/null -w '%{http_code}' "$src/azsupport-$rel-amd64-$lvl/${pkgs%% *}-$rel-amd64-$lvl.deb" 2>/dev/null)"
            if [ "$co" != 404 ]; then
                echo "$suite/$lvl: no release $tag yet: azsupport-$rel-amd64-$lvl, its name before 07.12.2026"
                tag="azsupport-$rel-amd64-$lvl"; fs="$rel-amd64-$lvl"; c="$co"
            fi
        fi
        if [ "$c" = 404 ] && [ ! -s "$w/$suite-$lvl/Packages.live" ]; then
            echo "::warning title=apt::$suite/$lvl: no release $tag in azsupport/ports yet, and not on the site: left out"
            continue
        fi
        mkdir -p "$d" || exit 1
        : > "$d/Packages"
        for p in $pkgs; do
            f="$w/$suite-$lvl/$p.deb"
            # a package not in the release yet (HTTP 404) and not on the site: left out
            c="$(curl -sSL -r 0-0 -o /dev/null -w '%{http_code}' "$src/$tag/$p-$fs.deb" 2>/dev/null)"
            if [ "$c" = 404 ] && ! grep -q -x "Package: $p" "$w/$suite-$lvl/Packages.live"; then
                echo "::warning title=apt::$suite/$lvl: no $p-$fs.deb in the release $tag of azsupport/ports yet, and not on the site: left out"
                continue
            fi
            curl -fsSL --retry 3 -o "$f" "$src/$tag/$p-$fs.deb" &&
                curl -fsSL --retry 3 -o "$f.sha256" "$src/$tag/$p-$fs.deb.sha256" ||
                err "$tag: $p-$fs.deb does not download"
            [ "$(cut -d ' ' -f 1 "$f.sha256")" = "$(sha256sum < "$f" | cut -d ' ' -f 1)" ] || err "$tag: $p does not match its .sha256"
            # amd64, or all for a package of data alone (listed in binary-amd64 as the archives of Debian list theirs)
            pa="$(dpkg-deb -f "$f" Architecture)"
            [ "$(dpkg-deb -f "$f" Package)" = "$p" ] && { [ "$pa" = amd64 ] || [ "$pa" = all ]; } || err "$tag: the file of $p is not $p for amd64 (or all)"
            v="$(dpkg-deb -f "$f" Version)"
            case "$v" in *"~$sys") ;; *) err "$tag: $p $v is not a build for $label (~$sys)" ;; esac
            path="pool/$lvl/a/$p/${p}_${v}_$pa.deb"
            mkdir -p "$site/pool/$lvl/a/$p" && cp "$f" "$site/$path" || exit 1
            entry "$site/$path" "$path" >> "$d/Packages"
            new="$new $suite/$lvl/$p=$v"
            # the version before (the highest of the site other than this one), kept
            awk -v p="$p" -v v="$v" 'BEGIN { RS = ""; FS = "\n" }
                { pk = ""; vv = ""; fn = ""; sh = ""
                  for (i = 1; i <= NF; i++) {
                      if ($i ~ /^Package: /) pk = substr($i, 10)
                      if ($i ~ /^Version: /) vv = substr($i, 10)
                      if ($i ~ /^Filename: /) fn = substr($i, 11)
                      if ($i ~ /^SHA256: /) sh = substr($i, 9) }
                  if (pk == p && vv != v) print vv "\t" fn "\t" sh }' "$w/$suite-$lvl/Packages.live" > "$w/$suite-$lvl/$p.prev"
            pv=""; pf=""; ps=""
            while IFS="$(printf '\t')" read -r cv cf cs; do
                if [ -z "$pv" ] || dpkg --compare-versions "$cv" gt "$pv"; then pv="$cv"; pf="$cf"; ps="$cs"; fi
            done < "$w/$suite-$lvl/$p.prev"
            # every version of the site, for changed below
            for lv in $(awk -v p="$p" 'BEGIN { RS = ""; FS = "\n" } { pk = ""; vv = ""
                for (i = 1; i <= NF; i++) { if ($i ~ /^Package: /) pk = substr($i, 10); if ($i ~ /^Version: /) vv = substr($i, 10) }
                if (pk == p) print vv }' "$w/$suite-$lvl/Packages.live"); do
                old="$old $suite/$lvl/$p=$lv"
            done
            if [ -n "$pv" ] && dpkg --compare-versions "$pv" lt "$v"; then
                mkdir -p "$site/${pf%/*}" &&
                    curl -fsSL --retry 3 -o "$site/$pf" "$live/$pf" &&
                    [ "$(sha256sum < "$site/$pf" | cut -d ' ' -f 1)" = "$ps" ] &&
                    entry "$site/$pf" "$pf" >> "$d/Packages" &&
                    say "$suite/$lvl: $p $pv kept next to $v" ||
                    echo "::warning title=apt::$suite/$lvl: $p $pv of the site not kept (it does not download or match)"
            fi
        done
        gzip -9nk "$d/Packages" && xz -9k "$d/Packages" || exit 1
        say "$suite/$lvl: $(grep -c '^Package: ' "$d/Packages") packages"
        comps="$comps $lvl"
        made="$made $suite/$lvl"
    done
    [ -n "$comps" ] || { say "$suite: left out ($label: nothing published yet)"; continue; }
    (
        cd "$site/dists/$suite" &&
            apt-ftparchive -o APT::FTPArchive::Release::Origin=azsupport -o APT::FTPArchive::Release::Label=azsupport \
                -o "APT::FTPArchive::Release::Suite=$suite" -o "APT::FTPArchive::Release::Codename=$suite" \
                -o "APT::FTPArchive::Release::Version=$ver" -o "APT::FTPArchive::Release::Components=${comps# }" \
                -o APT::FTPArchive::Release::Architectures=amd64 \
                -o "APT::FTPArchive::Release::Description=FFmpeg, ImageMagick 7 and Manticore Search of azsupport for $label (v3: x86-64-v3, v2: x86-64-v2)" \
                release . > "$w/Release-$suite" && mv "$w/Release-$suite" Release &&
            gpg --batch --yes --pinentry-mode loopback --passphrase '' --local-user "$fpr" --digest-algo SHA512 --clearsign -o InRelease Release &&
            gpg --batch --yes --pinentry-mode loopback --passphrase '' --local-user "$fpr" --digest-algo SHA512 -abs -o Release.gpg Release &&
            gpgv --quiet --keyring "$site/azsupport.gpg" InRelease 2> /dev/null &&
            gpgv --quiet --keyring "$site/azsupport.gpg" Release.gpg Release 2> /dev/null
    ) || err "dists/$suite: the Release is not made or not signed"
done

[ -n "$made" ] || err "nothing published in azsupport/ports: no suite"
# apt reads each suite and level of the new site (file:) and takes the new versions
for sv in $suites; do
    suite="${sv%%:*}"
    for lvl in $levels; do
        case " $made " in *" $suite/$lvl "*) ;; *) continue ;; esac
        q="$w/apt-$suite-$lvl"
        mkdir -p "$q/lists/partial" "$q/archives/partial" "$q/etc" || exit 1
        echo "deb [signed-by=$site/azsupport.gpg] file:$site $suite $lvl" > "$q/etc/sources.list"
        a() {
            sb=""; [ "$(id -u)" != 0 ] || sb="-o APT::Sandbox::User=root"
            # shellcheck disable=SC2086
            "$@" -q $sb -o Dir::State::Lists="$q/lists" -o Dir::Cache="$q" -o Dir::Cache::archives="$q/archives" \
                -o Dir::Etc::SourceList="$q/etc/sources.list" -o Dir::Etc::SourceParts=/nonexistent -o Debug::NoLocking=1
        }
        a apt-get update > "$q.log" 2>&1 && ! grep -q -E '^(E|W):' "$q.log" || err "$suite/$lvl: apt does not take the site: $(grep -E '^(E|W):' "$q.log" | head -n 2 | tr '\n' ' ')"
        # the packages built into this suite and level
        for p in $(printf '%s\n' $new | sed -n "s|^$suite/$lvl/\([^=]*\)=.*|\1|p"); do
            want="$(printf '%s\n' $new | sed -n "s|^$suite/$lvl/$p=||p")"
            got="$(a apt-cache policy "$p" 2>/dev/null | sed -n 's/^ *Candidate: //p')"
            [ "$got" = "$want" ] || err "$suite/$lvl: apt takes $p ${got:-none}, not $want"
        done
    done
done
say "apt takes every suite and level (file:):$made"
out "suites=${made# }"
out "new=${new# }"

# the pages for people: README.md as index.html and README.ru.md as ru/index.html, drawn by
# the markdown API of GitHub in its mode markdown, as it draws a README (the mode gfm of the
# comments makes every line break of the text a <br>: 04.12.2026; GH_TOKEN of the run),
# with our copyright in the footer (aZ, 04.12.2026: «копирайт ссылкой https://azsupport.com
# везде, в каждом документе»), the key and the builds of this site. A README that cannot be
# drawn leaves a short page with a link to it: the repository itself never waits on a page.
built="$(date -u '+%Y-%m-%d %H:%M UTC')"
vers="$(printf ' %s' $new | sed 's/ \([^ ]*\)/<br><code>\1<\/code>/g')"
page() {
    # page <README> <output> <lang>
    md="$1" html="$2" lang="$3"
    if [ "$lang" = ru ]; then
        foot="$foot_html — $about_ru."
        keyl="Ключ: <code>$fpr</code> ($uid). Собрано $built:"
        miss="README не отрисован: <a href=\"https://github.com/azsupport/deb/blob/main/README.ru.md\">README.ru.md</a>."
    else
        foot="$foot_html: $about_en."
        keyl="The key: <code>$fpr</code> ($uid). Built $built:"
        miss="The README is not drawn: <a href=\"https://github.com/azsupport/deb/blob/main/README.md\">README.md</a>."
    fi
    mkdir -p "$(dirname "$html")" || return 1
    if ! gh api -X POST markdown -F "text=@$md" -f mode=markdown -f context=azsupport/deb > "$w/body.html" 2> "$w/body.err" ||
            ! grep -q '<h1' "$w/body.html"; then
        echo "::warning title=apt::$md not drawn: $(head -c 200 "$w/body.err")"
        printf '<h1>deb.azsupport.dev</h1>\n<p>%s</p>\n' "$miss" > "$w/body.html"
    fi
    # the links of the README: the other language, the files of this repository on GitHub; the anchors
    # of the headings without the prefix GitHub gives them in its pages, on the heading itself: the API
    # puts the id on an empty <a class="anchor"> after it, which only the CSS of GitHub shows, and a
    # link of the contents to an element not drawn goes nowhere (04.12.2026, on an iPhone)
    sed -E -e 's#<div class="markdown-heading"><(h[1-6])([^>]*)>(.*)</\1><a id="(user-content-)?([^"]*)" class="anchor"[^>]*>(<span[^>]*></span>)?</a>#<div class="markdown-heading"><\1 id="\5"\2>\3</\1>#' \
        -e 's#href="README\.ru\.md"#href="/ru/"#g' -e 's#href="README\.md"#href="/"#g' \
        -e 's#href="([^"\#/:][^":]*)"#href="https://github.com/azsupport/deb/blob/main/\1"#g' \
        -e 's#(id|name)="user-content-#\1="#g' "$w/body.html" > "$w/body2.html" || return 1
    n="$(grep -c 'class="anchor"' "$w/body2.html")"
    [ "$n" = 0 ] || echo "::warning title=apt::$md: $n headings keep their id on <a class=\"anchor\"> (a new form of the markdown API?): the links of the contents go there"
    {
        cat <<EOF
<!DOCTYPE html>
<html lang="$lang"><head><meta charset="utf-8"><title>deb.azsupport.dev</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;color:#1f2328;max-width:62rem;margin:2rem auto;padding:0 1rem;overflow-wrap:break-word}
a{color:#0969da;text-decoration:none}a:hover{text-decoration:underline}
h1,h2{border-bottom:1px solid #d1d9e0;padding-bottom:.3em}h1,h2,h3{line-height:1.25;margin:1.5em 0 1em}
code{font:85% ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:#818b981f;padding:.2em .4em;border-radius:6px}
pre{background:#f6f8fa;padding:16px;overflow:auto;border-radius:6px;line-height:1.45}pre code{background:none;padding:0;font-size:85%}
table{border-collapse:collapse;display:block;width:max-content;max-width:100%;overflow:auto;margin:0 0 16px}
th,td{border:1px solid #d1d9e0;padding:6px 13px}th{background:#f6f8fa;font-weight:600}tr:nth-child(2n){background:#f6f8fa}
footer{margin-top:3rem;border-top:1px solid #d1d9e0;padding-top:1rem;color:#59636e;font-size:90%}
</style>
</head><body>
EOF
        cat "$w/body2.html"
        printf '<footer>\n<p>%s</p>\n<p>%s%s</p>\n</footer>\n</body></html>\n' "$foot" "$keyl" "$vers"
    } > "$html"
}
page README.md "$site/index.html" en || err "index.html"
page README.ru.md "$site/ru/index.html" ru || err "ru/index.html"
: > "$site/.nojekyll"

# changed: a version built now that the site has not
miss=""
for x in $new; do
    case " $old " in *" $x "*) ;; *) miss="$miss $x" ;; esac
done
if [ -n "$miss" ] || [ -n "${FORCE:-}" ]; then
    out changed=yes
    say "changed:${miss:- (FORCE)}"
else
    out changed=no
    say "nothing changed: the site has$new"
fi
