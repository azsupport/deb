#!/bin/sh
# tools/build.sh <site> - the apt repository https://deb.azsupport.com (aZ, 25.11.2026:
# «давай тогда уж и свой репозиторий убунты сделаем? чтобы по apt и ставилось и
# обновлялось?», «а может репозиторий уже не ports делать? а apt?»; apt.azsupport.com
# until 17:51 that day: «может зря назвали домен apt ? может надо было .deb раз файлы там
# deb?»; deb.azsupport.com until 18:36: «пакеты на azsupport.dev ... делаем так»; and again
# deb.azsupport.com since the move of 21.12.2026, aZ 08.12.2026 12:09: «и я вот задумался насчёт
# .dev надо ли действительно это нам?», 12:29: «deb. для осталяем (на .com)»): the Debian packages
# that the workflow ubuntu.yml of azsupport/ports publishes in its releases
# azsupport-<ubuntu24|ubuntu22|debian13|debian12>-amd64<v3|v2> (azsupport-<...>-amd64-<v3|v2> before
# 07.12.2026, read until the first publish of the new name). A flat repository of apt per system
# and level, the files of both levels of a system side by side, the level in their names (aZ,
# 08.12.2026 12:47: «/pool a/azsupport- /azsupport- нафига в пути?»; 13:01: «так будет ход конём»):
#
#   <system>/<package>_<version>_<amd64|all><v3|v2>.deb   the packages; system: ubuntu24, ubuntu22, debian13, debian12
#   <system>/amd64<v3|v2>/Packages, Packages.gz, Packages.xz   (Filename: <system>/<file>)
#   <system>/amd64<v3|v2>/Release, InRelease, Release.gpg      signed with APT_SIGNING_KEY
#   azsupport.gpg, azsupport.asc                          the public key (signed-by)
#   index.html, ru/index.html                             README.md and README.ru.md, for people
#
# A server reads it by the line "deb [signed-by=...] https://deb.azsupport.com ubuntu24/$(ARCH)v3/":
# apt takes a suite ending in / as the directory of a flat repository (the URI, the suite, then
# InRelease and Packages) and a Filename from the URI, and puts the architecture in the place of
# $(ARCH) (apt-pkg/deb/debmetaindex.cc, constructMetaIndexURI and ArchiveURI; sources.list(5)).
# Its Release names the directory in Suite (ubuntu24/amd64v3), as apt expects of a flat
# repository (metaIndex::CheckDist: else the warning «Conflicting distribution»), and the
# release of the system in Codename (noble).
#
# The layout before 21.12.2026 stays for a while (OLD_LAYOUT=1, by default), for the servers that
# have its line "deb [signed-by=...] https://deb.azsupport.dev noble v3" (deb.azsupport.dev sends to
# deb.azsupport.com):
#
#   dists/<suite>/<v3|v2>/binary-amd64/Packages, Packages.gz, Packages.xz   the same Packages,
#                                                         so the same files: no copy of a package
#   dists/<suite>/Release, InRelease, Release.gpg         Origin, Label, Suite and Codename as before
#                                                         (apt refuses a change of Origin, Label or Codename)
#
# A suite per release of Ubuntu (noble 24.04, jammy 22.04) and of Debian (trixie 13,
# bookworm 12; aZ, 25.11.2026: «на deb можно ещё варианты для дебияна положить вместе с
# вариантами для убунты?»), a level of the processor each (v3: x86-64-v3, AVX2; v2:
# x86-64-v2). The versions before the new ones stay in the site and in Packages, taken from the
# site as it is (an apt that read the index just before a publish still finds its files): its
# Packages of the directory of the system and level, or of the suite of the layout before (the
# first publish of this layout), the file from where that Packages names it, put where this
# layout puts it; older ones go. The packages of each suite are those built on its release
# (their versions end in ~ubuntu24.04, ~debian12...), so their files differ. A suite and level
# that ports has not published yet (no release) and the site has not either is left out, with a
# warning; once on the site, its release missing fails the build. So is a package of a release
# that ports has not published yet (Manticore Search 14 and 32, the job manticore of ubuntu.yml,
# come after FFmpeg): left out until it is in the release, and once on the site, missing there fails.
#
# Environment: APT_SIGNING_KEY (OpenPGP, armoured, without a passphrase; made by aZ, the
# key 066D1CFEC0E3E3FA2CBA4B64261ACA1444125709 "aZ <github@azsupport.com>", since 25.11.2026
# 18:16: «подпись пусть будет не APT , а aZ рекламируя меня»), SITE_URL (the site as it is;
# default https://deb.azsupport.com; apt.yml gives the address of the Pages of the repository),
# OLD_LAYOUT (1: the layout before too; 0: not), FORCE=1 (a new site even when no package
# changed). GITHUB_OUTPUT: changed=yes|no, suites=<suite>/<level>... (those of the site made:
# the check of apt.yml at the address), new=<suite>/<level>/<package>=<version>... (the versions
# built into the site: that check compares what apt takes with them), old_layout=yes|no.
# Exit status: 0 done, 1 failed (nothing to publish then).

set -u
site="${1:?usage: sh tools/build.sh <site directory>}"
live="${SITE_URL:-https://deb.azsupport.com}"
live="${live%/}"
old_layout="${OLD_LAYOUT:-1}"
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
out() { [ -z "${GITHUB_OUTPUT:-}" ] || echo "$1" >> "$GITHUB_OUTPUT"; }
for t in apt-ftparchive gpg gpgv dpkg-deb curl gh sha256sum md5sum sha1sum xz gzip; do
    command -v "$t" > /dev/null 2>&1 || err "no $t"
done
mkdir -p "$site" || exit 1
[ -z "$(ls -A "$site")" ] || err "$site is not empty"
# absolute: the Release of each directory is made in it
site="$(cd "$site" && pwd)" || exit 1
say "the site as it is: $live; the layout before too: $([ "$old_layout" = 1 ] && echo yes || echo no)"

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
# release <directory> <name> <-o option>...: its Release (Origin and Label azsupport, Architectures amd64, and
# the options), InRelease and Release.gpg, both checked with the public key
release() {
    rd="$1"; rn="$2"; shift 2
    (
        cd "$rd" &&
            apt-ftparchive -o APT::FTPArchive::Release::Origin=azsupport -o APT::FTPArchive::Release::Label=azsupport \
                -o APT::FTPArchive::Release::Architectures=amd64 "$@" release . > "$w/Release-$rn" && mv "$w/Release-$rn" Release &&
            gpg --batch --yes --pinentry-mode loopback --passphrase '' --local-user "$fpr" --digest-algo SHA512 --clearsign -o InRelease Release &&
            gpg --batch --yes --pinentry-mode loopback --passphrase '' --local-user "$fpr" --digest-algo SHA512 -abs -o Release.gpg Release &&
            gpgv --quiet --keyring "$site/azsupport.gpg" InRelease 2> /dev/null &&
            gpgv --quiet --keyring "$site/azsupport.gpg" Release.gpg Release 2> /dev/null
    ) || err "$rn: the Release is not made or not signed"
}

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

new=""
old=""
made=""
relayout=""
for sv in $suites; do
    suite="${sv%%:*}"; osv="${sv#*:}"; os="${osv%%:*}"; ver="${osv#*:}"
    # rel: the directory of the system in the site, and in the names of the releases and files (ubuntu24,
    # debian12); sys: the end of the versions (~ubuntu24.04, ~debian12)
    rel="$os${ver%%.*}"; sys="$os$ver"
    case "$os" in ubuntu) label="Ubuntu $ver" ;; *) label="Debian $ver" ;; esac
    comps=""
    for lvl in $levels; do
        # the release: azsupport-<rel>-amd64<lvl> (amd64v3) since 07.12.2026 (aZ: the architecture
        # and its level as one token, as Ubuntu names its variants), its packages
        # <package>-<rel>-amd64<lvl>.deb; until its first publish the release of the old name,
        # azsupport-<rel>-amd64-<lvl>, which stays as it was
        tag="azsupport-$rel-amd64$lvl"; fs="$rel-amd64$lvl"
        # idx: the flat repository of this system and level; od: its Packages in the layout before
        idx="$rel/amd64$lvl"; d="$site/$idx"; od="$site/dists/$suite/$lvl/binary-amd64"
        mkdir -p "$w/$suite-$lvl" || exit 1
        # the site as it is: the Packages of this system and level, or of this suite and level in the
        # layout before (the first publish of this layout); none the first time (HTTP 404 of both). Any
        # other answer fails the run, nothing published: until 21.12.2026 a failed read was taken for no
        # Packages, and the publish of the run 50713393100 (21.12.2026 02:18 UTC) left noble/v3 without
        # its versions before
        if live_packages "$live/$idx/Packages" "$w/$suite-$lvl/Packages.live"; then
            :
        elif [ "$lp" != 404 ]; then
            err "$suite/$lvl: the site answers $live/$idx/Packages with ${lp:-nothing}: nothing published"
        elif live_packages "$live/dists/$suite/$lvl/binary-amd64/Packages" "$w/$suite-$lvl/Packages.live"; then
            say "$suite/$lvl: on the site in the layout before 21.12.2026 only (dists/$suite/$lvl)"
            relayout="$relayout $suite/$lvl"
        elif [ "$lp" != 404 ]; then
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
            # amd64, or all for a package of data alone (listed in the Packages of amd64 as the archives of Debian list theirs)
            pa="$(dpkg-deb -f "$f" Architecture)"
            [ "$(dpkg-deb -f "$f" Package)" = "$p" ] && { [ "$pa" = amd64 ] || [ "$pa" = all ]; } || err "$tag: the file of $p is not $p for amd64 (or all)"
            v="$(dpkg-deb -f "$f" Version)"
            case "$v" in *"~$sys") ;; *) err "$tag: $p $v is not a build for $label (~$sys)" ;; esac
            # the files of both levels side by side in the directory of the system: the level in the name
            path="$rel/${p}_${v}_$pa$lvl.deb"
            cp "$f" "$site/$path" || exit 1
            entry "$site/$path" "$path" >> "$d/Packages"
            new="$new $suite/$lvl/$p=$v"
            # the version before (the highest of the site other than this one), kept: its file from where the
            # Packages of the site names it (in the layout before: pool/<level>/a/<package>/), put where this
            # layout puts it
            awk -v p="$p" -v v="$v" 'BEGIN { RS = ""; FS = "\n" }
                { pk = ""; vv = ""; ar = ""; fn = ""; sh = ""
                  for (i = 1; i <= NF; i++) {
                      if ($i ~ /^Package: /) pk = substr($i, 10)
                      if ($i ~ /^Version: /) vv = substr($i, 10)
                      if ($i ~ /^Architecture: /) ar = substr($i, 15)
                      if ($i ~ /^Filename: /) fn = substr($i, 11)
                      if ($i ~ /^SHA256: /) sh = substr($i, 9) }
                  if (pk == p && vv != v) print vv "\t" fn "\t" sh "\t" ar }' "$w/$suite-$lvl/Packages.live" > "$w/$suite-$lvl/$p.prev"
            pv=""; pf=""; ps=""; pr=""
            while IFS="$(printf '\t')" read -r cv cf cs ca; do
                if [ -z "$pv" ] || dpkg --compare-versions "$cv" gt "$pv"; then pv="$cv"; pf="$cf"; ps="$cs"; pr="$ca"; fi
            done < "$w/$suite-$lvl/$p.prev"
            # every version of the site, for changed below
            for lv in $(awk -v p="$p" 'BEGIN { RS = ""; FS = "\n" } { pk = ""; vv = ""
                for (i = 1; i <= NF; i++) { if ($i ~ /^Package: /) pk = substr($i, 10); if ($i ~ /^Version: /) vv = substr($i, 10) }
                if (pk == p) print vv }' "$w/$suite-$lvl/Packages.live"); do
                old="$old $suite/$lvl/$p=$lv"
            done
            if [ -n "$pv" ] && dpkg --compare-versions "$pv" lt "$v"; then
                pp="$rel/${p}_${pv}_${pr:-$pa}$lvl.deb"
                if curl -fsSL --retry 3 -o "$w/$suite-$lvl/$p.prev.deb" "$live/$pf" &&
                        [ "$(sha256sum < "$w/$suite-$lvl/$p.prev.deb" | cut -d ' ' -f 1)" = "$ps" ] &&
                        cp "$w/$suite-$lvl/$p.prev.deb" "$site/$pp"; then
                    entry "$site/$pp" "$pp" >> "$d/Packages"
                    say "$suite/$lvl: $p $pv kept next to $v"
                else
                    echo "::warning title=apt::$suite/$lvl: $p $pv of the site not kept (it does not download or match)"
                fi
            fi
        done
        gzip -9nk "$d/Packages" && xz -9k "$d/Packages" || exit 1
        say "$suite/$lvl: $(grep -c '^Package: ' "$d/Packages") packages ($idx)"
        release "$d" "$rel-$lvl" -o "APT::FTPArchive::Release::Suite=$idx" -o "APT::FTPArchive::Release::Codename=$suite" \
            -o "APT::FTPArchive::Release::Version=$ver" \
            -o "APT::FTPArchive::Release::Description=FFmpeg, ImageMagick 7 and Manticore Search of azsupport for $label, x86-64-$lvl"
        # the layout before: the same Packages
        if [ "$old_layout" = 1 ]; then
            mkdir -p "$od" && cp "$d/Packages" "$d/Packages.gz" "$d/Packages.xz" "$od/" || exit 1
        fi
        comps="$comps $lvl"
        made="$made $suite/$lvl"
    done
    [ -n "$comps" ] || { say "$suite: left out ($label: nothing published yet)"; continue; }
    [ "$old_layout" = 1 ] || continue
    release "$site/dists/$suite" "$suite" -o "APT::FTPArchive::Release::Suite=$suite" -o "APT::FTPArchive::Release::Codename=$suite" \
        -o "APT::FTPArchive::Release::Version=$ver" -o "APT::FTPArchive::Release::Components=${comps# }" \
        -o "APT::FTPArchive::Release::Description=FFmpeg, ImageMagick 7 and Manticore Search of azsupport for $label (v3: x86-64-v3, v2: x86-64-v2)"
done

[ -n "$made" ] || err "nothing published in azsupport/ports: no suite"
# apt reads each system and level of the new site (file:), by the line of this layout and by the line of the
# layout before, and takes the new versions
for sv in $suites; do
    suite="${sv%%:*}"; osv="${sv#*:}"; os="${osv%%:*}"; ver="${osv#*:}"; rel="$os${ver%%.*}"
    for lvl in $levels; do
        case " $made " in *" $suite/$lvl "*) ;; *) continue ;; esac
        for k in flat old; do
            [ "$k" = flat ] || [ "$old_layout" = 1 ] || continue
            q="$w/apt-$suite-$lvl-$k"
            mkdir -p "$q/lists/partial" "$q/archives/partial" "$q/etc" || exit 1
            if [ "$k" = flat ]; then
                echo "deb [signed-by=$site/azsupport.gpg] file:$site $rel/\$(ARCH)$lvl/" > "$q/etc/sources.list"
            else
                echo "deb [signed-by=$site/azsupport.gpg] file:$site $suite $lvl" > "$q/etc/sources.list"
            fi
            a() {
                sb=""; [ "$(id -u)" != 0 ] || sb="-o APT::Sandbox::User=root"
                # shellcheck disable=SC2086
                "$@" -q $sb -o Dir::State::Lists="$q/lists" -o Dir::Cache="$q" -o Dir::Cache::archives="$q/archives" \
                    -o Dir::Etc::SourceList="$q/etc/sources.list" -o Dir::Etc::SourceParts=/nonexistent -o Debug::NoLocking=1
            }
            a apt-get update > "$q.log" 2>&1 && ! grep -q -E '^(E|W):' "$q.log" ||
                err "$suite/$lvl, the line «$(cut -d ' ' -f 3- "$q/etc/sources.list")»: apt does not take the site: $(grep -E '^(E|W):' "$q.log" | head -n 2 | tr '\n' ' ')"
            # the packages built into this suite and level
            for p in $(printf '%s\n' $new | sed -n "s|^$suite/$lvl/\([^=]*\)=.*|\1|p"); do
                want="$(printf '%s\n' $new | sed -n "s|^$suite/$lvl/$p=||p")"
                got="$(a apt-cache policy "$p" 2>/dev/null | sed -n 's/^ *Candidate: //p')"
                [ "$got" = "$want" ] || err "$suite/$lvl, the line «$(cut -d ' ' -f 3- "$q/etc/sources.list")»: apt takes $p ${got:-none}, not $want"
            done
        done
    done
done
say "apt takes every system and level (file:), by the line of this layout$([ "$old_layout" = 1 ] && echo ' and by that of the layout before'):$made"
out "suites=${made# }"
out "new=${new# }"
out "old_layout=$([ "$old_layout" = 1 ] && echo yes || echo no)"

# the pages for people: README.md as index.html and README.ru.md as ru/index.html, drawn by
# the markdown API of GitHub in its mode markdown, as it draws a README (the mode gfm of the
# comments makes every line break of the text a <br>: 04.12.2026; GH_TOKEN of the run),
# with the copyright of aZsupport.com (aZ, 04.12.2026: «копирайт ссылкой https://azsupport.com
# везде, в каждом документе»), the key and the builds of this site. A README that cannot be
# drawn leaves a short page with a link to it: the repository itself never waits on a page.
built="$(date -u '+%Y-%m-%d %H:%M UTC')"
vers="$(printf ' %s' $new | sed 's/ \([^ ]*\)/<br><code>\1<\/code>/g')"
page() {
    # page <README> <output> <lang>
    md="$1" html="$2" lang="$3"
    if [ "$lang" = ru ]; then
        foot="© <a href=\"https://azsupport.com\">aZsupport.com</a> — аренда, настройка и администрирование выделенных веб-серверов на FreeBSD и Linux с 2004 года."
        keyl="Ключ: <code>$fpr</code> ($uid). Собрано $built:"
        miss="README не отрисован: <a href=\"https://github.com/azsupport/deb/blob/main/README.ru.md\">README.ru.md</a>."
    else
        foot="© <a href=\"https://azsupport.com\">aZsupport.com</a>: lease, setup and administration of FreeBSD and Linux dedicated web servers since 2004."
        keyl="The key: <code>$fpr</code> ($uid). Built $built:"
        miss="The README is not drawn: <a href=\"https://github.com/azsupport/deb/blob/main/README.md\">README.md</a>."
    fi
    mkdir -p "$(dirname "$html")" || return 1
    if ! gh api -X POST markdown -F "text=@$md" -f mode=markdown -f context=azsupport/deb > "$w/body.html" 2> "$w/body.err" ||
            ! grep -q '<h1' "$w/body.html"; then
        echo "::warning title=apt::$md not drawn: $(head -c 200 "$w/body.err")"
        printf '<h1>deb.azsupport.com</h1>\n<p>%s</p>\n' "$miss" > "$w/body.html"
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
<html lang="$lang"><head><meta charset="utf-8"><title>deb.azsupport.com</title>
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

# changed: a version built now that the site has not, or a system and level the site has in the layout before only
miss=""
for x in $new; do
    case " $old " in *" $x "*) ;; *) miss="$miss $x" ;; esac
done
if [ -n "$miss" ] || [ -n "$relayout" ] || [ -n "${FORCE:-}" ]; then
    out changed=yes
    say "changed:${miss}${relayout:+ (the layout of 21.12.2026:$relayout)}${FORCE:+ (FORCE)}"
else
    out changed=no
    say "nothing changed: the site has$new"
fi
