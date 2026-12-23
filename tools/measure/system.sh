#!/bin/sh
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
# system.sh <facts|speed|encode> <inputs> <results> - the measurements on one system: Ubuntu 24.04 or 22.04, Debian 13 or 12,
# as root in a clean container of it, with every update of its archive (docker run --rm -v ... ubuntu:24.04 sh
# tools/measure/system.sh facts /in /out). Our packages come from https://deb.azsupport.com by the lines of the README, those
# of the distribution from its archive, with what apt installs beside them by default.
#
#   facts   install.tsv  what apt installs for each package on the clean system: how many packages, bytes to download, KB on
#                        the disk (with the packages it recommends, and without them)
#           packages.tsv every package installed for the two sides: version, source package, KB
#           versions.tsv the version of each program, the day of its changelog and the part of the archive it is in
#           loads.tsv, elf.tsv, calls.tsv (elf.py), lists.tsv (what the programs say they read, write and speak),
#           policy-*.txt (the policy of ImageMagick), uploads.tsv (uploads.py), playback.tsv (playback.py)
#           manticore-*.tsv (manticore.py, manticore-service.sh): the packages of Manticore Software and ours
#   speed   speed.tsv (speed.py)
#   encode  the encoded files and their lists (encode.py)
#   each    system.tsv: the system, its kernel, processor, memory, the versions of the programs
set -u
part="${1:?usage: sh system.sh <facts|speed|encode> <inputs> <results>}"
in="${2:?usage: sh system.sh <facts|speed|encode> <inputs> <results>}"
out="${3:?usage: sh system.sh <facts|speed|encode> <inputs> <results>}"
here="$(cd "$(dirname "$0")" && pwd)"
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$out" || exit 1
say() { printf '[%s] %s\n' "$(date -u '+%H:%M:%S')" "$*"; }
die() { say "FAIL $*"; exit 1; }
# quiet <command>: its output only when it fails
quiet() { "$@" > /tmp/quiet.log 2>&1 || { tail -n 30 /tmp/quiet.log; die "$*"; }; }

. /etc/os-release
say "$PRETTY_NAME, $part"
quiet apt-get update -q
quiet apt-get -y -q dist-upgrade
quiet apt-get install -y -q --no-install-recommends ca-certificates curl
install -d -m 0755 /etc/apt/keyrings
curl -fsSL --retry 5 -o /etc/apt/keyrings/azsupport.gpg https://deb.azsupport.com/azsupport.gpg || die "the key of deb.azsupport.com"
level=v3
grep -q -w avx2 /proc/cpuinfo || level=v2
echo "deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.com $ID${VERSION_ID%%.*}/\$(ARCH)$level/" > /etc/apt/sources.list.d/azsupport.list
quiet apt-get update -q

# plan <side> <what> <yes|no: the recommended packages> <package>...: what apt would install now
plan() {
    side="$1" what="$2" rec="$3"
    shift 3
    opt=""
    [ "$rec" = yes ] || opt=--no-install-recommends
    # shellcheck disable=SC2086
    apt-get install -y -q $opt --print-uris "$@" 2> /dev/null | grep "^'" > /tmp/uris || die "apt has no $*"
    n="$(wc -l < /tmp/uris | tr -d ' ')"
    bytes="$(awk '{ s += $3 } END { printf "%d", s }' /tmp/uris)"
    kb="$(awk '{ f = $2; sub(/\.deb$/, "", f); split(f, p, "_"); gsub(/%3a/, ":", p[2]); print p[1] "=" p[2] }' /tmp/uris |
        xargs apt-cache show 2> /dev/null | awk '/^Installed-Size: / { s += $2 } END { printf "%d", s }')"
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$side" "$what" "$rec" "$n" "$bytes" "$kb" "$*" >> "$out/install.tsv"
    say "$side $what (recommended: $rec): $n packages, $bytes bytes, $kb KB"
}
if [ "$part" = facts ]; then
    printf 'side\twhat\trecommended\tpackages\tdownload_bytes\tinstalled_kb\tcommand\n' > "$out/install.tsv"
    for r in yes no; do
        plan distribution ffmpeg "$r" ffmpeg
        plan distribution imagemagick "$r" imagemagick
        plan distribution both "$r" ffmpeg imagemagick
        plan azsupport ffmpeg "$r" azsupport-ffmpeg
        plan azsupport imagemagick "$r" azsupport-imagemagick7
        plan azsupport both "$r" azsupport-ffmpeg azsupport-imagemagick7
    done
fi

# the packages of the two sides, and which each of them brought
dpkg-query -W -f '${Package}\n' | sort > /tmp/base
quiet apt-get install -y -q ffmpeg imagemagick
dpkg-query -W -f '${Package}\n' | sort > /tmp/dist
quiet apt-get install -y -q azsupport-ffmpeg azsupport-imagemagick7
dpkg-query -W -f '${Package}\n' | sort > /tmp/ours
{
    printf 'side\tpackage\tversion\tsource\tsource_version\tinstalled_kb\n'
    comm -13 /tmp/base /tmp/dist | xargs dpkg-query -W -f 'distribution\t${Package}\t${Version}\t${source:Package}\t${source:Version}\t${Installed-Size}\n'
    comm -13 /tmp/dist /tmp/ours | xargs dpkg-query -W -f 'azsupport\t${Package}\t${Version}\t${source:Package}\t${source:Version}\t${Installed-Size}\n'
} > "$out/packages.tsv"
# the tools of the measurements, after the lists above
quiet apt-get install -y -q --no-install-recommends python3 binutils time

im=/usr/bin/convert
[ -x /usr/bin/magick ] && im=/usr/bin/magick
{
    printf 'key\tvalue\n'
    printf 'system\t%s\n' "$PRETTY_NAME"
    printf 'id\t%s%s\n' "$ID" "$VERSION_ID"
    printf 'image\t%s\n' "${IMAGE:-}"
    printf 'measured\t%s\n' "$(date -u '+%Y-%m-%d %H:%M UTC')"
    printf 'run\t%s\n' "${RUN_URL:-}"
    printf 'kernel\t%s\n' "$(uname -r)"
    printf 'processor\t%s\n' "$(sed -n 's/^model name[[:space:]]*: //p' /proc/cpuinfo | head -n 1)"
    printf 'threads\t%s\n' "$(nproc)"
    printf 'memory_kb\t%s\n' "$(awk '/^MemTotal:/ { print $2 }' /proc/meminfo)"
    printf 'level\t%s\n' "$level"
    printf 'ffmpeg distribution\t%s\n' "$(/usr/bin/ffmpeg -hide_banner -version | head -n 1)"
    printf 'ffmpeg azsupport\t%s\n' "$(/usr/local/bin/ffmpeg -hide_banner -version | head -n 1)"
    printf 'imagemagick distribution\t%s\n' "$($im -version | head -n 1)"
    printf 'imagemagick azsupport\t%s\n' "$(/usr/local/bin/magick -version | head -n 1)"
    for p in ffmpeg imagemagick libheif1 libx264-163 libx264-164 libx264-165 libsvtav1enc1 libsvtav1enc1d1 libsvtav1enc2 libaom3 libwebp7 libjpeg62-turbo libjpeg-turbo8 azsupport-ffmpeg azsupport-imagemagick7; do
        v="$(dpkg-query -W -f '${Version}' "$p" 2> /dev/null)" && [ -n "$v" ] && printf 'package %s\t%s\n' "$p" "$v"
    done
} > "$out/system.tsv"
cat "$out/system.tsv"

case "$part" in
facts)
    python3 -I "$here/elf.py" "$out/loads.tsv" "$out/elf.tsv" "$out/calls.tsv" || die elf.py
    # the version of each program: the day of its newest changelog entry, and where the archive has it (the suite alone: no
    # update since the release; -updates, -security: with one)
    {
        printf 'side\tpackage\tversion\tday\tarchive\n'
        for p in ffmpeg imagemagick azsupport-ffmpeg azsupport-imagemagick7; do
            v="$(dpkg-query -W -f '${Version}' "$p")"
            d="$(apt-get -q changelog "$p" 2> /dev/null | sed -n '/^ -- /{s/^ -- .*>  *//p;q;}')"
            [ -z "$d" ] || d="$(date -u -d "$d" '+%Y-%m-%d')"
            # ours have the day in the version: 9.1-2612201754~ubuntu24.04
            [ -n "$d" ] || d="$(printf '%s' "$v" | sed -n 's/^.*-\([0-9][0-9]\)\([0-9][0-9]\)\([0-9][0-9]\)[0-9]\{4\}~.*$/20\1-\2-\3/p')"
            a="$(apt-cache madison "$p" | awk -F '|' -v v="$v" '{ gsub(/ /, "", $2); if ($2 == v) { split($3, x, " "); print x[2] } }' | sort -u | tr '\n' ' ' | sed 's/ $//')"
            s=distribution; case "$p" in azsupport-*) s=azsupport ;; esac
            printf '%s\t%s\t%s\t%s\t%s\n' "$s" "$p" "$v" "$d" "$a"
        done
    } > "$out/versions.tsv"
    cat "$out/versions.tsv"
    # what the programs say of themselves: a line for each format, protocol and codec
    {
        printf 'side\tprogram\tkind\tname\tdetail\n'
        for side in distribution azsupport; do
            ff=/usr/bin/ffmpeg; m="$im"
            [ "$side" = distribution ] || { ff=/usr/local/bin/ffmpeg; m=/usr/local/bin/magick; }
            for k in demuxers muxers; do "$ff" -hide_banner -$k 2> /dev/null | awk -v s="$side" -v k="$k" '$1 ~ /^[DE]+d?$/ && NF > 2 && $2 != "=" { if ($2 == "d") { $2 = $3; $3 = "" } n = $2; $1 = $2 = ""; sub(/^ +/, ""); print s "\tffmpeg\t" k "\t" n "\t" $0 }'; done
            for k in decoders encoders; do "$ff" -hide_banner -$k 2> /dev/null | awk -v s="$side" -v k="$k" '$1 ~ /^[VAS][.FSXBD]+$/ && $2 != "=" { n = $2; $1 = $2 = ""; sub(/^ +/, ""); print s "\tffmpeg\t" k "\t" n "\t" $0 }'; done
            "$ff" -hide_banner -filters 2> /dev/null | awk -v s="$side" '$3 ~ /->/ { n = $2; print s "\tffmpeg\tfilters\t" n "\t" $3 }'
            "$ff" -hide_banner -bsfs 2> /dev/null | awk -v s="$side" 'NR > 1 && NF == 1 { print s "\tffmpeg\tbsfs\t" $1 "\t" }'
            "$ff" -hide_banner -protocols 2> /dev/null | awk -v s="$side" '/^Input:/ { d = "input"; next } /^Output:/ { d = "output"; next } d != "" && NF == 1 { print s "\tffmpeg\tprotocols-" d "\t" $1 "\t" }'
            "$m" -list format 2> /dev/null | awk -v s="$side" '{ for (i = 2; i <= 3; i++) if ($i ~ /^[r-][w-][+-]$/) { n = $1; sub(/\*$/, "", n); print s "\timagemagick\tformats\t" n "\t" $i; break } }'
        done
    } > "$out/lists.tsv"
    "$im" -list policy > "$out/policy-distribution.txt" 2>&1
    /usr/local/bin/magick -list policy > "$out/policy-azsupport.txt" 2>&1
    cut -f 1-3 "$out/lists.tsv" | sort | uniq -c
    python3 "$here/uploads.py" "$out/uploads.tsv" || say "FAIL uploads.py"
    python3 "$here/playback.py" "$out/playback.tsv" || say "FAIL playback.py"
    python3 -I "$here/manticore.py" "$out" || say "FAIL manticore.py"
    sh "$here/manticore-service.sh" "$out/manticore-service.tsv" || say "FAIL manticore-service.sh"
    ;;
speed)
    python3 "$here/speed.py" "$in" "$out/speed.tsv" || die speed.py
    # ImageMagick of Ubuntu 24.04 opens no HEIC as apt installs it, and does with one more package: with it too
    if awk -F '\t' '$1 == "heic-jpeg-1280" && $2 == "distribution" && $4 == "" { f = 1 } END { exit !f }' "$out/speed.tsv" &&
            apt-get install -y -q --no-install-recommends libheif-plugin-libde265 > /tmp/quiet.log 2>&1; then
        python3 "$here/speed.py" "$in" /tmp/heic.tsv heic-jpeg-1280 || die "speed.py, HEIC"
        sed -n 's/^heic-jpeg-1280\t/heic-jpeg-1280-plugin\t/p' /tmp/heic.tsv >> "$out/speed.tsv"
    fi
    ;;
encode)
    python3 "$here/encode.py" "$in" "$out" || die encode.py
    ;;
*) die "no part $part" ;;
esac
say "$part done"
