#!/bin/sh
# tools/check-local.sh <site> - a check of the site tools/build.sh made, before anything is published
# (apt.yml with the input local: the check of a branch), and of the move of its address, with nothing but
# names of this run: nginx in one container serves the site as https://deb.azsupport.dev, as GitHub Pages
# does today; in another as https://deb.azsupport.com and http://deb.azsupport.com, and sends
# https://deb.azsupport.dev and http://deb.azsupport.dev there with a 301 (a test CA of this run). In
# containers of Ubuntu 24.04 and 22.04 and Debian 13 and 12, for each level, apt:
#
#   new     a clean system: the line of a directory, "deb [signed-by=...] https://deb.azsupport.com
#           <system>/$(ARCH)<level>/"; apt-get update without a warning or an error, install
#           azsupport-ffmpeg and azsupport-imagemagick7 (their dependencies from the archive of the system),
#           the versions built into the site, ffmpeg -version and magick -version run;
#   old     a server of today and the day of the move as it sees it: the line of a suite, "deb [signed-by=...]
#           https://deb.azsupport.dev <suite> <level>", the name being the site itself: update and install as
#           above; then the name sends to deb.azsupport.com: update without a warning, the same candidates, a
#           reinstall through the 301; then the line of the directory in the place of the old one: update
#           without a warning (no change of Origin, Label or Codename asked), the same versions, nothing of
#           ours to upgrade, a reinstall by the new line; then, each with update without a warning and the
#           candidates built: the line of the directory through the 301 (a package downloaded), the line of the
#           suite at https://deb.azsupport.com and at http://deb.azsupport.dev (301 to https);
#   readme  a clean system: the commands of README.md as they stand there (sudo: a stand-in, for v2 the level
#           changed as the text says); then, when README.md has them, the commands for a server with the line of
#           before, twice: the same level, the same versions.
#
# Environment: NEW (tools/build.sh: <suite>/<level>/<package>=<version>...), SUITES (<suite>/<level>...
# made), OLD_LAYOUT (yes: the lines of the suites too). Needs docker and openssl. Output: a line OK or FAIL
# per system, level and part, and "check-local: N ok, M failed"; exit status 0 when all passed.
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.

set -u
site="${1:?usage: sh tools/check-local.sh <site directory>}"
site="$(cd "$site" && pwd)" || exit 1
: "${NEW:?NEW: the versions tools/build.sh put into the site}"
: "${SUITES:?SUITES: the suites and levels tools/build.sh made}"
old_layout="${OLD_LAYOUT:-yes}"
T="$(mktemp -d "${RUNNER_TEMP:-/tmp}/check-local.XXXXXX")" || exit 1
net="check-local-$$"
ok=0; bad=0
say() { printf '[check-local %s] %s\n' "$(date -u '+%H:%M:%S')" "$*"; }
for t in docker openssl; do command -v "$t" > /dev/null 2>&1 || { echo "::error title=check-local::no $t"; exit 1; }; done

# the test CA and the certificate of both names
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -days 2 -subj /CN=check-local-ca \
    -addext basicConstraints=critical,CA:TRUE -addext keyUsage=critical,keyCertSign,cRLSign \
    -keyout "$T/ca.key" -out "$T/ca.pem" > /dev/null 2>&1 &&
    openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -subj /CN=deb.azsupport.com \
        -keyout "$T/srv.key" -out "$T/srv.csr" > /dev/null 2>&1 &&
    printf '%s\n' 'subjectAltName=DNS:deb.azsupport.com,DNS:deb.azsupport.dev' 'extendedKeyUsage=serverAuth' > "$T/srv.ext" &&
    openssl x509 -req -in "$T/srv.csr" -CA "$T/ca.pem" -CAkey "$T/ca.key" -CAcreateserial -days 2 -extfile "$T/srv.ext" \
        -out "$T/srv.pem" > /dev/null 2>&1 || { echo "::error title=check-local::the test certificate not made"; exit 1; }
chmod 644 "$T/srv.key"

mkdir -p "$T/conf" "$T/conf-now" || exit 1
# today: the name of before is the site itself
cat > "$T/conf-now/default.conf" << 'EOF'
server {
    listen 443 ssl;
    http2 on;
    server_name deb.azsupport.dev;
    ssl_certificate /tls/srv.pem;
    ssl_certificate_key /tls/srv.key;
    root /site;
}
EOF
cat > "$T/conf/default.conf" << 'EOF'
server {
    listen 80;
    server_name deb.azsupport.com;
    root /site;
}
server {
    listen 443 ssl;
    http2 on;
    server_name deb.azsupport.com;
    ssl_certificate /tls/srv.pem;
    ssl_certificate_key /tls/srv.key;
    root /site;
}
server {
    listen 80;
    server_name deb.azsupport.dev;
    return 301 https://deb.azsupport.com$request_uri;
}
server {
    listen 443 ssl;
    http2 on;
    server_name deb.azsupport.dev;
    ssl_certificate /tls/srv.pem;
    ssl_certificate_key /tls/srv.key;
    return 301 https://deb.azsupport.com$request_uri;
}
EOF

docker network create "$net" > /dev/null || exit 1
# also on 127.0.0.1 of the runner (8443, 8080), for curl here
web="$(docker run -d --rm --network "$net" --network-alias deb.azsupport.com --network-alias deb.azsupport.dev \
    -p 127.0.0.1:8443:443 -p 127.0.0.1:8080:80 \
    -v "$site:/site:ro" -v "$T/conf:/etc/nginx/conf.d:ro" -v "$T:/tls:ro" nginx:mainline-alpine)" || exit 1
now="$(docker run -d --rm --network "$net" -v "$site:/site:ro" -v "$T/conf-now:/etc/nginx/conf.d:ro" -v "$T:/tls:ro" nginx:mainline-alpine)" || exit 1
trap 'docker rm -f "$web" "$now" > /dev/null 2>&1; docker network rm "$net" > /dev/null 2>&1' EXIT
nowip="$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$now")"
[ -n "$nowip" ] || { echo "::error title=check-local::no address of the site of today"; exit 1; }
# c <name> <port> <path>: the code and the redirect of nginx for the name
c() {
    case "$2" in 8443) u="https://$1:8443$3" ;; *) u="http://$1:8080$3" ;; esac
    curl -sS --resolve "$1:$2:127.0.0.1" --cacert "$T/ca.pem" -o /dev/null -w '%{http_code} %{redirect_url}' "$u" 2>&1
}
i=0
until [ "$(c deb.azsupport.com 8443 /azsupport.gpg)" = "200 " ]; do
    i=$((i + 1)); [ $i -lt 30 ] || { echo "::error title=check-local::nginx does not serve the site: $(docker logs "$web" 2>&1 | tail -n 3 | tr '\n' ' ')"; exit 1; }
    sleep 1
done
for x in deb.azsupport.com:8443 deb.azsupport.dev:8443 deb.azsupport.dev:8080; do
    say "nginx: ${x%:*} ($([ "${x#*:}" = 8443 ] && echo https || echo http)) /dists/noble/InRelease: $(c "${x%:*}" "${x#*:}" /dists/noble/InRelease)"
done

# the commands of README.md: block <words of its first line>, the block of code it begins
block() { awk -v w="$1" '/^```/ { if (p) exit; c = !c; n = 0; next } c { n++; if (n == 1 && index($0, w)) p = 1; if (p) print }' README.md; }
block 'install -d -m 0755 /etc/apt/keyrings' > "$T/readme-install.sh"
block 'l="$(sed' > "$T/readme-move.sh"
[ -s "$T/readme-install.sh" ] || { echo "::error title=check-local::README.md: no commands of the installation"; exit 1; }

# the script in the containers: in.sh <part> <suite> <system dir> <level> <ffmpeg version> <imagemagick7 version> <the address
# of the site of today>
cat > "$T/in.sh" << 'EOF'
#!/bin/sh
part="$1"; suite="$2"; rel="$3"; lvl="$4"; wf="$5"; wi="$6"; nowip="$7"
k=/etc/apt/keyrings/azsupport.gpg
L=/etc/apt/sources.list.d/azsupport.list
O="-q -o Acquire::https::CaInfo=/t/ca.pem -o Acquire::Retries=3"
r=0
say() { echo "  $*"; }
bad() { echo "  FAIL: $*"; r=1; }
upd() {
    # upd <what>: apt-get update; a W: or E: line fails
    apt-get $O update > /tmp/upd.log 2>&1 || { bad "$1: apt-get update exit $?: $(grep -E '^(E|W):' /tmp/upd.log | head -n 2 | tr '\n' ' ')"; return 1; }
    if grep -q -E '^(E|W):' /tmp/upd.log; then
        bad "$1: $(grep -E '^(E|W):' /tmp/upd.log | head -n 3 | tr '\n' ' ')"; return 1
    fi
    say "$1: apt-get update ok$(grep -E '^N:' /tmp/upd.log | head -n 2 | sed 's/^/; /' | tr '\n' ' ')"
}
cand() {
    # cand <what>: the candidates are the versions built
    for pv in "azsupport-ffmpeg=$wf" "azsupport-imagemagick7=$wi"; do
        p="${pv%%=*}"; v="${pv#*=}"
        c="$(apt-cache policy "$p" | sed -n 's/^ *Candidate: //p')"
        [ "$c" = "$v" ] || { bad "$1: the candidate of $p is ${c:-none}, not $v"; return 1; }
    done
    say "$1: candidates $wf, $wi"
}
inst() {
    # inst <what> [--reinstall]: install both, the versions built, the programs run
    DEBIAN_FRONTEND=noninteractive apt-get $O install -y $2 azsupport-ffmpeg azsupport-imagemagick7 > /tmp/inst.log 2>&1 ||
        { bad "$1: apt-get install: $(grep -E '^(E|W):' /tmp/inst.log | head -n 2 | tr '\n' ' ')"; tail -n 5 /tmp/inst.log; return 1; }
    f="$(dpkg-query -W -f '${Version}' azsupport-ffmpeg)"; m="$(dpkg-query -W -f '${Version}' azsupport-imagemagick7)"
    [ "$f" = "$wf" ] && [ "$m" = "$wi" ] || { bad "$1: installed $f, $m; built $wf, $wi"; return 1; }
    a="$(/usr/local/bin/ffmpeg -hide_banner -version 2>&1 | head -n 1)"; b="$(/usr/local/bin/magick -version 2>&1 | head -n 1)"
    case "$a" in "ffmpeg version"*) ;; *) bad "$1: ffmpeg -version: $a"; return 1 ;; esac
    case "$b" in "Version: ImageMagick"*) ;; *) bad "$1: magick -version: $b"; return 1 ;; esac
    say "$1: installed $f and $m; $a; $b"
}
apt-get -q update > /tmp/sys.log 2>&1 || { echo "  FAIL: the archive of the system: $(tail -n 2 /tmp/sys.log | tr '\n' ' ')"; exit 1; }
if [ "$part" != readme ]; then mkdir -p /etc/apt/keyrings && cp /t/azsupport.gpg "$k" && chmod 644 "$k"; fi
new="deb [signed-by=$k] https://deb.azsupport.com $rel/\$(ARCH)$lvl/"
case "$part" in
new)
    printf '%s\n' "$new" > "$L"
    upd "the line of the directory" && cand "the line of the directory" && inst "the line of the directory"
    ;;
old)
    printf '%s\n' "deb [signed-by=$k] https://deb.azsupport.dev $suite $lvl" > "$L"
    echo "$nowip deb.azsupport.dev" >> /etc/hosts
    upd "today: the line of the suite" && cand "today: the line of the suite" && inst "today: the line of the suite" &&
    {
        # /etc/hosts of a container is mounted: written, not replaced
        grep -v 'deb\.azsupport\.dev' /etc/hosts > /tmp/hosts; cat /tmp/hosts > /etc/hosts
        upd "the day of the move: the same line, the name sends to deb.azsupport.com" && cand "the day of the move" &&
            { u="$(apt-get -s upgrade 2>&1 | grep -c '^Inst azsupport-')"; [ "$u" = 0 ] || bad "the day of the move: $u packages azsupport-* to upgrade"; }
        inst "the day of the move: a reinstall through the 301" --reinstall
        printf '%s\n' "$new" > "$L"
        upd "the line of the directory in its place" && cand "the line of the directory in its place" &&
            { u="$(apt-get -s upgrade 2>&1 | grep -c '^Inst azsupport-')"
              [ "$u" = 0 ] && say "no package azsupport-* to upgrade (the system: $(apt-get -s upgrade 2>&1 | grep -E '^[0-9]+ upgraded'))" ||
                  bad "$u packages azsupport-* to upgrade: $(apt-get -s upgrade 2>&1 | grep '^Inst azsupport-' | head -n 2 | tr '\n' ' ')"; }
        inst "a reinstall by the line of the directory" --reinstall
        printf '%s\n' "deb [signed-by=$k] https://deb.azsupport.dev $rel/\$(ARCH)$lvl/" > "$L"
        upd "the line of the directory through the 301" && cand "the line of the directory through the 301" &&
            { cd /tmp && apt-get $O download azsupport-imagemagick7 > /tmp/dl.log 2>&1 && ls /tmp/azsupport-imagemagick7_*.deb > /dev/null 2>&1 &&
                say "the line of the directory through the 301: azsupport-imagemagick7 downloaded" ||
                bad "the line of the directory through the 301: no download: $(grep -E '^(E|W):' /tmp/dl.log | head -n 1)"; }
        printf '%s\n' "deb [signed-by=$k] https://deb.azsupport.com $suite $lvl" > "$L"
        upd "the line of the suite at deb.azsupport.com" && cand "the line of the suite at deb.azsupport.com"
        printf '%s\n' "deb [signed-by=$k] http://deb.azsupport.dev $suite $lvl" > "$L"
        upd "the line of the suite by http, through the 301 to https" && cand "the line of the suite by http, through the 301 to https"
    }
    ;;
readme)
    # the test CA for curl and apt, sudo of a root that has none, the level of the text changed for v2
    DEBIAN_FRONTEND=noninteractive apt-get -q install -y curl ca-certificates > /tmp/curl.log 2>&1 || { bad "no curl: $(tail -n 1 /tmp/curl.log)"; exit 1; }
    export CURL_CA_BUNDLE=/t/ca.pem DEBIAN_FRONTEND=noninteractive
    echo 'Acquire::https::CaInfo "/t/ca.pem";' > /etc/apt/apt.conf.d/99check-local
    printf '#!/bin/sh\nexec "$@"\n' > /usr/local/bin/sudo && chmod 755 /usr/local/bin/sudo
    # script <file> <what>: the block line after line, a command that fails stops it
    script() {
        sed -e "/^echo \"deb /{s/ v3\"/ $lvl\"/;s/)v3\//)$lvl\//;}" "$1" > /tmp/block.sh
        sh -e /tmp/block.sh > /tmp/block.log 2>&1 || { bad "$2: exit $?: $(grep -v '^$' /tmp/block.log | tail -n 2 | tr '\n' ' ')"; return 1; }
        ! grep -q -E '^(E|W):' /tmp/block.log || { bad "$2: $(grep -E '^(E|W):' /tmp/block.log | head -n 2 | tr '\n' ' ')"; return 1; }
        say "$2: $(cat "$L")"
    }
    have() {
        f="$(dpkg-query -W -f '${Version}' azsupport-ffmpeg 2> /dev/null)"; m="$(dpkg-query -W -f '${Version}' azsupport-imagemagick7 2> /dev/null)"
        [ "$f" = "$wf" ] && [ "$m" = "$wi" ] && say "$1: $f and $m installed" || bad "$1: installed ${f:-none}, ${m:-none}; built $wf, $wi"
    }
    script /t/readme-install.sh "README.md, the installation" && have "README.md, the installation"
    if [ -s /t/readme-move.sh ]; then
        printf '%s\n' "deb [signed-by=$k] https://deb.azsupport.dev $suite $lvl" > "$L"
        for n in 1 2; do
            script /t/readme-move.sh "README.md, a server with the line of before ($n)" && cand "README.md, a server with the line of before ($n)"
            [ "$(cat "$L")" = "$new" ] || bad "README.md, a server with the line of before ($n): not «$new»"
        done
        have "README.md, a server with the line of before"
    fi
    ;;
esac
exit $r
EOF
cp "$site/azsupport.gpg" "$T/azsupport.gpg" || exit 1

# one system: its containers one after another (the systems at once, in the background)
one() {
    suite="$1"; rel="$2"; img="$3"
    for lvl in v3 v2; do
        case " $SUITES " in *" $suite/$lvl "*) ;; *) echo "SKIP  $rel $lvl: not made"; continue ;; esac
        wf="$(printf '%s\n' $NEW | sed -n "s|^$suite/$lvl/azsupport-ffmpeg=||p")"
        wi="$(printf '%s\n' $NEW | sed -n "s|^$suite/$lvl/azsupport-imagemagick7=||p")"
        for part in new old readme; do
            [ "$part" != old ] || [ "$old_layout" = yes ] || continue
            if docker run --rm --network "$net" -v "$T/in.sh:/t/in.sh:ro" -v "$T/ca.pem:/t/ca.pem:ro" -v "$T/azsupport.gpg:/t/azsupport.gpg:ro" \
                -v "$T/readme-install.sh:/t/readme-install.sh:ro" -v "$T/readme-move.sh:/t/readme-move.sh:ro" \
                "$img" sh /t/in.sh "$part" "$suite" "$rel" "$lvl" "$wf" "$wi" "$nowip" > "$T/out-$rel-$lvl-$part.log" 2>&1; then
                echo "OK    $rel $lvl $part ($img)"
            else
                echo "FAIL  $rel $lvl $part ($img)"
            fi
            sed 's/^/      /' "$T/out-$rel-$lvl-$part.log"
        done
    done > "$T/sys-$rel.log" 2>&1
}
for x in noble:ubuntu24:ubuntu:24.04 jammy:ubuntu22:ubuntu:22.04 trixie:debian13:debian:13 bookworm:debian12:debian:12; do
    suite="${x%%:*}"; y="${x#*:}"; rel="${y%%:*}"; img="${y#*:}"
    docker pull -q "$img" > /dev/null 2>&1 || echo "::warning title=check-local::docker pull $img"
    one "$suite" "$rel" "$img" &
done
wait
for rel in ubuntu24 ubuntu22 debian13 debian12; do
    cat "$T/sys-$rel.log"
    ok=$((ok + $(grep -c '^OK ' "$T/sys-$rel.log")))
    bad=$((bad + $(grep -c '^FAIL ' "$T/sys-$rel.log")))
done
grep -h '^FAIL ' "$T"/sys-*.log | sed 's/^FAIL  */::error title=check-local::/'
echo "check-local: $ok ok, $bad failed"
[ "$bad" = 0 ] && [ "$ok" -gt 0 ]
