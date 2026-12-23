# deb.azsupport.com

**English** · [Русский](README.ru.md)

**FFmpeg <!--n:v_ffmpeg-->9.1<!--/n-->, ImageMagick 7 and Manticore Search 32 and 14 for Ubuntu 24.04 and 22.04 and Debian 13 and 12: current,
hardened, limited to what a site needs, updated with `apt upgrade`.**

Not affiliated with Canonical, the Debian Project, FFmpeg, ImageMagick or Manticore Software. Provided as is, without warranty, by [aZsupport.com](https://azsupport.com).

Every number below is counted by scripts from open tables: [the sources, the commands of the measurements and how to repeat it all](facts/README.md).

[Holes](#how-many-holes-in-ffmpeg-and-imagemagick)&nbsp;· [Libraries](#how-many-libraries-of-others-are-inside)&nbsp;·
[Space](#how-much-space-it-takes)&nbsp;· [Photo](#a-photo-weighs-less)&nbsp;· [Video](#a-video-is-ready-sooner)&nbsp;· [Other&nbsp;work](#other-work)&nbsp;·
[Files&nbsp;of&nbsp;strangers](#what-if-the-picture-is-not-a-picture)&nbsp;· [What&nbsp;is&nbsp;worse](#what-is-worse-here)&nbsp;·
[Ubuntu&nbsp;and&nbsp;Debian](#ubuntu-and-debian-in-detail)&nbsp;· [What&nbsp;is&nbsp;inside](#what-you-get)&nbsp;·
[Manticore&nbsp;Search](#manticore-search-why)&nbsp;· [Packages](#the-packages)&nbsp;· [Install](#install)&nbsp;· [The&nbsp;line&nbsp;of&nbsp;before](#a-server-with-the-line-of-before)&nbsp;·
[The&nbsp;key](#the-key)&nbsp;· [Layout](#layout)&nbsp;· [Licenses](#credits-and-licenses)

## How many holes in ffmpeg and ImageMagick

Known to everybody and not closed yet, the libraries of the programs included. Ubuntu&nbsp;24.04 [without&nbsp;a&nbsp;Pro&nbsp;subscription](#ubuntu-and-debian-in-detail)

<!--chart:holes-->
<img align="left" alt="Ubuntu 24.04: from Ubuntu — 522 holes are open; from us — 1, the rest are closed." src="charts/holes-en.svg">
<!--/chart-->

<!--table:holes-->
|  | theirs | ours |
|---|--:|--:|
| Ubuntu 22.04 | *515* | **1** |
| Debian 12 | *603* | **1** |
| Debian 13 | *322* | **1** |
<!--/table-->

The counts of Ubuntu and Debian are their own. The holes of the system itself are not counted: they are the same wherever the programs come from.

[How it was counted](facts/README.md#the-cves)

<br clear="left">

### The holes of the system itself: the same for everyone

The system has a main library: nearly every program of a server runs on it, those of Ubuntu or Debian and ours alike, so its holes are
shared too. Unlike the others, it cannot go inside the programs: while it runs, ffmpeg loads the driver of an NVIDIA graphics card, and the
driver needs the library of the system itself. In return, `apt upgrade` closes a hole of it for every program at once.

Its name is glibc. How much is open in it, and how the distributions themselves mark that:

<!--table:glibc-->
| System | Open | How the distribution marks them |
|---|---|---|
| Ubuntu 22.04 | 5 | `medium` 4, `negligible` 1; 1 more, not evaluated yet, not in the count |
| Ubuntu 24.04 | 5 | `medium` 4, `negligible` 1; 1 more, not evaluated yet, not in the count |
| Debian 12 | 31 | no mark yet 11, `postponed` 9, `unimportant` 7, `no-dsa` 4 |
| Debian 13 | 11 | `unimportant` 7, `no-dsa` 4 |
<!--/table-->

The marks of Debian: `unimportant`, by its judgement the built packages are not affected; `no-dsa`, too minor for an advisory of its
own; `postponed`, to be fixed together with something more important ([its definitions](https://security-team.debian.org/security_tracker.html)). `unimportant` here
are CVEs of <!--n:glibc_old-->2010–2019<!--/n-->, open in unstable too; why the authors of glibc (of the oldest, Debian) do not call them vulnerabilities: [of each](facts/cve/glibc.md#what-the-authors-say-of-the-old-ones).
Debian 13 has fixed <!--n:glibc_12_fixed13-->20<!--/n--> of those open in Debian 12 already. The regular support of Debian 12 ended on 12.07.2026, its LTS
team keeps it until 30.06.2028 ([the announcement of Debian](https://www.debian.org/News/2026/20260712)).

[All of them, one by one](facts/cve/glibc.md): the day, the mark, where it is fixed, whether our programs call the function.

### What else is open with us

<!--table:left-->
The other libraries are inside the programs and are renewed with the package. 2,245 CVEs are known of them and of the programs themselves: 2,144 are fixed in our versions, 54 closed by our patches, 46 do not concern this build ([the reason of each](facts/cve/azsupport.tsv)). One is open (ImageMagick): the small picture in the EXIF data of a JPEG stays as it was when the picture is changed; `-strip` takes it out. The authors have no fix; Debian marks it `unimportant`.
<!--/table-->

## How many libraries of others are inside

A hole in a library is a hole in the program. Those built in count too. Ubuntu&nbsp;24.04

<!--chart:libraries-->
<img align="left" alt="Ubuntu 24.04: from Ubuntu — 176 libraries; from us — 17 libraries." src="charts/libraries-en.svg">
<!--/chart-->

<!--table:libraries-->
|  | theirs | ours |
|---|--:|--:|
| Ubuntu 22.04 | *164* | **17** |
| Debian 12 | *174* | **17** |
| Debian 13 | *173* | **17** |
<!--/table-->

From the system: <!--n:system_libs-->glibc alone<!--/n-->; the others are inside the programs ([the&nbsp;list](facts/inside.tsv)).

[How it was counted](facts/README.md#the-measurements)

<br clear="left">

## How much space it takes

ffmpeg and ImageMagick with everything apt installs along with them by default. Ubuntu&nbsp;24.04

<!--chart:space-->
<img align="left" alt="Ubuntu 24.04: from Ubuntu — 822 MB, 321 packages; from us — 93 MB, 5 packages." src="charts/space-en.svg">
<!--/chart-->

<!--table:space-->
|  | theirs | ours |
|---|--:|--:|
| Ubuntu 22.04 | *591* | **83** |
| Debian 12 | *726* | **83** |
| Debian 13 | *813* | **95** |

Without the packages that apt only recommends: 467 MB, 204 packages; ours do not change.
<!--/table-->

[How it was counted](facts/README.md#the-measurements)

<br clear="left">

## A photo weighs less

The same photos in JPEG at one quality: with no original beside them the loss is not noticed ([how&nbsp;it&nbsp;was&nbsp;measured](facts/speed.md#time-and-size-at-the-same-quality)). Ubuntu&nbsp;24.04

<!--chart:photo-->
<img align="left" alt="Ubuntu 24.04: from Ubuntu — 57 kilobytes; from us — 49 kilobytes." src="charts/photo-en.svg">
<!--/chart-->

**What it costs: more time to compress**

<!--table:photo-->
|  | theirs | ours |
|---|--:|--:|
| Ubuntu 24.04 | **21 ms** | *44 ms* |
| Ubuntu 22.04 | **18 ms** | *44 ms* |
| Debian 12 | **16 ms** | *43 ms* |
| Debian 13 | **17 ms** | *51 ms* |
<!--/table-->

A photo is compressed once and downloaded by every visitor.

<br clear="left">

On the other systems the files are of the same size.

## A video is ready sooner

The same ten seconds of 1080p in AV1 at one quality: 90 of 100 by VMAF, the measure of Netflix ([how&nbsp;it&nbsp;was&nbsp;measured](facts/speed.md#time-and-size-at-the-same-quality)). Ubuntu&nbsp;24.04

<!--chart:video-->
<img align="left" alt="Ubuntu 24.04: from Ubuntu — 24.9 seconds; from us — 13.0 seconds." src="charts/video-en.svg">
<!--/chart-->

**What it costs: a larger file**

<!--table:video-->
|  | theirs | ours |
|---|--:|--:|
| Ubuntu 24.04 | **5.9 MB** | *6.9 MB* |
| Ubuntu 22.04 | **6.4 MB** | *6.9 MB* |
| Debian 12 | **5.9 MB** | *6.9 MB* |
| Debian 13 | **6.4 MB** | *6.9 MB* |
<!--/table-->

<!--table:preset-->
With `-preset 6` the file is only 2% larger than Ubuntu's, and still ready 27% sooner.
<!--/table-->

<br clear="left">

<!--table:elsewhere-->
On the other systems, theirs → ours: Ubuntu 22.04 — 87.0 → 15.1 s, Debian 12 — 23.2 → 13.2 s, Debian 13 — 23.2 → 16.0 s. Ubuntu 22.04 has no SVT-AV1: its libaom there, at the fastest of its good mode. With `-preset 6`: Debian 12 — a file 2% larger, 17% sooner; Debian 13 — a file 5% smaller, 7% later.
<!--/table-->

## Other work

The same command on one machine, in turn. Ubuntu&nbsp;24.04

<!--table:work-->
|  | from Ubuntu | from us |
|---|--:|--:|
| ffmpeg starts | *47 ms* | **1.5 ms** |
| large photo to JPEG | **237 ms** | *477 ms* |
| 24 thumbnails in JPEG | **532 ms** | *1.3 s* |
| photo HEIC to JPEG | **895 ms** | *981 ms* |
| frame of a video to JPEG | *365 ms* | **339 ms** |
| photo to WebP | **46 ms**, 49 KB | *49 ms*, 49 KB |
| photo to AVIF | *123 ms*, **45 KB** | **43 ms**, *54 KB* |
| video to H.264 | 17.0 s, 8.3 MB | 16.8 s, 8.3 MB |
<!--/table-->

WebP, AVIF and H.264: the time and the file at the same quality, as above. Ubuntu 24.04 opens HEIC with the package `libheif-plugin-libde265` alone, which does
not come with ImageMagick: measured with it. Whatever `-quality` says, every WebP is compressed at quality&nbsp;75 there.

Our ImageMagick works in one thread: a large photo to JPEG is a longer wait and <!--n:photo_cpu_less-->26%<!--/n--> less work for the processor. AVIF is encoded by SVT-AV1
with us: sooner, but the file is larger.

[How it was measured, the other systems, memory](facts/speed.md)

## What if the picture is not a picture

The name of a file that a visitor sends means nothing. Our programs refuse such files, all of them. The packages of the distributions,
configured as they are, do not:

<!--table:uploads-->
| What the site is sent | Works with the packages of |
|---|---|
| an SVG named `photo.png`: the text of a file of the server is drawn into the picture | Ubuntu 22.04, Ubuntu 24.04 |
| PostScript named `photo.jpg`: Ghostscript runs it | Ubuntu 24.04, Debian 13 |
| a list named `video.mp4`: another video of the server comes out | Ubuntu 22.04, Ubuntu 24.04, Debian 12, Debian 13 |
| the name `text:<file>` in place of a picture: the file is drawn | Ubuntu 22.04, Ubuntu 24.04, Debian 13 |
| the name `msl:<file>` in place of a picture: a script of ImageMagick writes files | Ubuntu 22.04, Debian 13 |
<!--/table-->

[How it was checked](facts/uploads.tsv)

## What is worse here

- **Support.** One administrator builds and tests the packages, without a contract or a warranty. Behind the packages of a distribution
  stands its security team, behind Ubuntu Pro a company.
- **Fixes for the libraries inside come from here alone.** The `apt upgrade` of the system does not reach them: without a new build there
  is no fix ([what is inside, by version](facts/inside.tsv)).
- **Fewer formats.** ffmpeg reads <!--n:demuxers_ours-->9<!--/n--> formats against <!--n:demuxers_his-->340–372<!--/n-->, has <!--n:decoders_ours-->27<!--/n--> decoders against <!--n:decoders_his-->507–537<!--/n--> and <!--n:encoders_ours-->11<!--/n--> encoders against <!--n:encoders_his-->209–225<!--/n-->:
  no HLS, DASH and subtitles, no encoder of VP9, Opus and MP3, and HEVC is encoded by the graphics card alone. ImageMagick opens
  the <!--n:coders_ours-->32<!--/n--> formats a site needs against <!--n:coders_his-->247–271<!--/n-->: no SVG, PDF, TIFF and PSD ([the full lists](facts/formats.tsv)).
- **JPEG and WebP take longer**, and thumbnails of small photos take no less of the processor either: the price of mozjpeg and of one thread.
- **AVIF and AV1 weigh more** at the same quality: the price of the speed of SVT-AV1.
- **ImageMagick needs more memory**: <!--n:photo_rss_ours-->159<!--/n-->&nbsp;MB against <!--n:photo_rss_his-->109<!--/n--> for the same photo on Ubuntu 24.04. ffmpeg needs less: <!--n:x264_rss_ours-->297<!--/n--> against <!--n:x264_rss_his-->355<!--/n-->&nbsp;MB for a video of&nbsp;720p.
- **Programs alone, no libraries.** The PHP extension imagick, libvips and others need the libraries of the distribution, with all their
  vulnerabilities.
- **FFmpeg with a nonfree part.** It is built with the AAC encoder `libfdk_aac` (`--enable-nonfree`): FFmpeg calls such a build
  unredistributable; it is here on the owner's responsibility, as is his package for FreeBSD in
  [azsupport/ports](https://github.com/azsupport/ports#a-server-of-the-repository-az).
- **amd64 alone**, a processor of x86-64-v2 at least.
- **One more source of apt** and one more [key](#the-key) that the server trusts.

## Ubuntu and Debian in detail

On Ubuntu, `ffmpeg` and `imagemagick` are in universe: a free `apt upgrade` brings them hardly any security fixes, Ubuntu gives those to
[the subscribers of Ubuntu Pro](https://ubuntu.com/security/esm) (for personal use there is [a plan for up to 5 machines](https://www.ubuntu.com/pricing/pro)).
By Ubuntu's own data, its [security notices and CVE records](https://github.com/canonical/ubuntu-security-notices); the versions and the days
[from apt](facts/versions.tsv):

<!--table:ubuntu-->
| What | Ubuntu 22.04 | Ubuntu 24.04 |
|---|---|---|
| [ffmpeg](https://launchpad.net/ubuntu/+source/ffmpeg) | 4.4.2, the last free update of 19.05.2022 | 6.1.1, no free update since its package of 05.04.2024 |
| [ImageMagick](https://launchpad.net/ubuntu/+source/imagemagick) | 6.9.11-60, the last free update of 19.07.2024; no ImageMagick 7 | 6.9.12-98, no free update since its package of 31.03.2024; no ImageMagick 7 |
| Open CVEs: fixed, but only for the subscribers of Ubuntu Pro | 438 | 430 |
| — fixed nowhere, not even in Pro | 77 | 92 |
| — the priority Ubuntu gives them | `medium` 480, `low` 25, `negligible` 9, none 1 | `medium` 500, `low` 14, `negligible` 7, none 1 |
| — with numbers of 2023 and older; the oldest | 78; CVE-2016-3715 | 48; CVE-2016-3715 |
| Beyond this count: not evaluated by Ubuntu yet (needs-triage) | 349 | 344 |
| Beyond this count: not counted by Ubuntu's tracker, but the data of Debian or the CVE record show this version affected ([our cross-check](facts/cve/extra.tsv)) | 0 (and possibly 45 more) | 9 (and possibly 51 more) |
<!--/table-->

On Debian, `ffmpeg` and `imagemagick` are in main, but the [security tracker of Debian](https://security-tracker.debian.org/tracker/) keeps many
of their vulnerabilities open in a release: there is no fixed version for it at all.

<!--table:debian-->
| What | Debian 12 | Debian 13 |
|---|---|---|
| [ffmpeg](https://tracker.debian.org/pkg/ffmpeg) | 5.1.9 of 13.05.2026 | 7.1.6 of 04.12.2026 |
| [ImageMagick](https://tracker.debian.org/pkg/imagemagick) | 6.9.11-60; no ImageMagick 7 | 7.1.1-43 of 25.11.2026 |
| Open CVEs, by the marks of Debian: none yet | 438 | 109 |
| — `no-dsa` | 42 | 142 |
| — `postponed` | 103 | 67 |
| — `ignored`: will not be fixed in this release | 20 | 4 |
| — with numbers of 2023 and older; the oldest | 24; CVE-2017-7475 | 5; CVE-2017-7475 |
| Beyond this count: `unimportant`, those that by the judgement of Debian do not affect the built packages | 112 | 88 |
| Beyond this count: not counted by Debian's tracker, but the data of Ubuntu or the CVE record show this version affected ([our cross-check](facts/cve/extra.tsv)) | 2 (and possibly 32 more) | 3 (and possibly 24 more) |
<!--/table-->

Our cross-check is a count of its own and no part of the numbers above: CVEs of the same source packages that the tracker of the distribution has no
entry for in that release (or calls not affecting it), which the other distribution finds in the same upstream version, or whose record in
the CVE List covers that version. "Possibly" are those the data cannot settle: no versions in the record, a bound in another line of
versions, or sources that disagree.

## What you get

| What | In detail |
|---|---|
| **Current** | FFmpeg <!--n:v_ffmpeg-->9.1<!--/n-->, ImageMagick <!--n:v_imagemagick-->7.1.2<!--/n--> and current releases of their libraries inside them ([files and sums](facts/inside.tsv)).<br>In both: <!--n:inside_both-->SVT-AV1 4.3.1, dav1d 1.5.5, mozjpeg 4.1.5, libwebp 1.6.0, zlib 1.4<!--/n-->.<br>In ffmpeg: <!--n:inside_ffmpeg-->x264 0.165.3223, fdk-aac 3.0.0<!--/n-->.<br>In ImageMagick: <!--n:inside_imagemagick-->libheif 1.23.7, libde265 1.1.3, libpng 1.6.59, FreeType 2.15.0, Fontconfig 2.18.4, Expat 2.11.0, Little CMS 2.20, bzip2 1.0.8, the C++ library of GCC 16.2.0<!--/n-->.<br>From the system: <!--n:system_libs-->glibc alone<!--/n--> |
| **Hardened** | PIE, full RELRO (BIND_NOW), `_FORTIFY_SOURCE`, the stack protector and the stack clash protection in every program ([readelf](facts/elf.tsv)) |
| **Only what a site needs** | ffmpeg: a short list of formats and decoders, the protocols `file` and `pipe` only; ImageMagick: JPEG, PNG, WebP, GIF, BMP, HEIC and AVIF, and a policy that refuses the rest (SVG, PDF, PostScript, MSL, TIFF, `text:`, URLs, `@` files) |
| **Lighter JPEG** | ImageMagick and an own JPEG encoder of ffmpeg on mozjpeg; the accurate DCT at any quality; a thumbnail straight from the frame of a video, compressed once and in its colours |
| **Plays everywhere** | H.264 always 8-bit 4:2:0 in the limited range, which phones and Safari play, also from a 10-bit or 4:2:2 source; without `-pix_fmt` the ffmpeg of the distributions leaves such a source as it is, and it does not play there ([the check](facts/playback.tsv)) |
| **NVIDIA** | NVENC (H.264, HEVC, AV1), NVDEC and the CUDA filters with a driver 530.41 or newer; without a GPU ffmpeg works as usual |
| **Tested** | each of the eight builds (four systems, two levels of the processor) passes the tests of the FreeBSD packages of [azsupport/ports](https://github.com/azsupport/ports) before it is published; checks: ffmpeg <!--n:checks_ffmpeg-->208<!--/n-->, ImageMagick <!--n:checks_imagemagick-->95–96<!--/n--> ([by build](facts/checks.tsv)) |
| **Updated by apt** | the repository is made anew right after each build and comes with `apt upgrade`; the version before the newest stays beside it for a way back |

## Manticore Search: why

Debian and Ubuntu ship no Manticore Search: only Sphinx 2.2.11 of 19.07.2016 (Debian main, Ubuntu universe), the
search server that Manticore continued in 2017. Manticore Software gives Manticore in its own apt repository and as a
Docker image; the Snap Store has neither.

How much space the line&nbsp;32 takes with its columnar libraries. Ubuntu&nbsp;24.04

<!--chart:manticore-->
<img align="left" alt="Ubuntu 24.04: from its authors — 607 MB; from us — 383 MB." src="charts/manticore-en.svg">
<!--/chart-->

<!--table:manticore-->
|  | theirs | ours |
|---|--:|--:|
| Ubuntu 22.04 | *607* | **380** |
| Debian 12 | *607* | **380** |
| Debian 13 | *607* | **391** |

The packages of its authors also hold Buddy and the PHP it runs on, 174 MB in all: ours do not.
<!--/table-->

<br clear="left">

The line 14 with its columnar libraries: <!--n:manticore14_down-->37–38<!--/n--> MB to download, <!--n:manticore14_disk-->327–335<!--/n--> MB on the disk. On the four systems: [the versions and the sizes from apt](facts/manticore.tsv),
[`readelf` of every program and library](facts/manticore-elf.tsv), [the service: rights, logs, kernel](facts/manticore-service.tsv):

| What | Sphinx of Debian and Ubuntu | Manticore Software (repo.manticoresearch.com) | Here |
|---|---|---|---|
| Version | 2.2.11 of 19.07.2016 | <!--n:theirs_manticore-->32.1.3<!--/n--> of <!--n:theirs_manticore_day-->20.11.2026<!--/n-->; Ubuntu 24.04 and Debian 13 get the builds for 22.04 and 12 | <!--n:v_manticore32-->32.2.27<!--/n-->, and <!--n:v_manticore14-->14.7.6<!--/n-->, the last release of the line 14; built on each release |
| OpenSSL | not used | OpenSSL <!--n:theirs_openssl_searchd-->3.6.1<!--/n--> compiled into searchd and <!--n:theirs_openssl_php-->3.5.9<!--/n--> into `manticore-executor` (the PHP of Buddy): the updates of the OpenSSL of the system do not reach them | the system's, for searchd and Galera: its updates reach them |
| Full RELRO (BIND_NOW) | Ubuntu: yes; Debian: no | none of the 6 programs (searchd, indexer...), nor the columnar, secondary, KNN and Galera libraries | every program and library |
| Stack protector | every program | Ubuntu: the 6 programs; Debian: none of them; of the libraries only the embeddings one | every program and library |
| `_FORTIFY_SOURCE` (`__*_chk` functions called) | 12–13 in searchd | 2 in searchd on Ubuntu, 0 on Debian, 0 in the other programs; of the libraries only the embeddings one (7) | <!--n:fortify_searchd-->15–17<!--/n--> in searchd, <!--n:fortify_prog-->13–15<!--/n--> in the other programs, <!--n:fortify_lib-->3–10<!--/n--> in each library |
| CET marks (IBT, SHSTK) | Ubuntu: yes; Debian: no | none | Ubuntu 24.04: the programs and the C++ libraries; 22.04: the C++ libraries; Debian: none |
| Logs | weekly, 4 kept | weekly, 10 kept, `copytruncate`: what searchd writes between the copy and the truncation is lost | every day at 00:00, 14 kept, searchd reopens them (USR1) |
| Config | a sample only (`sphinx-min.conf.dist`) | `/etc/manticoresearch/manticore.conf` of the user `manticore`, readable by all (644) | `/usr/local/etc/manticore.conf` of root, read by the group `manticore` (640) |
| The directories of data and logs | — | open to all (755) | 750 |
| The user `manticore` | — | the ids the system gives (in the clean containers of the check: the uid <!--n:theirs_uid-->100–102<!--/n-->, the gid <!--n:theirs_gid-->101–102<!--/n-->) | the uid and gid 312 on every server, as in the FreeBSD packages; 312 taken: the ids of the system and a warning |
| The kernel: `vm.max_map_count` (the memory maps of a process; 65530 in Linux by default) | — | 262144 for the whole machine on every system: the conffile `/etc/sysctl.d/70-manticore.conf`, read at the next boot (the package does not set it at once); on Ubuntu 24.04 and Debian 13, which have 1048576, it lowers it to 262144 | 262144 only where the system has less, now or after a reboot: `/etc/sysctl.d/70-azsupport-manticore.conf` when the sysctl files of the system give less at a boot, a value now less set at once (in a container: a warning to set it on the host); 262144 or more, such as the 1048576 of Ubuntu 24.04 and Debian 13, is left as it is; a purge removes the file when unchanged |

The [Docker image](facts/manticore-image.tsv) `manticoresearch/manticore:latest` of <!--n:image_day-->20.11.2026<!--/n--> holds the same package, with the same `readelf`
results: <!--n:image_size-->726<!--/n--> MB, Ubuntu 24.04 inside.

## Manticore Search: what you get

| What | In detail |
|---|---|
| **Current, two lines** | Manticore Search <!--n:v_manticore32-->32.2.27<!--/n-->, the current line, and <!--n:v_manticore14-->14.7.6<!--/n-->, the last release of the line 14, one of the two; their columnar libraries <!--n:v_columnar32-->14.5.10<!--/n--> and <!--n:v_columnar14-->9.0.0<!--/n-->; the versions, patches and options of their FreeBSD packages in [azsupport/ports](https://github.com/azsupport/ports) |
| **Hardened** | PIE, full RELRO (BIND_NOW), the stack protector and `_FORTIFY_SOURCE` in every program and library, the stack clash protection, CET marks on Ubuntu; OpenSSL, zlib and the C++ runtime of the system; ICU <!--n:v_icu-->79.1<!--/n-->, RE2, zstd <!--n:v_zstd-->1.6.0<!--/n-->, expat <!--n:v_expat-->2.11.0<!--/n-->, xxHash <!--n:v_xxhash-->0.8.4<!--/n--> and Oniguruma <!--n:v_oniguruma-->6.9.10<!--/n--> inside, the symbols of ICU, zstd and expat not exported (they do not stand in for those of the system) |
| **Replication** | Galera (`CREATE CLUSTER`), its module in the package |
| **Columnar, by the processor** | the columnar storage, the secondary indexes and the KNN library, each built for the level of the package (v3, v2), for AVX2 and, in 32, for AVX-512 (F and VPOPCNTDQ): searchd takes the one the processor runs; which one it took is checked on every build, and that the builds for AVX2 and for the level hold no instruction of AVX-512 |
| **Vectors** | KNN (HNSW) and auto embeddings: local models of Hugging Face, downloaded on first use (Sentence Transformers; in 32 also GGUF), or the APIs of OpenAI, Voyage and Jina |
| **Config** | `/usr/local/etc/manticore.conf` is a script that prints `searchd` and `/usr/local/etc/manticore.d/*.conf`, which holds the sections `common` and `indexer` in any mode (`indexer.conf` with `mem_limit` 1024M, made on install where the config has no `indexer`; a section once) and the tables in plain mode: root:manticore, the config 640, the directory 750, only root writes them; plain tables, RT mode noted in it; on 127.0.0.1 only (9312, 9306 MySQL, 9308 HTTP) |
| **The user** | `manticore` with the uid and gid 312, as in the FreeBSD packages, the same on every server; when 312 is another's, the ids of the system and a warning naming who has it; a user `manticore` already there (such as that of the packages of Manticore Software) is kept with its ids |
| **The kernel** | `vm.max_map_count` 262144, which searchd needs for many or large tables (it maps their files into memory), only where the system has less, now or after a reboot: `/etc/sysctl.d/70-azsupport-manticore.conf` when the sysctl files of the system give less at a boot (read as systemd-sysctl reads them), a value now less set at once; 262144 or more is left as it is; a purge removes the file when unchanged |
| **Logs** | every day at 00:00 by its own timer `manticore-logrotate.timer` (also after a boot that missed it), 14 kept, compressed; searchd reopens its logs, no line lost |
| **systemd** | `manticore.service`, and `manticore@<name>.service` for more searchd, each with its config, ports, data and pid file; a config whose `pid_file` is not that of its unit is refused at once; not enabled on install; an upgrade restarts the searchd that run |
| **Tested** | before it is published each build is installed by apt and put to work: search, dictionaries, a cluster, an upgrade; checks: <!--n:checks_manticore-->61–67<!--/n--> ([which](facts/manticore-checks.md), [by build](facts/checks.tsv)) |
| **Updated by apt** | as FFmpeg and ImageMagick: a new build comes with `apt upgrade` |

Not packaged, as in the FreeBSD ports:

- Buddy: by the manual of Manticore, the `fuzzy` search, auto schema, auto-sharding, renaming a table,
  `SHOW QUERIES`, `SHOW VERSION`, `BACKUP` and Kafka need it; searchd works without it and logs
  `[BUDDY] no … found at …, disabled`;
- ONNX Runtime, which upstream downloads prebuilt: a model with ONNX weights only gives an error, though the manual
  calls such models 10–20 times faster on the CPU than the same model in safetensors;
- the ODBC and PostgreSQL sources of `indexer`.

## The packages

The apt repository of azsupport for Ubuntu 24.04 (noble) and 22.04 (jammy) and for Debian 13 (trixie) and 12
(bookworm), amd64:

- `azsupport-ffmpeg` — FFmpeg <!--n:v_ffmpeg-->9.1<!--/n--> (`/usr/local/bin/ffmpeg`, `ffprobe`), with the NVIDIA codecs and CUDA filters;
- `azsupport-imagemagick7` — ImageMagick 7 (`/usr/local/bin/magick` and `convert`, `identify`…), with a strict policy;
- `azsupport-manticore32` and `azsupport-manticore14` — Manticore Search 32 (the current line) and 14 (the last release of
  the line 14), one of the two (`/usr/local/bin/searchd`, `indexer`, `indextool`…), with Galera replication, the systemd
  services `manticore` and `manticore@<name>`, the config `/usr/local/etc/manticore.conf` on 127.0.0.1;
- `azsupport-manticore32-columnar` and `azsupport-manticore14-columnar` — their columnar storage, secondary indexes and
  vector search (KNN, embeddings);
- `azsupport-manticore-lemmatizer` — the dictionaries of the lemmatizers of both lines (`/usr/local/share/manticore/`:
  `de.pak`, `en.pak`, `ru.pak`, `uk.pak`), for `morphology = lemmatize_en` and the others; where the config has no section
  `common`, it makes `/usr/local/etc/manticore.d/lemmatizer.conf` with `lemmatizer_base`.

They are built by [azsupport/ports](https://github.com/azsupport/ports) (`tools/ubuntu/`, the workflow
`ubuntu.yml`: the versions, patches and options of its FreeBSD packages, the libraries inside the programs) and
published in its releases `azsupport-<system>-amd64<v3|v2>`: a release for each system (`ubuntu24`, `ubuntu22`,
`debian13`, `debian12`) and each level of the processor, built on that very system. This repository makes the apt
repository of them (`tools/build.sh`, the workflow `apt.yml`, on GitHub Pages: run right after each new build, and by an
hourly schedule, which GitHub runs every few hours).

## Install

The level of the processor:

```
/lib64/ld-linux-x86-64.so.2 --help | grep supported
```

`x86-64-v3` (or `x86-64-v4`) — `v3` at the end of the line below; only `x86-64-v2` — `v2`. A package of the wrong level
refuses to install.

```
sudo install -d -m 0755 /etc/apt/keyrings
sudo curl -fsSL -o /etc/apt/keyrings/azsupport.gpg https://deb.azsupport.com/azsupport.gpg
echo "deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.com $(. /etc/os-release && echo "$ID${VERSION_ID%%.*}")/\$(ARCH)v3/" | sudo tee /etc/apt/sources.list.d/azsupport.list
sudo apt-get update
sudo apt-get install -y azsupport-ffmpeg azsupport-imagemagick7
```

The directory of the system (`ubuntu24`, `ubuntu22`, `debian13`, `debian12`) is made of `ID` and `VERSION_ID` of
`/etc/os-release`, and apt puts the architecture (`amd64`) in the place of `$(ARCH)`: on Ubuntu 24.04 the line is
`deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.com ubuntu24/$(ARCH)v3/`.
As root where `sudo` is not installed (Debian with a root password): the same lines without `sudo`; where `curl` is
missing, `apt-get install -y curl ca-certificates` first.

Manticore Search 32 (in the place of the packages of Manticore Software, `manticore-server` and the others, which it
conflicts with: the same service, ports and data directory `/var/lib/manticore`; the line 14:
`azsupport-manticore14 azsupport-manticore14-columnar`):

```
sudo apt-get install -y azsupport-manticore32 azsupport-manticore32-columnar
sudo systemctl enable --now manticore
```

The dictionaries of the lemmatizers (`lemmatize_en`, `lemmatize_ru`, `lemmatize_de`…), where a table wants them:
`sudo apt-get install -y azsupport-manticore-lemmatizer`.

The updates come with `apt-get upgrade`. To remove: `sudo apt-get remove -y azsupport-ffmpeg azsupport-imagemagick7`
(and `azsupport-manticore32-columnar azsupport-manticore32`, or those of 14, and `azsupport-manticore-lemmatizer`; the data in
`/var/lib/manticore` stays).

## A server with the line of before

The line `deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.dev noble v3`
(the suites `noble`, `jammy`, `trixie` and `bookworm`, the components `v3` and `v2`) keeps working: deb.azsupport.dev
sends to deb.azsupport.com, and the suites hold the same packages. The line of now in its place, at the same level, the
key the same:

```
l="$(sed -n -E 's/.*[ )](v[23])\/?$/\1/p' /etc/apt/sources.list.d/azsupport.list)"
echo "deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.com $(. /etc/os-release && echo "$ID${VERSION_ID%%.*}")/\$(ARCH)${l:-v3}/" | sudo tee /etc/apt/sources.list.d/azsupport.list
sudo apt-get update
```

The packages stay as they are; `apt-get upgrade` takes the next ones by the new line. `unattended-upgrades` told to take
them by `"azsupport:noble"` (`Allowed-Origins`) does not see the new line, whose suite is its directory: in
`Origins-Pattern`, `"origin=azsupport,codename=noble"` matches both.

## The key

`066D1CFEC0E3E3FA2CBA4B64261ACA1444125709` — `aZ <github@azsupport.com>`, RSA 4096:

```
gpg --show-keys /etc/apt/keyrings/azsupport.gpg
```

## Layout

```
<ubuntu24|ubuntu22|debian13|debian12>/<package>_<version>_amd64<v3|v2>.deb
<ubuntu24|ubuntu22|debian13|debian12>/amd64<v3|v2>/Packages(.gz, .xz), Release, InRelease, Release.gpg
dists/<noble|jammy|trixie|bookworm>/<v3|v2>/binary-amd64/Packages(.gz, .xz)
dists/<noble|jammy|trixie|bookworm>/Release, InRelease, Release.gpg
azsupport.gpg, azsupport.asc
```

The files of both levels of a system lie side by side, the level in their names (`_all<v3|v2>` for the dictionaries of
the lemmatizers, Architecture `all`). Each system and level has a flat repository of apt, which the line above reads; the
suites with the components `v3` and `v2`, for [the servers with the line of before](#a-server-with-the-line-of-before),
lead to the same files. The version before the newest stays beside it and in `Packages` until the next one. The files of each
system are its own builds (the versions end in `~ubuntu24.04`, `~ubuntu22.04`, `~debian13`, `~debian12`). A system and
level that ports has not published yet, and the site has not either, is left out with a warning.

## Credits and licenses

- This repository and the builds (the build of [azsupport/ports](https://github.com/azsupport/ports), `tools/ubuntu`):
  [aZsupport.com](https://azsupport.com): lease, setup and administration of FreeBSD and Linux dedicated web servers
  since 2004, with monthly managed support (24/7 monitoring, security patching, backups) for projects where
  downtime costs money.
- FFmpeg and ImageMagick: each under its own licence, in its package (`/usr/local/share/licenses/ffmpeg/`,
  `/usr/local/share/licenses/ImageMagick7/`); the libraries built into them (x264, dav1d, libheif...): each under its
  own, in `/usr/local/share/doc/<package>/licenses/<library>/` of every package that has the library inside; the
  note on the licence of FFmpeg is in [What is worse here](#what-is-worse-here).
- Manticore Search (GPL-3.0-or-later) and Manticore Columnar (Apache-2.0): in their packages
  (`/usr/local/share/licenses/manticore<line>/`, `/usr/local/share/licenses/manticore<line>-columnar/`), with the
  libraries built into them (`/usr/local/share/doc/<package>/licenses/<library>/`) and the crates of the embeddings
  (`crates.txt`).
- The dictionaries of the lemmatizers (`azsupport-manticore-lemmatizer`): de, en and ru — the AOT dictionaries of
  Alexey Sokirko and others ([sokirko74/aot](https://github.com/sokirko74/aot)), LGPL-2.1; uk — LGPL-2.1-or-later; in
  the package (`/usr/local/share/licenses/manticore-lemmatizer/`).
- The letters of the pictures: outlines of Inter Display of the [Inter](https://github.com/rsms/inter) project, SIL Open Font License 1.1
  ([the licence](tools/glyphs-OFL.txt)).
- The files of this repository written for it: BSD-2-Clause, see [LICENSE](LICENSE).
