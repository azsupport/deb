# Time, size and memory

**English** · [Русский](speed.ru.md)

The programs of the distribution against ours, in turn, on one machine of GitHub for each system, in a clean container of it with every update ([measure.yml](../.github/workflows/measure.yml)). Ours are the packages for x86-64-v3, as the installation takes them on such a processor. First the distribution, then ours; a number alone is the same on both sides.

| System | Table | Machine | Measured | Run |
|---|---|---|---|---|
| Ubuntu 22.04 | the same quality | Intel Xeon 6975P-C, 4 threads | 2026-12-22 20:03 UTC | [51155664971](https://github.com/azsupport/deb/actions/runs/51155664971) |
| Ubuntu 22.04 | the same command | AMD EPYC 9V74 80-Core Processor, 4 threads | 2026-12-22 20:05 UTC | [51155664971](https://github.com/azsupport/deb/actions/runs/51155664971) |
| Ubuntu 24.04 | the same quality | AMD EPYC 7763 64-Core Processor, 4 threads | 2026-12-22 20:02 UTC | [51155664971](https://github.com/azsupport/deb/actions/runs/51155664971) |
| Ubuntu 24.04 | the same command | INTEL XEON PLATINUM 8573C, 4 threads | 2026-12-22 20:02 UTC | [51155664971](https://github.com/azsupport/deb/actions/runs/51155664971) |
| Debian 12 | the same quality | AMD EPYC 9V74 80-Core Processor, 4 threads | 2026-12-22 20:02 UTC | [51155664971](https://github.com/azsupport/deb/actions/runs/51155664971) |
| Debian 12 | the same command | AMD EPYC 9V45 96-Core Processor, 4 threads | 2026-12-22 20:02 UTC | [51155664971](https://github.com/azsupport/deb/actions/runs/51155664971) |
| Debian 13 | the same quality | INTEL XEON PLATINUM 8573C, 4 threads | 2026-12-22 20:03 UTC | [51155664971](https://github.com/azsupport/deb/actions/runs/51155664971) |
| Debian 13 | the same command | AMD EPYC 7763 64-Core Processor, 4 threads | 2026-12-22 20:02 UTC | [51155664971](https://github.com/azsupport/deb/actions/runs/51155664971) |

## Time and size at the same quality

The pictures of the page and the last three lines of its table of other work. Both numbers are of one job ([encode.py](../tools/measure/encode.py)): every file is made several times, the two sides in turn, and its time is the median; its quality is measured afterwards, on one machine with one decoder ([score.py](../tools/measure/score.py)). The size and the time at a quality lie between the two files next to it.

- Photos: the 24 of the Kodak suite, 768×512, the mean of one. The quality: [SSIMULACRA2](https://github.com/cloudinary/ssimulacra2) 70 of 100, high: with no original beside it the loss is not noticed.
- Videos: 100 frames of 1080p of pedestrian_area, tractor and crowd_run of Xiph.org, ten seconds in all, encoded from copies without loss. The quality: [VMAF](https://github.com/Netflix/vmaf) 90; its scale goes [from 20, bad, to 100, excellent](https://medium.com/netflix-techblog/vmaf-the-journey-continues-44b51ee9ed12).
- WebP: at `-quality 75`, where the two sides write the same file. ImageMagick of Ubuntu 24.04 writes every WebP at it, whatever `-quality` says.
- AV1: SVT-AV1 at `-preset 8` on both sides. Ubuntu 22.04 has none: its libaom there, `-cpu-used 8 -row-mt 1`, the fastest its good mode goes.

| Format | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| JPEG | 57 KB, 16 ms → 49 KB, 45 ms | 57 KB, 20 ms → 49 KB, 58 ms | 57 KB, 23 ms → 49 KB, 62 ms | 57 KB, 21 ms → 49 KB, 61 ms |
| WebP | 49 KB, 47 ms → 49 KB, 48 ms | 49 KB, 58 ms → 49 KB, 60 ms | 49 KB, 62 ms → 49 KB, 65 ms | 49 KB, 59 ms → 49 KB, 64 ms |
| AVIF | 44 KB, 512 ms → 54 KB, 53 ms | 45 KB, 176 ms → 54 KB, 53 ms | 46 KB, 206 ms → 54 KB, 53 ms | 45 KB, 178 ms → 54 KB, 53 ms |
| H.264, `-preset medium` | 8.3 MB, 19.3 s → 8.3 MB, 19.2 s | 8.3 MB, 23.7 s → 8.3 MB, 23.6 s | 8.3 MB, 24.7 s → 8.3 MB, 24.5 s | 8.3 MB, 25.7 s → 8.3 MB, 25.8 s |
| AV1 | 6.4 MB, 89.0 s → 6.9 MB, 15.2 s | 5.9 MB, 36.2 s → 6.9 MB, 19.0 s | 5.9 MB, 37.6 s → 6.9 MB, 21.1 s | 6.4 MB, 29.3 s → 6.9 MB, 21.1 s |
| AV1, ours at `-preset 6` | 6.4 MB, 89.0 s → 6.0 MB, 22.1 s | 5.9 MB, 36.2 s → 6.0 MB, 30.1 s | 5.9 MB, 37.6 s → 6.0 MB, 34.0 s | 6.4 MB, 29.3 s → 6.0 MB, 31.4 s |

The encoders of the distribution: Ubuntu 22.04 — libx264-163 0.163.3060, libaom3 3.3.0, libwebp7 1.2.2, libjpeg-turbo8 2.1.2; Ubuntu 24.04 — libx264-164 0.164.3108, libsvtav1enc1d1 1.7.0, libaom3 3.8.2, libwebp7 1.3.2, libjpeg-turbo8 2.1.5; Debian 12 — libx264-164 0.164.3095, libsvtav1enc1 1.4.1, libaom3 3.6.0, libwebp7 1.2.4, libjpeg62-turbo 2.1.5; Debian 13 — libx264-164 0.164.3108, libsvtav1enc2 2.3.0, libaom3 3.12.1, libwebp7 1.5.0, libjpeg62-turbo 2.1.5.

Ours: x264, SVT-AV1 (video and AVIF), libwebp and mozjpeg of [inside.tsv](inside.tsv), the same on every system.

## The same command

What a server waits for, [speed.py](../tools/measure/speed.py): the same command of both sides. Of JPEG, AVIF and AV1 the two have another encoder, and the same setting is not the same quality: for those the table above. The large photo has 9.4 megapixels (4608×2048) and becomes 1280 px wide; the video is 12 seconds of 1080p; the thumbnails are 24 photos of 768×512, a program for each, one after the other.

### Time

From the start of the program to its end, the median of the rounds.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 35 ms → 1.5 ms | 39 ms → 1.3 ms | 41 ms → 1.2 ms | 64 ms → 1.6 ms |
| ImageMagick starts | 4.5 ms → 4.1 ms | 3.1 ms | 3.3 ms | 3.3 ms → 4.1 ms |
| large photo to JPEG, 360 px | 182 ms → 253 ms | 197 ms → 252 ms | 193 ms → 195 ms | 367 ms → 298 ms |
| large photo to JPEG | 197 ms → 395 ms | 224 ms → 420 ms | 232 ms → 322 ms | 257 ms → 484 ms |
| large photo to WebP | 257 ms → 369 ms | 300 ms → 391 ms | 289 ms → 306 ms | 332 ms → 451 ms |
| large photo to AVIF | 1.4 s → 344 ms | 561 ms → 348 ms | 459 ms → 266 ms | 588 ms → 419 ms |
| photo HEIC to JPEG | 824 ms → 775 ms | does not open it → 869 ms | 752 ms → 632 ms | 770 ms → 942 ms |
| 24 thumbnails in JPEG | 562 ms → 1.4 s | 463 ms → 1.3 s | 397 ms → 851 ms | 594 ms → 1.4 s |
| frame of a video to JPEG | 293 ms → 287 ms | 379 ms → 366 ms | 265 ms → 239 ms | 382 ms → 340 ms |
| video to H.264, 720p | 7.5 s | 9.6 s → 9.5 s | 5.8 s → 5.7 s | 9.5 s |
| video to H.264, 1080p | 14.3 s → 14.5 s | 18.6 s | 11.0 s | 18.1 s → 18.3 s |
| video to AV1, 720p | 49.1 s → 5.6 s | 16.8 s → 7.0 s | 11.7 s → 4.8 s | 13.0 s → 8.0 s |
| the same with `libheif-plugin-libde265` |  | 869 ms → 909 ms |  |  |

### Time of the processor

All threads together: what the work costs a server that has more to do. Our ImageMagick works in one thread.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 35 ms → 1.4 ms | 39 ms → 1.2 ms | 41 ms → 1.2 ms | 64 ms → 1.5 ms |
| ImageMagick starts | 4.4 ms → 4.0 ms | 3.1 ms → 3.0 ms | 3.3 ms | 3.3 ms → 4.0 ms |
| large photo to JPEG, 360 px | 314 ms → 252 ms | 317 ms → 251 ms | 193 ms → 195 ms | 380 ms → 293 ms |
| large photo to JPEG | 532 ms → 394 ms | 570 ms → 417 ms | 232 ms → 321 ms | 539 ms → 477 ms |
| large photo to WebP | 592 ms → 366 ms | 644 ms → 386 ms | 288 ms → 305 ms | 612 ms → 444 ms |
| large photo to AVIF | 4.1 s → 353 ms | 1.3 s → 367 ms | 765 ms → 277 ms | 1.3 s → 436 ms |
| photo HEIC to JPEG | 1.2 s → 773 ms | does not open it → 871 ms | 752 ms → 637 ms | 1.1 s → 937 ms |
| 24 thumbnails in JPEG | 1.1 s | 1.1 s | 388 ms → 843 ms | 817 ms → 1.2 s |
| frame of a video to JPEG | 908 ms → 861 ms | 1.2 s → 1.1 s | 754 ms → 700 ms | 1.1 s → 1.0 s |
| video to H.264, 720p | 28.0 s → 28.3 s | 36.4 s → 36.1 s | 21.6 s → 21.5 s | 35.9 s → 35.8 s |
| video to H.264, 1080p | 53.5 s → 54.5 s | 70.4 s → 70.3 s | 40.8 s → 41.0 s | 68.5 s → 69.3 s |
| video to AV1, 720p | 156.4 s → 18.7 s | 59.0 s → 23.6 s | 41.2 s → 16.0 s | 45.3 s → 27.5 s |
| the same with `libheif-plugin-libde265` |  | 1.2 s → 873 ms |  |  |

### Memory

The most the program held at once.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 45 MB → 5 MB | 50 MB → 5 MB | 50 MB → 5 MB | 53 MB → 5 MB |
| ImageMagick starts | 10 MB → 12 MB | 11 MB → 12 MB | 10 MB → 12 MB | 9 MB → 12 MB |
| large photo to JPEG, 360 px | 89 MB → 131 MB | 90 MB → 131 MB | 89 MB → 131 MB | 68 MB → 130 MB |
| large photo to JPEG | 109 MB → 160 MB | 109 MB → 160 MB | 108 MB → 160 MB | 83 MB → 160 MB |
| large photo to WebP | 109 MB → 160 MB | 109 MB → 160 MB | 108 MB → 160 MB | 83 MB → 160 MB |
| large photo to AVIF | 205 MB → 160 MB | 109 MB → 160 MB | 108 MB → 160 MB | 83 MB → 160 MB |
| photo HEIC to JPEG | 144 MB → 176 MB | does not open it → 175 MB | 161 MB → 176 MB | 112 MB → 175 MB |
| 24 thumbnails in JPEG | 17 MB → 24 MB | 18 MB → 23 MB | 17 MB → 24 MB | 15 MB → 23 MB |
| frame of a video to JPEG | 106 MB → 71 MB | 116 MB → 71 MB | 116 MB → 70 MB | 125 MB → 71 MB |
| video to H.264, 720p | 345 MB → 305 MB | 361 MB → 304 MB | 356 MB → 304 MB | 386 MB → 297 MB |
| video to H.264, 1080p | 611 MB → 554 MB | 620 MB → 554 MB | 621 MB → 553 MB | 654 MB → 537 MB |
| video to AV1, 720p | 355 MB → 485 MB | 617 MB → 489 MB | 470 MB → 497 MB | 673 MB → 464 MB |
| the same with `libheif-plugin-libde265` |  | 130 MB → 176 MB |  |  |

### The spread of the rounds

The longest less the shortest, in % of the median; in brackets how many rounds.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 7% (30) → 26% (30) | 5% (30) → 28% (30) | 11% (30) → 22% (30) | 8% (30) → 26% (30) |
| ImageMagick starts | 23% (30) → 24% (30) | 11% (30) → 28% (30) | 29% (30) → 10% (30) | 74% (30) → 11% (30) |
| large photo to JPEG, 360 px | 28% (9) → 40% (9) | 1% (9) → 2% (9) | 5% (9) → 4% (9) | 2% (9) → 5% (9) |
| large photo to JPEG | 57% (9) → 33% (9) | 7% (9) → 2% (9) | 22% (9) → 13% (9) | 4% (9) → 2% (9) |
| large photo to WebP | 2% (9) → 10% (9) | 1% (9) → 1% (9) | 21% (9) → 22% (9) | 3% (9) → 3% (9) |
| large photo to AVIF | 2% (5) → 2% (5) | 4% (5) → 8% (5) | 1% (5) → 6% (5) | 2% (5) → 3% (5) |
| photo HEIC to JPEG | 3% (5) → 4% (5) | — → 1% (5) | 3% (5) → 3% (5) | 1% (5) → 1% (5) |
| 24 thumbnails in JPEG | 53% (9) → 27% (9) | 3% (9) → 8% (9) | 9% (9) → 5% (9) | 4% (9) → 3% (9) |
| frame of a video to JPEG | 23% (15) → 10% (15) | 5% (15) → 5% (15) | 6% (15) → 10% (15) | 4% (15) → 4% (15) |
| video to H.264, 720p | 2% (5) → 1% (5) | 1% (5) → 1% (5) | 1% (5) → 2% (5) | 1% (5) → 2% (5) |
| video to H.264, 1080p | 3% (5) → 3% (5) | 1% (5) → 1% (5) | 3% (5) → 2% (5) | 1% (5) → 1% (5) |
| video to AV1, 720p | 2% (5) → 2% (5) | 1% (5) → 2% (5) | 1% (5) → 2% (5) | 1% (5) → 1% (5) |
| the same with `libheif-plugin-libde265` |  | 0% (5) → 0% (5) |  |  |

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
