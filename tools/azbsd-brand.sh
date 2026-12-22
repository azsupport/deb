#!/bin/sh
# azbsd-brand.sh - a value or a form of azbsd-brand.mk (the file next to this script) for sh, the
# workflows and the scripts of the builds, with nothing but awk of the base system (FreeBSD, Ubuntu,
# Debian):
#   sh azbsd-brand.sh <AZBSD|DEB> <NAME> [<SRC>]
# NAME: a value of the product without its prefix (NAME HOME TXT MD HTML SHORT EMAIL WWW, AZBSD
# BUILD_HOST), a form CR_* with {TXT} {MD} {HTML} {SHORT} of the product, {LICENSE} and {SRC} (the
# third argument: the source of a file, the program of a configuration file), or any line of the
# file by its full name (ABOUT_AZSUPPORT_RU, COMMIT_EMAIL). Prints the value and a newline. An
# unknown name, a product other than AZBSD or DEB, a form with {SRC} without the source: the
# reason on stderr, exit 1. AZBSD_BRAND_FILE: another file than the one next to this script.
# Copyright (c) aZBSD.com (https://azbsd.com), aZsupport.com (https://azsupport.com). BSD-2-Clause.

f="${AZBSD_BRAND_FILE:-$(dirname "$0")/azbsd-brand.mk}"
if [ $# -lt 2 ] || [ $# -gt 3 ]; then
    echo "usage: sh azbsd-brand.sh AZBSD|DEB NAME [SRC]" >&2
    exit 1
fi
case "$1" in
    AZBSD | DEB) ;;
    *) echo "azbsd-brand.sh: the product $1 is neither AZBSD nor DEB" >&2; exit 1 ;;
esac
[ -r "$f" ] || { echo "azbsd-brand.sh: no $f" >&2; exit 1; }
awk -v set="$1" -v name="$2" -v src="${3-}" -v have_src="$#" '
function rep(s, k, v,   i, out) {
    out = ""
    while ((i = index(s, "{" k "}")) > 0) { out = out substr(s, 1, i - 1) v; s = substr(s, i + length(k) + 2) }
    return out s
}
/^[A-Z][A-Z0-9_]*=/ {
    k = $0; sub(/=.*/, "", k)
    v = $0; sub(/^[^=]*=[ \t]*/, "", v)
    val[k] = v
}
END {
    if ((set "_" name) in val) r = val[set "_" name]
    else if (name in val) r = val[name]
    else { print "azbsd-brand.sh: no " name " of " set " in the file" > "/dev/stderr"; exit 1 }
    if (index(r, "{SRC}") > 0 && have_src < 3) { print "azbsd-brand.sh: " name " needs the source (the third argument)" > "/dev/stderr"; exit 1 }
    r = rep(r, "TXT", val[set "_TXT"]); r = rep(r, "MD", val[set "_MD"]); r = rep(r, "HTML", val[set "_HTML"])
    r = rep(r, "SHORT", val[set "_SHORT"]); r = rep(r, "LICENSE", val["CR_LICENSE"]); r = rep(r, "SRC", src)
    print r
}' "$f"
