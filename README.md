# deb.azsupport.dev

**English** · [Русский](README.ru.md)

**FFmpeg 9.1 and ImageMagick 7 for Ubuntu 24.04 and 22.04 and Debian 13 and 12: current, hardened, limited to the
formats a site needs, updated with `apt upgrade`.**

Not affiliated with Canonical, the Debian Project, FFmpeg or ImageMagick. Provided as is, without warranty, by [aZsupport.com](https://azsupport.com).

## Contents

- [Why](#why)
- [What you get](#what-you-get)
- [The packages](#the-packages)
- [Install](#install)
- [The key](#the-key)
- [Layout](#layout)
- [Credits and licenses](#credits-and-licenses)

## Why

On Ubuntu, `ffmpeg` and `imagemagick` are in universe: a free `apt upgrade` brings them no security fixes, Ubuntu
gives those to the subscribers of Ubuntu Pro only. By Ubuntu's own data (its security notices, USN, and its CVE records, OSV and VEX), counted on <!--n:ubuntu_day-->07.12.2026<!--/n-->:

| What | Ubuntu 22.04 | Ubuntu 24.04 |
|---|---|---|
| ffmpeg | 4.4.2, the last free update of 19.05.2022 | 6.1.1, no free update since its package of 05.04.2024 |
| ImageMagick | 6.9.11-60, no ImageMagick 7 | 6.9.12-98, no ImageMagick 7 |
| CVEs Ubuntu has fixed, open without Pro (ffmpeg, ImageMagick and the libraries they load) | <!--n:ubuntu_2204-->352<!--/n--> | <!--n:ubuntu_2404-->327<!--/n--> |
| CVEs vulnerable by Ubuntu and fixed nowhere, not even in Pro | <!--n:ubuntu_2204_vuln-->157<!--/n--> | <!--n:ubuntu_2404_vuln-->179<!--/n--> |
| **CVEs open without Pro in all** | **<!--n:ubuntu_2204_open-->506<!--/n-->** | **<!--n:ubuntu_2404_open-->505<!--/n-->** |
| CVEs Ubuntu has not evaluated yet (needs-triage) | <!--n:ubuntu_2204_triage-->273<!--/n--> | <!--n:ubuntu_2404_triage-->262<!--/n--> |
| More CVEs, not counted by Ubuntu's tracker: Debian's data or the CVE record show this version affected (our cross-check) | <!--n:ubuntu_2204_extra-->3<!--/n--> (and possibly <!--n:ubuntu_2204_extra_possible-->43<!--/n--> more) | <!--n:ubuntu_2404_extra-->30<!--/n--> (and possibly <!--n:ubuntu_2404_extra_possible-->43<!--/n--> more) |

On Debian, `ffmpeg` and `imagemagick` are in main, but the security tracker of Debian keeps many of their
vulnerabilities open in a release: no fixed version for it at all. By the tracker, counted on <!--n:debian_day-->07.12.2026<!--/n-->:

| What | Debian 12 | Debian 13 |
|---|---|---|
| ffmpeg | 5.1.9 | 7.1.5 |
| ImageMagick | 6.9.11-60, no ImageMagick 7 | 7.1.1-43 |
| CVEs open in the release, with no fix at all (ffmpeg, ImageMagick and the libraries they load) | <!--n:debian_12-->664<!--/n--> | <!--n:debian_13-->359<!--/n--> |
| More CVEs, not counted by Debian's tracker: Ubuntu's data or the CVE record show this version affected (our cross-check) | <!--n:debian_12_extra-->1<!--/n--> (and possibly <!--n:debian_12_extra_possible-->29<!--/n--> more) | <!--n:debian_13_extra-->2<!--/n--> (and possibly <!--n:debian_13_extra_possible-->19<!--/n--> more) |

The last row of each table is our cross-check, counted apart from the rows above and never added to them: CVEs of
the same source packages that the tracker of the distribution has no entry for in that release (or calls not
affecting it), which the other distribution (Debian for Ubuntu, Ubuntu for Debian) finds in the same upstream
version, or whose record in the CVE List covers that version. "Possibly" are those the data cannot settle: no
versions in the record, a bound in another line of versions, or sources that disagree.

A server that turns uploaded files into video and pictures also needs fewer formats, not more: the ffmpeg of Ubuntu
reads 341 (22.04) and 367 (24.04) formats and speaks 35 and 40 network protocols; its ImageMagick opens SVG, MSL
scripts and the text files of the server (`text:`), and on 24.04 PostScript through Ghostscript.

## What you get

| What | In detail |
|---|---|
| **Current** | FFmpeg 9.1 and ImageMagick 7.1.2, and their libraries current too (libheif, libde265, dav1d, SVT-AV1, x264, FreeType, libpng, libwebp, ...), all inside the programs: of the system ffmpeg takes only libc, libm and zlib |
| **Hardened** | PIE, full RELRO (BIND_NOW), `_FORTIFY_SOURCE=2`, the stack protector and the stack clash protection in every program; the ffmpeg of Ubuntu 24.04 loads 215 libraries, 80 of them without BIND_NOW, its ImageMagick 232 libraries and modules, 164 without |
| **Only what a site needs** | ffmpeg: a short list of formats and decoders, the protocols `file` and `pipe` only; ImageMagick: JPEG, PNG, WebP, GIF, BMP, HEIC and AVIF, and a policy that refuses the rest (SVG, PDF, PostScript, MSL, TIFF, `text:`, URLs, `@` files) |
| **Lighter JPEG** | ImageMagick and an own JPEG encoder of ffmpeg on mozjpeg: at the same quality a file is 6.5% smaller than with libjpeg-turbo (the median of 24 photos); the accurate DCT at any quality; a thumbnail straight from the frame of a video, compressed once and in its colours |
| **Plays everywhere** | H.264 always 8-bit 4:2:0 in the limited range, which phones and Safari play, also from a 10-bit or 4:2:2 source |
| **NVIDIA** | NVENC (H.264, HEVC, AV1), NVDEC and the CUDA filters with a driver 530.41 or newer; without a GPU ffmpeg works as usual |
| **Tested** | the tests of the FreeBSD packages of [azsupport/ports](https://github.com/azsupport/ports), about 200 checks of ffmpeg and 80 of ImageMagick, on all eight builds (four releases, two processor levels) |
| **Updated by apt** | the repository is made anew right after each build and comes with `apt upgrade`; the version before the newest stays in the pool for a way back |

FFmpeg is built with the AAC encoder `libfdk_aac` (`--enable-nonfree`): FFmpeg calls such a build unredistributable;
it is here on the owner's responsibility until the nonfree part goes, as its package for FreeBSD in
[azsupport/ports](https://github.com/azsupport/ports#a-server-of-the-repository-az).

## The packages

The apt repository of azsupport for Ubuntu 24.04 (noble) and 22.04 (jammy) and for Debian 13 (trixie) and 12
(bookworm), amd64:

- `azsupport-ffmpeg` — FFmpeg 9.1 (`/usr/local/bin/ffmpeg`, `ffprobe`), with the NVIDIA codecs and CUDA filters;
- `azsupport-imagemagick7` — ImageMagick 7 (`/usr/local/bin/magick` and `convert`, `identify`…), with a strict policy;
- `azsupport-manticore32` and `azsupport-manticore14` — Manticore Search 32 (the current line) and 14 (the last release of
  the line 14), one of the two (`/usr/local/bin/searchd`, `indexer`, `indextool`…), with Galera replication, the systemd
  services `manticore` and `manticore@<name>`, the config `/usr/local/etc/manticore.conf` on 127.0.0.1;
- `azsupport-manticore32-columnar` and `azsupport-manticore14-columnar` — their columnar storage, secondary indexes and
  vector search (KNN, embeddings).

They are built by [azsupport/ports](https://github.com/azsupport/ports) (`tools/ubuntu/`, the workflow
`ubuntu.yml`: the versions, patches and options of its FreeBSD packages, the libraries inside the programs) and
published in its releases `azsupport-<ubuntu24|ubuntu22|debian13|debian12>-amd64<v3|v2>` (each built on its release); this
repository makes the apt repository of them
(`tools/build.sh`, the workflow `apt.yml`, on GitHub Pages: run right after each new build, and by an hourly
schedule, which GitHub runs every few hours).

## Install

The level of the processor:

```
/lib64/ld-linux-x86-64.so.2 --help | grep supported
```

`x86-64-v3` (or `x86-64-v4`) — the component `v3`; only `x86-64-v2` — `v2`. A package of the wrong level refuses to
install.

```
sudo install -d -m 0755 /etc/apt/keyrings
sudo curl -fsSL -o /etc/apt/keyrings/azsupport.gpg https://deb.azsupport.dev/azsupport.gpg
echo "deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.dev $(. /etc/os-release && echo $VERSION_CODENAME) v3" | sudo tee /etc/apt/sources.list.d/azsupport.list
sudo apt-get update
sudo apt-get install -y azsupport-ffmpeg azsupport-imagemagick7
```

The release (`noble`, `jammy`, `trixie`, `bookworm`) is that of `/etc/os-release`. As root where `sudo` is not installed
(Debian with a root password): the same lines without `sudo`; where `curl` is missing,
`apt-get install -y curl ca-certificates` first.

Manticore Search 32 (in the place of the packages of Manticore Software, `manticore-server` and the others, which it
conflicts with: the same service, ports and data directory `/var/lib/manticore`; the line 14:
`azsupport-manticore14 azsupport-manticore14-columnar`):

```
sudo apt-get install -y azsupport-manticore32 azsupport-manticore32-columnar
sudo systemctl enable --now manticore
```

The updates come with `apt-get upgrade`. To remove: `sudo apt-get remove -y azsupport-ffmpeg azsupport-imagemagick7`
(and `azsupport-manticore32-columnar azsupport-manticore32`, or those of 14; the data in `/var/lib/manticore` stays).

## The key

`066D1CFEC0E3E3FA2CBA4B64261ACA1444125709` — `aZ <github@azsupport.com>`, RSA 4096:

```
gpg --show-keys /etc/apt/keyrings/azsupport.gpg
```

## Layout

```
pool/<v3|v2>/a/<package>/<package>_<version>_amd64.deb
dists/<noble|jammy|trixie|bookworm>/<v3|v2>/binary-amd64/Packages(.gz, .xz)
dists/<noble|jammy|trixie|bookworm>/Release, InRelease, Release.gpg
azsupport.gpg, azsupport.asc
```

The version before the newest stays in the pool and in `Packages` until the next one. The files of each suite are
its own builds (the versions end in `~ubuntu24.04`, `~ubuntu22.04`, `~debian13`, `~debian12`). A suite and level
that ports has not published yet, and the site has not either, is left out with a warning.

## Credits and licenses

- This repository and the builds (the build of [azsupport/ports](https://github.com/azsupport/ports), `tools/ubuntu`):
  [aZsupport.com](https://azsupport.com): lease, setup and administration of FreeBSD and Linux dedicated web servers
  since 2004, with monthly managed support (24/7 monitoring, security patching, backups) for projects where
  downtime costs money.
- FFmpeg and ImageMagick: each under its own licence, in its package (`/usr/local/share/licenses/ffmpeg/`,
  `/usr/local/share/licenses/ImageMagick7/`); the libraries built into them (x264, dav1d, libheif...): each under its
  own, in `/usr/local/share/doc/<package>/licenses/<library>/` of every package that has the library inside; the
  note on the licence of FFmpeg is in [What you get](#what-you-get).
- The files of this repository written for it: BSD-2-Clause, see [LICENSE](LICENSE).
