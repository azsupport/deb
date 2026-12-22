#!/bin/sh
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
# image.sh <image.tsv> - the image of Manticore Software on Docker Hub, manticoresearch/manticore:latest: its day, its size,
# the system and the package inside, and what readelf says of its searchd. On a machine with docker and binutils.
set -u
out="${1:?usage: sh image.sh <image.tsv>}"
i=manticoresearch/manticore:latest
docker pull -q "$i" > /dev/null || { echo "no $i"; exit 1; }
{
    printf 'key\tvalue\n'
    printf 'image\t%s\n' "$(docker image inspect "$i" --format '{{index .RepoDigests 0}}')"
    printf 'created\t%s\n' "$(docker image inspect "$i" --format '{{.Created}}' | cut -c 1-10)"
    printf 'bytes\t%s\n' "$(docker image inspect "$i" --format '{{.Size}}')"
    docker run --rm --entrypoint sh "$i" -c '. /etc/os-release; printf "system\t%s\n" "$PRETTY_NAME"; dpkg-query -W -f "package\t\${Package} \${Version}\n" manticore'
    c="$(docker create "$i")" && d="$(mktemp -d)" && docker cp "$c:/usr/bin/searchd" "$d/searchd" > /dev/null 2>&1 && docker rm "$c" > /dev/null
    printf 'searchd full RELRO\t%s\n' "$(readelf -dW "$d/searchd" | grep -q -E '\(BIND_NOW\)|FLAGS.*NOW' && echo yes || echo no)"
    printf 'searchd stack protector\t%s\n' "$(readelf --dyn-syms -W "$d/searchd" | grep -q '__stack_chk_fail' && echo yes || echo no)"
    printf 'searchd OpenSSL inside\t%s\n' "$(strings -a "$d/searchd" | grep -o -m 1 -E 'OpenSSL [0-9]+\.[0-9]+\.[0-9]+ +[0-9]+ [A-Z][a-z]+ [0-9]{4}')"
} > "$out"
cat "$out"
