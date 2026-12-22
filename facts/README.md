# facts: what the page counts, and how to repeat it

**English** · [Русский](README.ru.md)

Every number of [README.md](../README.md) comes from the tables of this directory; scripts of this repository make the tables, the
pictures and the numbers of the page. Nothing here is typed by hand but the words that say what a CVE is and why it does not apply.

## Repeat it

| What | How |
|---|---|
| The counts of the open CVEs of Debian | `python3 -I tools/check-cve.py debian-12` counts them again from the public [tracker](https://security-tracker.debian.org/tracker/data/json) and the libraries of [elf.tsv](elf.tsv) |
| Those of Ubuntu | `python3 -I tools/check-cve.py ubuntu-24.04` holds each line against the record of [Canonical](https://github.com/canonical/ubuntu-security-notices) it is from |
| What is installed, loaded, read and refused; the services; the versions | the workflow [measure.yml](../.github/workflows/measure.yml) (`parts=facts`) in clean containers of the four systems, on machines of GitHub; the scripts are in [tools/measure](../tools/measure/), then `python3 -I tools/facts.py take <run>` |
| Time and size at the same quality, speed, memory | the same workflow, `parts=speed` and `parts=encode`: [the results and the commands](speed.md) |
| The pictures and the numbers of the page | `python3 -I tools/charts.py`, `python3 -I tools/tables.py`; with `--check` they say whether the page is as the tables are |

When and on what: [systems.tsv](systems.tsv) (the image, the processor, the versions and the run of each part of each system),
[cve/points.tsv](cve/points.tsv) (the day and the exact state of the data the CVEs were counted from, and the builds of our packages).

## The CVEs

A CVE counts as open for `ffmpeg` and `imagemagick` of a distribution when its own data say so for one of the source packages the two
programs load, each CVE once:

- Ubuntu: fixed only for the subscribers of Ubuntu Pro (`pro`), or fixed nowhere and called affected by Ubuntu (`vulnerable`). Those Ubuntu
  has not evaluated yet (`not-evaluated`) are counted apart;
- Debian: `open` in the release by its security tracker, but for those it marks `unimportant`: by its judgement they do not affect the packages it has
  built. The page has them in the table of Debian, beyond the count.

Ours are in [cve/azsupport.tsv](cve/azsupport.tsv): the libraries of the system that our programs load with the lines of the distribution as they
are; what is inside the programs by the tracker of Debian for its unstable, which has the same upstream versions, and those marked
`unimportant` count too. A CVE is closed there only by a reason that stands in the table with its proof: the version has the fix, a patch of
ours, or it does not concern this build. One that nobody has looked at yet counts as open.

The two counts differ in one thing. That of a distribution is its own, by the source package: neither it nor we have looked whether each of
those CVEs can be reached through `ffmpeg` or ImageMagick. Of ours each has been looked at. Without that judgement - with every CVE of
which we say that it does not concern this build counted as open - ours on Ubuntu 24.04 would be <!--n:ours_unjudged-->94<!--/n--> and not <!--n:ours_2404-->53<!--/n-->, against <!--n:theirs_2404-->522<!--/n-->.

The first picture of the page and the table under it count without glibc, the library of the system that both sides load: the same file with the
same open CVEs, [one by one](cve/glibc.md). "The rest are closed" stands there only as long as every known CVE of what our packages hold or bring has
its line and its reason in [cve/azsupport.tsv](cve/azsupport.tsv).

| Table | What it has |
|---|---|
| [cve/ubuntu-22.04.tsv](cve/ubuntu-22.04.tsv), [ubuntu-24.04](cve/ubuntu-24.04.tsv), [debian-12](cve/debian-12.tsv), [debian-13](cve/debian-13.tsv) | the CVEs of the distribution: the program, the source package, its version, the state, the version of Pro with the fix, the mark (the priority of Ubuntu; `unimportant`, `ignored`, `postponed`, `no-dsa` of Debian), the page of the CVE, the notice |
| [cve/azsupport.tsv](cve/azsupport.tsv) | those of our packages, open and closed: how, why, the page of the CVE, the proof |
| [cve/glibc.md](cve/glibc.md), [glibc.tsv](cve/glibc.tsv) | every open CVE of glibc |
| [cve/left.tsv](cve/left.tsv) | what is open on our side, by library |
| [cve/extra.tsv](cve/extra.tsv) | the cross-check: what the tracker of a distribution does not count, and the data of others find in the same version. In no count |

## The measurements

The libraries of the page are the projects of others whose code `ffmpeg` and ImageMagick load or have inside, by the source packages, each
once: of the distribution from [elf.tsv](elf.tsv), of ours from there and from [inside.tsv](inside.tsv), for a library that is built in is code of
others all the same. The libraries and the modules of the two programs themselves are not counted. The space is that of
[install.tsv](install.tsv): the `Installed-Size` of everything that `apt-get install` of the two brings to a clean system, with the packages it
recommends, as apt does it by default, and without them.

| Table | What it has |
|---|---|
| [systems.tsv](systems.tsv) | the machine, the image, the day, the run and the versions of each part |
| [versions.tsv](versions.tsv) | the version apt offers, the day of its changelog, the archives it is in |
| [install.tsv](install.tsv) | what `apt-get install` of a package brings: how many packages, bytes to download, KB on the disk, with and without the recommended ones |
| [elf.tsv](elf.tsv) | every program, library and module that `ffmpeg` and ImageMagick load, with its package and what `readelf` says: PIE, RELRO, BIND_NOW, the stack protector, how many functions of `_FORTIFY_SOURCE`, CET, the run path |
| [calls.tsv](calls.tsv) | the functions of the system our programs call |
| [formats.tsv](formats.tsv) | what the programs read and write by their own lists |
| [uploads.tsv](uploads.tsv) | files that are not what their name says: the command and what came of it. [What each file is](../tools/measure/uploads.py) |
| [playback.tsv](playback.tsv) | the pixel format of a video made from a source in 10 bits, 4:2:2, 4:4:4 or the full range, and whether phones and Safari play it |
| [speed.tsv](speed.tsv), [images.tsv](images.tsv), [videos.tsv](videos.tsv), [inputs.tsv](inputs.tsv) | every round, every file with its time and its quality, the pictures and the clips: [speed.md](speed.md) |
| [inside.tsv](inside.tsv) | the libraries inside our programs: version, file of the release, SHA-256 |
| [checks.tsv](checks.tsv) | how many checks each published build passed, and the run that built and tested it; [what is checked of Manticore](manticore-checks.md). The tests themselves are in a closed repository |
| [manticore.tsv](manticore.tsv), [manticore-elf.tsv](manticore-elf.tsv), [manticore-service.tsv](manticore-service.tsv), [manticore-image.tsv](manticore-image.tsv) | the packages of Manticore Search: sizes, `readelf`, the service as it is installed, the Docker image |

## The pictures on another page

`python3 -I tools/charts.py --out <directory>` draws the same pictures from the same tables, in
English and Russian, one file for a wide page and a phone, a light page and a dark one; `python3 -I tools/facts.py numbers` gives every number of the page as a line
`key<TAB>English<TAB>Russian`. Another page takes both and stays true when the tables change.

© [aZsupport.com](https://azsupport.com)
