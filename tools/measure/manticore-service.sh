#!/bin/sh
# Copyright (c) aZsupport.com (https://azsupport.com). BSD-2-Clause.
# manticore-service.sh <manticore-service.tsv> - what the packages of Manticore Search set up on a server: the rotation of the
# logs, the config and its rights, the directories, the user, the setting of the kernel; the package of Manticore Software
# first, removed again, then azsupport-manticore32. As root in the container of system.sh, after manticore.py (which adds the
# repository of Manticore Software); nothing is started.
#
#   side, what, value: the content of a file on one line, without comments and empty lines
set -u
out="${1:?usage: sh manticore-service.sh <manticore-service.tsv>}"
export DEBIAN_FRONTEND=noninteractive
flat() { grep -v -E '^[[:space:]]*(#|$)' "$1" 2> /dev/null | sed 's/^[[:space:]]*//; s/[[:space:]]*$//' | tr '\t' ' ' | tr '\n' ';' | sed 's/;$//; s/;/; /g'; }
put() { [ -z "$3" ] || printf '%s\t%s\t%s\n' "$1" "$2" "$3" >> "$out"; }
rights() { for x in "$@"; do [ -e "$x" ] && stat -c '%n %U:%G %a' "$x"; done | tr '\n' ';' | sed 's/;$//; s/;/; /g'; }
listens() { grep -h -E '^[[:space:]]*(echo |printf )?.*listen[[:space:]]*=' "$1" 2> /dev/null | sed 's/^[[:space:]]*//' | tr '\t' ' ' | tr '\n' ';' | sed 's/;$//; s/;/; /g'; }
printf 'side\twhat\tvalue\n' > "$out"
put system "vm.max_map_count now" "$(cat /proc/sys/vm/max_map_count 2> /dev/null)"
put system "vm.max_map_count of the files of the system" "$(grep -r -h -s vm.max_map_count /usr/lib/sysctl.d /lib/sysctl.d /etc/sysctl.d /etc/sysctl.conf | grep -v '^#' | sort -u | tr '\n' ' ')"
if apt-get install -y -q manticore > /tmp/ms.log 2>&1; then
    s=manticore-software
    put $s package "$(dpkg-query -W -f '${Package} ${Version}' manticore)"
    # what of the package ours do not have: Buddy, the tool of backups with it and the PHP that runs both
    put $s "Buddy and its PHP, bytes" "$(dpkg -L manticore | grep -E '/manticore-(buddy|executor|backup|load)' | while read -r f; do [ -f "$f" ] && [ ! -L "$f" ] && stat -c %s "$f"; done | awk '{ s += $1 } END { if (s) printf "%d", s }')"
    put $s logs "$(flat /etc/logrotate.d/manticore)"
    put $s "sysctl file" "$(for f in /etc/sysctl.d/*manticore*; do [ -f "$f" ] && echo "$f: $(flat "$f")"; done)"
    put $s "rights of the config" "$(rights /etc/manticoresearch /etc/manticoresearch/manticore.conf)"
    put $s "rights of the data and the logs" "$(rights /var/lib/manticore /var/log/manticore)"
    put $s listen "$(listens /etc/manticoresearch/manticore.conf)"
    put $s user "$(getent passwd manticore)"
    put $s searchd "$(searchd --version 2>&1 | head -n 1)"
    apt-get purge -y -q 'manticore*' > /tmp/mp.log 2>&1
    userdel manticore > /dev/null 2>&1; groupdel manticore > /dev/null 2>&1
    rm -r -f /var/lib/manticore /var/log/manticore /etc/manticoresearch
else
    echo "manticore of Manticore Software does not install:"; tail -n 4 /tmp/ms.log
fi
if apt-get install -y -q azsupport-manticore32 azsupport-manticore32-columnar > /tmp/ma.log 2>&1; then
    s=azsupport
    put $s package "$(dpkg-query -W -f '${Package} ${Version}' azsupport-manticore32)"
    put $s logs "$(flat /usr/local/etc/logrotate.d/manticore)"
    put $s "timer of the logs" "$(flat /usr/local/lib/systemd/system/manticore-logrotate.timer)"
    put $s "sysctl file" "$(for f in /etc/sysctl.d/*manticore*; do [ -f "$f" ] && echo "$f: $(flat "$f")"; done)"
    put $s "rights of the config" "$(rights /usr/local/etc/manticore.conf /usr/local/etc/manticore.d)"
    put $s "rights of the data and the logs" "$(rights /var/lib/manticore /var/log/manticore)"
    put $s listen "$(listens /usr/local/etc/manticore.conf)"
    put $s user "$(getent passwd manticore)"
    put $s searchd "$(/usr/local/bin/searchd --version 2>&1 | head -n 1)"
else
    echo "azsupport-manticore32 does not install:"; tail -n 4 /tmp/ma.log; exit 1
fi
cat "$out"
