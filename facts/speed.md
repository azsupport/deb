# Time, size and memory

**English** · [Русский](speed.ru.md)

The programs of the distribution against ours, in turn, on one machine of GitHub for each system, in a clean container of it with every update ([measure.yml](../.github/workflows/measure.yml)). Ours are the packages for x86-64-v3, as the installation takes them on such a processor. First the distribution, then ours; a number alone is the same on both sides.

| System | Table | Machine | Measured | Run |
|---|---|---|---|---|
| Ubuntu 22.04 | the same quality | Intel Xeon 6973P-C, 4 threads | 2026-12-23 01:53 UTC | [51219525710](https://github.com/azsupport/deb/actions/runs/51219525710) |
| Ubuntu 22.04 | the same command | Intel Xeon 6973P-C, 4 threads | 2026-12-23 01:55 UTC | [51219525710](https://github.com/azsupport/deb/actions/runs/51219525710) |
| Ubuntu 24.04 | the same quality | AMD EPYC 9V45 96-Core Processor, 4 threads | 2026-12-23 01:56 UTC | [51219525710](https://github.com/azsupport/deb/actions/runs/51219525710) |
| Ubuntu 24.04 | the same command | AMD EPYC 7763 64-Core Processor, 4 threads | 2026-12-23 01:54 UTC | [51219525710](https://github.com/azsupport/deb/actions/runs/51219525710) |
| Debian 12 | the same quality | AMD EPYC 9V45 96-Core Processor, 4 threads | 2026-12-23 01:55 UTC | [51219525710](https://github.com/azsupport/deb/actions/runs/51219525710) |
| Debian 12 | the same command | AMD EPYC 9V74 80-Core Processor, 4 threads | 2026-12-23 01:56 UTC | [51219525710](https://github.com/azsupport/deb/actions/runs/51219525710) |
| Debian 13 | the same quality | AMD EPYC 9V74 80-Core Processor, 4 threads | 2026-12-23 01:55 UTC | [51219525710](https://github.com/azsupport/deb/actions/runs/51219525710) |
| Debian 13 | the same command | AMD EPYC 7763 64-Core Processor, 4 threads | 2026-12-23 01:53 UTC | [51219525710](https://github.com/azsupport/deb/actions/runs/51219525710) |

## Time and size at the same quality

The pictures of the page and the last three lines of its table of other work. Both numbers are of one job ([encode.py](../tools/measure/encode.py)): every file is made several times, the two sides in turn, and its time is the median; its quality is measured afterwards, on one machine with one decoder ([score.py](../tools/measure/score.py)). The size and the time at a quality lie between the two files next to it.

- Photos: the 24 of the Kodak suite, 768×512, the mean of one. The quality: [SSIMULACRA2](https://github.com/cloudinary/ssimulacra2) 70 of 100, high: with no original beside it the loss is not noticed.
- Videos: 100 frames of 1080p of pedestrian_area, tractor and crowd_run of Xiph.org, ten seconds in all, encoded from copies without loss. The quality: [VMAF](https://github.com/Netflix/vmaf) 90; its scale goes [from 20, bad, to 100, excellent](https://medium.com/netflix-techblog/vmaf-the-journey-continues-44b51ee9ed12).
- WebP: at `-quality 75`, where the two sides write the same file. ImageMagick of Ubuntu 24.04 writes every WebP at it, whatever `-quality` says.
- AV1: SVT-AV1 at `-preset 8` on both sides. Ubuntu 22.04 has none: its libaom there, `-cpu-used 8 -row-mt 1`, the fastest its good mode goes.

| Format | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| JPEG | 57 KB, 18 ms → 49 KB, 44 ms | 57 KB, 21 ms → 49 KB, 44 ms | 57 KB, 16 ms → 49 KB, 43 ms | 57 KB, 17 ms → 49 KB, 51 ms |
| WebP | 49 KB, 46 ms → 49 KB, 48 ms | 49 KB, 46 ms → 49 KB, 49 ms | 49 KB, 42 ms → 49 KB, 45 ms | 49 KB, 47 ms → 49 KB, 50 ms |
| AVIF | 44 KB, 499 ms → 54 KB, 52 ms | 45 KB, 123 ms → 54 KB, 43 ms | 46 KB, 131 ms → 54 KB, 34 ms | 45 KB, 135 ms → 54 KB, 42 ms |
| H.264, `-preset medium` | 8.3 MB, 18.9 s → 8.3 MB, 19.1 s | 8.3 MB, 17.0 s → 8.3 MB, 16.8 s | 8.3 MB, 14.9 s | 8.3 MB, 18.3 s → 8.3 MB, 18.8 s |
| AV1 | 6.4 MB, 87.0 s → 6.9 MB, 15.1 s | 5.9 MB, 24.9 s → 6.9 MB, 13.0 s | 5.9 MB, 23.2 s → 6.9 MB, 13.2 s | 6.4 MB, 23.2 s → 6.9 MB, 16.0 s |
| AV1, ours at `-preset 6` | 6.4 MB, 87.0 s → 6.0 MB, 22.2 s | 5.9 MB, 24.9 s → 6.0 MB, 18.2 s | 5.9 MB, 23.2 s → 6.0 MB, 19.3 s | 6.4 MB, 23.2 s → 6.0 MB, 24.9 s |

The encoders of the distribution: Ubuntu 22.04 — libx264-163 0.163.3060, libaom3 3.3.0, libwebp7 1.2.2, libjpeg-turbo8 2.1.2; Ubuntu 24.04 — libx264-164 0.164.3108, libsvtav1enc1d1 1.7.0, libaom3 3.8.2, libwebp7 1.3.2, libjpeg-turbo8 2.1.5; Debian 12 — libx264-164 0.164.3095, libsvtav1enc1 1.4.1, libaom3 3.6.0, libwebp7 1.2.4, libjpeg62-turbo 2.1.5; Debian 13 — libx264-164 0.164.3108, libsvtav1enc2 2.3.0, libaom3 3.12.1, libwebp7 1.5.0, libjpeg62-turbo 2.1.5.

Ours: x264, SVT-AV1 (video and AVIF), libwebp and mozjpeg of [inside.tsv](inside.tsv), the same on every system.

## The same command

What a server waits for, [speed.py](../tools/measure/speed.py): the same command of both sides. Of JPEG, AVIF and AV1 the two have another encoder, and the same setting is not the same quality: for those the table above. The large photo has 9.4 megapixels (4608×2048) and becomes 1280 px wide; the video is 12 seconds of 1080p; the thumbnails are 24 photos of 768×512, a program for each, one after the other.

### Time

From the start of the program to its end, the median of the rounds.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 24 ms → 0.8 ms | 47 ms → 1.5 ms | 58 ms → 1.5 ms | 61 ms → 1.5 ms |
| ImageMagick starts | 2.5 ms → 2.0 ms | 4.8 ms → 3.8 ms | 4.8 ms → 3.5 ms | 3.4 ms → 3.5 ms |
| large photo to JPEG, 360 px | 190 ms → 203 ms | 220 ms → 300 ms | 285 ms → 255 ms | 367 ms → 311 ms |
| large photo to JPEG | 210 ms → 330 ms | 237 ms → 477 ms | 321 ms → 395 ms | 262 ms → 481 ms |
| large photo to WebP | 261 ms → 309 ms | 313 ms → 447 ms | 381 ms → 371 ms | 333 ms → 449 ms |
| large photo to AVIF | 1.3 s → 291 ms | 576 ms → 407 ms | 613 ms → 341 ms | 585 ms → 415 ms |
| photo HEIC to JPEG | 741 ms → 669 ms | does not open it → 937 ms | 935 ms → 755 ms | 769 ms → 925 ms |
| 24 thumbnails in JPEG | 385 ms → 871 ms | 532 ms → 1.3 s | 605 ms → 1.1 s | 584 ms → 1.3 s |
| frame of a video to JPEG | 266 ms → 259 ms | 365 ms → 339 ms | 315 ms → 289 ms | 380 ms → 334 ms |
| video to H.264, 720p | 7.4 s | 9.5 s | 7.5 s | 9.3 s → 9.4 s |
| video to H.264, 1080p | 14.7 s → 14.9 s | 18.8 s → 19.0 s | 14.5 s → 14.8 s | 17.8 s → 18.2 s |
| video to AV1, 720p | 45.5 s → 5.6 s | 19.8 s → 7.3 s | 16.3 s → 6.5 s | 12.9 s → 7.9 s |
| the same with `libheif-plugin-libde265` |  | 895 ms → 981 ms |  |  |

### Time of the processor

All threads together: what the work costs a server that has more to do. Our ImageMagick works in one thread.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 24 ms → 0.8 ms | 47 ms → 1.4 ms | 58 ms → 1.4 ms | 61 ms → 1.4 ms |
| ImageMagick starts | 2.5 ms → 1.9 ms | 4.7 ms → 3.7 ms | 4.7 ms → 3.4 ms | 3.3 ms → 3.4 ms |
| large photo to JPEG, 360 px | 286 ms → 202 ms | 376 ms → 297 ms | 285 ms → 254 ms | 381 ms → 311 ms |
| large photo to JPEG | 476 ms → 330 ms | 637 ms → 471 ms | 320 ms → 394 ms | 549 ms → 479 ms |
| large photo to WebP | 523 ms → 304 ms | 712 ms → 442 ms | 380 ms → 368 ms | 610 ms → 447 ms |
| large photo to AVIF | 3.6 s → 300 ms | 1.4 s → 431 ms | 1.0 s → 354 ms | 1.3 s → 440 ms |
| photo HEIC to JPEG | 1.1 s → 669 ms | does not open it → 940 ms | 935 ms → 761 ms | 1.1 s → 930 ms |
| 24 thumbnails in JPEG | 854 ms → 811 ms | 1.2 s | 593 ms → 1.0 s | 807 ms → 1.2 s |
| frame of a video to JPEG | 806 ms → 769 ms | 1.1 s → 1.0 s | 926 ms → 864 ms | 1.1 s → 1.0 s |
| video to H.264, 720p | 27.8 s → 28.0 s | 36.1 s → 35.8 s | 28.3 s → 28.4 s | 35.4 s → 35.6 s |
| video to H.264, 1080p | 55.1 s → 56.1 s | 71.1 s → 71.6 s | 54.3 s → 55.2 s | 67.5 s → 68.8 s |
| video to AV1, 720p | 145.7 s → 18.7 s | 70.7 s → 25.0 s | 58.3 s → 22.0 s | 44.9 s → 27.3 s |
| the same with `libheif-plugin-libde265` |  | 1.3 s → 944 ms |  |  |

### Memory

The most the program held at once.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 45 MB → 5 MB | 50 MB → 5 MB | 50 MB → 5 MB | 53 MB → 5 MB |
| ImageMagick starts | 10 MB → 12 MB | 11 MB | 10 MB → 11 MB | 9 MB → 11 MB |
| large photo to JPEG, 360 px | 89 MB → 130 MB | 89 MB → 130 MB | 89 MB → 130 MB | 68 MB → 130 MB |
| large photo to JPEG | 108 MB → 159 MB | 109 MB → 159 MB | 109 MB → 159 MB | 83 MB → 159 MB |
| large photo to WebP | 109 MB → 159 MB | 109 MB → 159 MB | 108 MB → 159 MB | 83 MB → 159 MB |
| large photo to AVIF | 205 MB → 159 MB | 109 MB → 159 MB | 108 MB → 159 MB | 83 MB → 159 MB |
| photo HEIC to JPEG | 144 MB → 175 MB | does not open it → 175 MB | 161 MB → 175 MB | 112 MB → 175 MB |
| 24 thumbnails in JPEG | 17 MB → 23 MB | 18 MB → 22 MB | 17 MB → 23 MB | 14 MB → 22 MB |
| frame of a video to JPEG | 105 MB → 71 MB | 116 MB → 71 MB | 115 MB → 71 MB | 130 MB → 71 MB |
| video to H.264, 720p | 345 MB → 304 MB | 355 MB → 297 MB | 356 MB → 304 MB | 385 MB → 297 MB |
| video to H.264, 1080p | 611 MB → 553 MB | 603 MB → 537 MB | 621 MB → 554 MB | 654 MB → 536 MB |
| video to AV1, 720p | 355 MB → 486 MB | 619 MB → 468 MB | 472 MB → 490 MB | 674 MB → 466 MB |
| the same with `libheif-plugin-libde265` |  | 130 MB → 175 MB |  |  |

### The spread of the rounds

The longest less the shortest, in % of the median; in brackets how many rounds.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 3% (30) → 12% (30) | 8% (30) → 20% (30) | 5% (30) → 20% (30) | 6% (30) → 24% (30) |
| ImageMagick starts | 7% (30) → 22% (30) | 14% (30) → 14% (30) | 20% (30) → 15% (30) | 7% (30) → 9% (30) |
| large photo to JPEG, 360 px | 11% (9) → 11% (9) | 2% (9) → 2% (9) | 1% (9) → 2% (9) | 2% (9) → 4% (9) |
| large photo to JPEG | 12% (9) → 12% (9) | 12% (9) → 4% (9) | 25% (9) → 36% (9) | 4% (9) → 3% (9) |
| large photo to WebP | 4% (9) → 24% (9) | 6% (9) → 3% (9) | 3% (9) → 26% (9) | 107% (9) → 1% (9) |
| large photo to AVIF | 13% (5) → 12% (5) | 2% (5) → 2% (5) | 1% (5) → 2% (5) | 1% (5) → 1% (5) |
| photo HEIC to JPEG | 2% (5) → 3% (5) | — → 1% (5) | 1% (5) → 1% (5) | 1% (5) → 1% (5) |
| 24 thumbnails in JPEG | 3% (9) → 3% (9) | 5% (9) → 3% (9) | 82% (9) → 23% (9) | 1% (9) → 4% (9) |
| frame of a video to JPEG | 25% (15) → 14% (15) | 5% (15) → 7% (15) | 6% (15) → 13% (15) | 8% (15) → 6% (15) |
| video to H.264, 720p | 4% (5) → 3% (5) | 3% (5) → 1% (5) | 1% (5) → 1% (5) | 1% (5) → 1% (5) |
| video to H.264, 1080p | 3% (5) → 3% (5) | 1% (5) → 2% (5) | 1% (5) → 2% (5) | 1% (5) → 1% (5) |
| video to AV1, 720p | 2% (5) → 8% (5) | 3% (5) → 1% (5) | 2% (5) → 1% (5) | 1% (5) → 1% (5) |
| the same with `libheif-plugin-libde265` |  | 1% (5) → 0% (5) |  |  |

### The commands

```
/usr/local/bin/ffmpeg -hide_banner -version
/usr/local/bin/magick -version
/usr/local/bin/magick photo.jpg -resize 360x -strip -quality 85 azsupport.jpg
/usr/local/bin/magick photo.jpg -resize 1280x -strip -quality 85 azsupport.jpg
/usr/local/bin/magick photo.jpg -resize 1280x -strip -quality 75 azsupport.webp
/usr/local/bin/magick photo.jpg -resize 1280x -strip -quality 60 azsupport.avif
/usr/local/bin/magick photo.heic -resize 1280x -strip -quality 85 azsupport.jpg
/usr/local/bin/magick 01.jpg -resize 360x -strip -quality 85 azsupport.jpg (and 23 more)
/usr/local/bin/ffmpeg -nostdin -hide_banner -loglevel error -y -ss 2 -i upload.mp4 -frames:v 1 -vf scale=640:-2 -q:v 3 -update 1 azsupport.jpg
/usr/local/bin/ffmpeg -nostdin -hide_banner -loglevel error -y -i upload.mp4 -vf scale=-2:720 -c:v libx264 -preset medium -crf 23 -an azsupport.mp4
/usr/local/bin/ffmpeg -nostdin -hide_banner -loglevel error -y -i upload.mp4 -c:v libx264 -preset medium -crf 23 -an azsupport.mp4
/usr/local/bin/ffmpeg -nostdin -hide_banner -loglevel error -y -i upload.mp4 -vf scale=-2:720 -c:v libsvtav1 -preset 8 -crf 35 -an azsupport.mp4
```

The other side is the same with `/usr/bin` (`convert` where it is ImageMagick 6); but AV1 on Ubuntu 22.04: `-c:v libaom-av1 -cpu-used 8 -row-mt 1 -b:v 0 -crf 35`.

Every round: [speed.tsv](speed.tsv); every file, its time and its quality: [images.tsv](images.tsv), [videos.tsv](videos.tsv); the pictures and the videos: [inputs.tsv](inputs.tsv).

© [aZsupport.com](https://azsupport.com)
