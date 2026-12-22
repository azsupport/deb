# The open CVE of glibc, the C library of the system

**English** · [Русский](glibc.ru.md)

glibc is loaded by every program of the server, by the packages of the distribution and by those of this site: the same file, with the same open CVE. Counted on 22.12.2026: open by the data of [Canonical](https://github.com/canonical/ubuntu-security-notices) and by the [security tracker of Debian](https://security-tracker.debian.org/tracker/source-package/glibc).

The columns of the systems have the mark of the distribution where the CVE is open: of Ubuntu its priority; of Debian `unimportant`, `ignored`, `postponed`, `minor` (a minor issue, no advisory of its own) or no mark yet. Empty: not open there. The day is that of the record in the CVE List.

| CVE | Published | What it is | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 | Fixed in Debian 13 | Fixed in unstable | In our programs |
|---|---|---|---|---|---|---|---|---|---|
| [CVE-2010-4756](https://security-tracker.debian.org/tracker/CVE-2010-4756) | 02.03.2011 | glob(): patterns that match nothing take much time and memory |  |  | `unimportant` | `unimportant` | no | no | ffmpeg calls it: the pattern comes from the command line alone (-pattern_type glob) |
| [CVE-2016-20013](https://ubuntu.com/security/CVE-2016-20013) | 19.02.2022 | crypt() with SHA-256 and SHA-512: the time grows with the square of the length of the password | `negligible` | `negligible` |  |  | no | no | our programs do not call it |
| [CVE-2018-20796](https://security-tracker.debian.org/tracker/CVE-2018-20796) | 26.02.2019 | regular expressions: a crafted pattern recurses until the stack ends |  |  | `unimportant` | `unimportant` | no | no | our programs do not call it |
| [CVE-2019-9192](https://security-tracker.debian.org/tracker/CVE-2019-9192) | 26.02.2019 | the same function, another pattern |  |  | `unimportant` | `unimportant` | no | no | our programs do not call it |
| [CVE-2019-1010022](https://security-tracker.debian.org/tracker/CVE-2019-1010022) | 15.07.2019 | the stack protector can be got around by who already overflows the stack of a thread |  |  | `unimportant` | `unimportant` | no | no | a protection of every program, not a function |
| [CVE-2019-1010023](https://security-tracker.debian.org/tracker/CVE-2019-1010023) | 15.07.2019 | ldd runs code of the file it is given |  |  | `unimportant` | `unimportant` | no | no | a tool of its own |
| [CVE-2019-1010024](https://security-tracker.debian.org/tracker/CVE-2019-1010024) | 15.07.2019 | ASLR: addresses can be guessed from the cache of the stacks of threads |  |  | `unimportant` | `unimportant` | no | no | a protection of every program, not a function |
| [CVE-2019-1010025](https://security-tracker.debian.org/tracker/CVE-2019-1010025) | 15.07.2019 | ASLR: the addresses of the heap of a thread can be guessed |  |  | `unimportant` | `unimportant` | no | no | a protection of every program, not a function |
| [CVE-2026-5435](https://security-tracker.debian.org/tracker/CVE-2026-5435) | 28.04.2026 | the printing of DNS records for debugging: a write past the buffer |  |  | `minor` |  | `2.41-12+deb13u5` | `2.43-3` | our programs do not call it |
| [CVE-2026-5450](https://security-tracker.debian.org/tracker/CVE-2026-5450) | 20.04.2026 | scanf() with %mc and a width over 1024: one byte past the buffer |  |  | `minor` |  | `2.41-12+deb13u4` | `2.42-17` | ffmpeg, magick calls it: never with %mc |
| [CVE-2026-5928](https://security-tracker.debian.org/tracker/CVE-2026-5928) | 20.04.2026 | ungetwc() in some encodings: a read before the buffer |  |  | `minor` |  | `2.41-12+deb13u4` | `2.42-17` | our programs do not call it |
| [CVE-2026-6238](https://security-tracker.debian.org/tracker/CVE-2026-6238) | 28.04.2026 | the printing of DNS records for debugging: a read past the record |  |  | `minor` |  | `2.41-12+deb13u5` | `2.43-3` | our programs do not call it |
| [CVE-2026-6368](https://security-tracker.debian.org/tracker/CVE-2026-6368) | 10.08.2026 | wordexp() with WRDE_APPEND gives back memory that is not valid |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-4` | our programs do not call it |
| [CVE-2026-6791](https://security-tracker.debian.org/tracker/CVE-2026-6791) | 10.08.2026 | wordexp(): a long name after ~ takes the stack |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-3` | our programs do not call it |
| [CVE-2026-8674](https://security-tracker.debian.org/tracker/CVE-2026-8674) | 17.09.2026 | the DNS resolver stops the program when resolv.conf has a search domain of some 200 letters |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-6` | magick calls it: only for the cache shared between servers (-define registry:cache:hosts), which nothing here turns on |
| [CVE-2026-18374](https://security-tracker.debian.org/tracker/CVE-2026-18374) | 27.08.2026 | fopen() with an empty ",ccs=" in the mode: a write past the buffer |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-5` | ffmpeg, magick calls it: never with ,ccs= |
| [CVE-2026-19499](https://security-tracker.debian.org/tracker/CVE-2026-19499) | 14.09.2026 | strfmon(): sums of money padded to the right: a write past the buffer |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-5` | our programs do not call it |
| [CVE-2026-19542](https://security-tracker.debian.org/tracker/CVE-2026-19542) | 14.09.2026 | tdelete() on a deep tree: a pointer past the array on the stack |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-4` | our programs do not call it |
| [CVE-2026-77117](https://security-tracker.debian.org/tracker/CVE-2026-77117) | 15.09.2026 | iconv() from SHIFT_JISX0213: hangs on crafted text |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-5` | our programs do not call it |
| [CVE-2026-80489](https://security-tracker.debian.org/tracker/CVE-2026-80489) | 15.09.2026 | iconv() from EUC_JISX0213: hangs on crafted text |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-5` | our programs do not call it |
| [CVE-2026-84243](https://security-tracker.debian.org/tracker/CVE-2026-84243) | 30.10.2026 | gettext: a catalogue of messages from any place by the variable LANGUAGE |  |  | no mark |  | `2.41-12+deb13u6` | `2.43-8` | our programs do not call it |
| [CVE-2026-86805](https://security-tracker.debian.org/tracker/CVE-2026-86805) | 22.09.2026 | the loader and $ORIGIN in setuid programs: code of a local user |  |  | no mark |  | `2.41-12+deb13u5` | `2.43-7` | not setuid |
| [CVE-2026-89092](https://security-tracker.debian.org/tracker/CVE-2026-89092) | 11.09.2026 | the service nscd: a large answer of DNS overflows its stack |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-7` | a service of its own |
| [CVE-2026-95818](https://security-tracker.debian.org/tracker/CVE-2026-95818) | 22.09.2026 | the loader and $ORIGIN in setuid programs: a write past the buffer |  |  | no mark |  | `2.41-12+deb13u5` | `2.43-7` | not setuid |
| [CVE-2026-97399](https://security-tracker.debian.org/tracker/CVE-2026-97399) | 28.09.2026 | strncasecmp() on the processors Power8: a read of one byte too many |  |  | no mark |  | `2.41-12+deb13u5` | `2.43-7` | ffmpeg calls it: the fault is in the code for Power8; these packages are for amd64 |
| [CVE-2026-100290](https://security-tracker.debian.org/tracker/CVE-2026-100290) | 11.11.2026 | regular expressions: memory freed twice when there is none left |  |  | no mark |  | `2.41-12+deb13u6` | `2.43-8` | our programs do not call it |
| [CVE-2026-121757](https://security-tracker.debian.org/tracker/CVE-2026-121757) | 17.11.2026 | iconv() from CP949: a read past the text | `medium` | `medium` | no mark |  | `2.41-12+deb13u6` | `2.43-9` | our programs do not call it |
| [CVE-2026-124024](https://security-tracker.debian.org/tracker/CVE-2026-124024) | 17.11.2026 | iconv() to IBM1390 and IBM1399: a read past the text |  |  | no mark |  | `2.41-12+deb13u6` | `2.43-8` | our programs do not call it |
| [CVE-2026-145112](https://security-tracker.debian.org/tracker/CVE-2026-145112) | 08.12.2026 | as CVE-2026-100290, in another function | `medium` | `medium` | no mark | `minor` | no | `2.43-10` | our programs do not call it |
| [CVE-2026-146837](https://security-tracker.debian.org/tracker/CVE-2026-146837) | 08.12.2026 | catopen(): a catalogue of messages from any place by the variable LANG | `medium` | `medium` | no mark | `minor` | no | no | our programs do not call it |
| [CVE-2026-146838](https://security-tracker.debian.org/tracker/CVE-2026-146838) | 08.12.2026 | wcrtomb() in the encoding CP1255, of the locale yi_US alone: a write past the buffer | `medium` | `medium` | no mark | `minor` | no | `2.43-10` | our programs do not call it |
| [CVE-2026-148716](https://security-tracker.debian.org/tracker/CVE-2026-148716) | 11.12.2026 | the DNS resolver with the option no-aaaa: a read past a crafted answer | `medium (not evaluated)` | `medium (not evaluated)` | no mark | `minor` | no | `2.43-10` | magick calls it: only for the cache shared between servers (-define registry:cache:hosts), which nothing here turns on |

## What the authors say of the old ones

- CVE-2010-4756: the behaviour is that of the standard; a program that takes patterns from strangers limits them itself (the note of Debian) ([the tracker of Debian](https://security-tracker.debian.org/tracker/CVE-2010-4756)).
- CVE-2018-20796: a pattern that only makes it recurse or run long is an ordinary bug for them, not a security one ([the security policy of glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)).
- CVE-2019-9192: a pattern that only makes it recurse or run long is an ordinary bug for them, not a security one ([the security policy of glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)).
- CVE-2019-1010022: such a protection only makes another fault harder to use; that it can be got around is no vulnerability by itself ([the security policy of glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)).
- CVE-2019-1010023: ldd is not meant for files of strangers ([the security policy of glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)).
- CVE-2019-1010024: such a protection only makes another fault harder to use; that it can be got around is no vulnerability by itself ([the security policy of glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)).
- CVE-2019-1010025: such a protection only makes another fault harder to use; that it can be got around is no vulnerability by itself ([the security policy of glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)).

The same as a table for programs: [glibc.tsv](glibc.tsv), with the functions and the records. Which functions our programs call: [calls.tsv](../calls.tsv), the undefined symbols of `readelf --dyn-syms`.

© [aZsupport.com](https://azsupport.com)
