# Speed, memory and the size at the same quality

**English** · [Русский](speed.ru.md)

The programs of the distribution against ours, in turn, on one machine of GitHub for each system, in a clean container of it with every update ([measure.yml](../.github/workflows/measure.yml), [speed.py](../tools/measure/speed.py), [encode.py](../tools/measure/encode.py), [score.py](../tools/measure/score.py)). First the distribution, then ours; a number alone is the same on both sides.

| System | Machine | Measured | Run |
|---|---|---|---|
| Ubuntu 22.04 | Intel Xeon Platinum 8370C CPU @ 2.80GHz, 4 threads | 2026-12-22 16:40 UTC | [51111762350](https://github.com/azsupport/deb/actions/runs/51111762350) |
| Ubuntu 24.04 | Intel Xeon 6975P-C, 4 threads | 2026-12-22 16:39 UTC | [51111762350](https://github.com/azsupport/deb/actions/runs/51111762350) |
| Debian 12 | AMD EPYC 9V45 96-Core Processor, 4 threads | 2026-12-22 16:39 UTC | [51111762350](https://github.com/azsupport/deb/actions/runs/51111762350) |
| Debian 13 | AMD EPYC 9V74 80-Core Processor, 4 threads | 2026-12-22 16:39 UTC | [51111762350](https://github.com/azsupport/deb/actions/runs/51111762350) |

## Time

From the start of the program to its end, the median of the rounds. The photo has 9.4 megapixels (4608×2048) and becomes 1280 px wide; the video is 12 seconds of 1080p; the thumbnails are 24 photos of 768×512, a program for each, one after the other.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 36 ms → 1.3 ms | 28 ms → 0.9 ms | 46 ms → 1.4 ms | 70 ms → 1.8 ms |
| ImageMagick starts | 3.6 ms | 2.4 ms | 3.4 ms → 3.3 ms | 4.1 ms → 4.7 ms |
| photo to JPEG, 360 px | 207 ms → 260 ms | 159 ms → 192 ms | 190 ms → 191 ms | 357 ms → 305 ms |
| photo to JPEG | 227 ms → 420 ms | 180 ms → 320 ms | 232 ms → 316 ms | 271 ms → 483 ms |
| photo to WebP | 312 ms → 396 ms | 240 ms → 299 ms | 290 ms → 297 ms | 354 ms → 456 ms |
| photo to AVIF | 1.9 s → 357 ms | 419 ms → 261 ms | 457 ms → 276 ms | 595 ms → 417 ms |
| photo HEIC to JPEG | 1.0 s → 928 ms | fails → 673 ms | 769 ms → 645 ms | 796 ms → 953 ms |
| 24 thumbnails, JPEG | 500 ms → 1.4 s | 348 ms → 838 ms | 420 ms → 902 ms | 669 ms → 1.4 s |
| frame of a video to JPEG | 383 ms → 381 ms | 280 ms → 267 ms | 263 ms → 245 ms | 404 ms → 358 ms |
| video to H.264, 720p | 10.4 s | 7.0 s → 6.9 s | 6.1 s | 9.6 s |
| video to H.264, 1080p | 19.9 s → 20.3 s | 13.3 s → 13.5 s | 11.2 s → 11.4 s | 18.7 s → 19.0 s |
| video to AV1, 720p | no encoder → 7.8 s | 12.3 s → 5.1 s | 12.1 s → 4.9 s | 13.7 s → 8.4 s |

## Time of the processor

All threads together: what the work costs a server that has more to do. Our ImageMagick works in one thread.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 36 ms → 1.2 ms | 27 ms → 0.8 ms | 46 ms → 1.3 ms | 69 ms → 1.7 ms |
| ImageMagick starts | 3.5 ms | 2.3 ms | 3.4 ms → 3.3 ms | 4.0 ms → 4.6 ms |
| photo to JPEG, 360 px | 346 ms → 259 ms | 257 ms → 192 ms | 190 ms → 191 ms | 373 ms → 304 ms |
| photo to JPEG | 613 ms → 420 ms | 456 ms → 319 ms | 232 ms → 311 ms | 573 ms → 480 ms |
| photo to WebP | 701 ms → 396 ms | 517 ms → 298 ms | 290 ms → 296 ms | 651 ms → 452 ms |
| photo to AVIF | 5.6 s → 376 ms | 1.0 s → 277 ms | 758 ms → 286 ms | 1.3 s → 436 ms |
| photo HEIC to JPEG | 1.5 s → 926 ms | fails → 677 ms | 768 ms → 647 ms | 1.1 s → 955 ms |
| 24 thumbnails, JPEG | 1.2 s | 821 ms → 834 ms | 414 ms → 867 ms | 911 ms → 1.3 s |
| frame of a video to JPEG | 1.2 s | 850 ms → 799 ms | 771 ms → 734 ms | 1.2 s → 1.1 s |
| video to H.264, 720p | 39.4 s → 39.7 s | 26.2 s → 26.1 s | 22.9 s | 36.3 s |
| video to H.264, 1080p | 75.6 s → 77.1 s | 50.3 s → 50.6 s | 41.9 s → 42.6 s | 70.3 s → 71.6 s |
| video to AV1, 720p | no encoder → 26.7 s | 42.8 s → 17.1 s | 42.4 s → 16.5 s | 47.9 s → 28.7 s |

## Memory

The most the program held at once.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 44 MB → 5 MB | 50 MB → 5 MB | 50 MB → 5 MB | 53 MB → 5 MB |
| ImageMagick starts | 10 MB → 13 MB | 11 MB → 12 MB | 10 MB → 12 MB | 9 MB → 12 MB |
| photo to JPEG, 360 px | 89 MB → 131 MB | 89 MB → 130 MB | 89 MB → 131 MB | 68 MB → 130 MB |
| photo to JPEG | 108 MB → 160 MB | 109 MB → 160 MB | 108 MB → 160 MB | 83 MB → 160 MB |
| photo to WebP | 109 MB → 160 MB | 109 MB → 160 MB | 108 MB → 160 MB | 83 MB → 160 MB |
| photo to AVIF | 205 MB → 160 MB | 109 MB → 160 MB | 108 MB → 160 MB | 83 MB → 160 MB |
| photo HEIC to JPEG | 144 MB → 176 MB | fails → 176 MB | 161 MB → 176 MB | 112 MB → 175 MB |
| 24 thumbnails, JPEG | 17 MB → 24 MB | 18 MB → 23 MB | 17 MB → 24 MB | 15 MB → 23 MB |
| frame of a video to JPEG | 104 MB → 71 MB | 116 MB → 71 MB | 116 MB → 71 MB | 125 MB → 71 MB |
| video to H.264, 720p | 345 MB → 304 MB | 361 MB → 304 MB | 356 MB → 304 MB | 387 MB → 297 MB |
| video to H.264, 1080p | 611 MB → 554 MB | 620 MB → 553 MB | 621 MB → 554 MB | 654 MB → 537 MB |
| video to AV1, 720p | no encoder → 482 MB | 619 MB → 490 MB | 474 MB → 501 MB | 672 MB → 467 MB |

## The spread of the rounds

The longest less the shortest, in % of the median; in brackets how many rounds.

| Task | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ffmpeg starts | 7% (30) → 54% (30) | 5% (30) → 26% (30) | 85% (30) → 30% (30) | 9% (30) → 26% (30) |
| ImageMagick starts | 11% (30) → 16% (30) | 11% (30) → 17% (30) | 19% (30) → 17% (30) | 16% (30) → 18% (30) |
| photo to JPEG, 360 px | 6% (9) → 5% (9) | 6% (9) → 5% (9) | 10% (9) → 7% (9) | 6% (9) → 2% (9) |
| photo to JPEG | 4% (9) → 68% (9) | 3% (9) → 1% (9) | 11% (9) → 20% (9) | 3% (9) → 5% (9) |
| photo to WebP | 2% (9) → 2% (9) | 3% (9) → 2% (9) | 27% (9) → 24% (9) | 2% (9) → 5% (9) |
| photo to AVIF | 4% (5) → 1% (5) | 2% (5) → 2% (5) | 3% (5) → 3% (5) | 1% (5) → 3% (5) |
| photo HEIC to JPEG | 0% (5) → 0% (5) | — → 2% (5) | 4% (5) → 5% (5) | 1% (5) → 1% (5) |
| 24 thumbnails, JPEG | 5% (9) → 4% (9) | 3% (9) → 9% (9) | 13% (9) → 5% (9) | 1% (9) → 2% (9) |
| frame of a video to JPEG | 3% (15) → 5% (15) | 5% (15) → 4% (15) | 7% (15) → 7% (15) | 4% (15) → 8% (15) |
| video to H.264, 720p | 1% (5) → 2% (5) | 1% (5) → 1% (5) | 2% (5) → 2% (5) | 1% (5) → 1% (5) |
| video to H.264, 1080p | 2% (5) → 2% (5) | 1% (5) → 0% (5) | 4% (5) → 1% (5) | 2% (5) → 2% (5) |
| video to AV1, 720p | — → 2% (5) | 2% (5) → 2% (5) | 2% (5) → 3% (5) | 1% (5) → 1% (5) |

## Size at the same quality

Photos: the 24 of the Kodak suite, each encoded at ten or eleven qualities; the size at SSIMULACRA2 70 (high quality) lies between the two files next to it, the mean of the photos. Videos: three clips of 100 frames of 1080p (pedestrian_area, tractor, crowd_run of Xiph.org) at six CRF; the size at VMAF 90, the three together. In brackets how much bigger or smaller ours is.

| Format | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| JPEG | 57 KB → 49 KB (-14%) | 57 KB → 49 KB (-14%) | 57 KB → 49 KB (-14%) | 57 KB → 49 KB (-14%) |
| WebP | 51 KB | one size alone, whatever `-quality` → 51 KB | 51 KB | 51 KB |
| AVIF | 44 KB → 54 KB (+23%) | 45 KB → 54 KB (+20%) | 46 KB → 54 KB (+17%) | 45 KB → 54 KB (+20%) |
| H.264, `-preset medium` | 8.3 MB | 8.3 MB | 8.3 MB | 8.3 MB |
| AV1, `-preset 8` | no encoder → 6.9 MB | 5.9 MB → 6.9 MB (+17%; the time ×0.50) | 5.9 MB → 6.9 MB (+17%; the time ×0.52) | 6.4 MB → 6.9 MB (+9%; the time ×0.69) |
| AV1, ours at `-preset 7`, the distribution at 8 | no encoder → 6.5 MB | 5.9 MB → 6.5 MB (+11%; the time ×0.57) | 5.9 MB → 6.5 MB (+11%; the time ×0.61) | 6.4 MB → 6.5 MB (+2%; the time ×0.83) |
| AV1, ours at `-preset 6`, the distribution at 8 | no encoder → 6.0 MB | 5.9 MB → 6.0 MB (+2%; the time ×0.65) | 5.9 MB → 6.0 MB (+2%; the time ×0.69) | 6.4 MB → 6.0 MB (-5%; the time ×0.99) |

Encoded and compared by [51123444837](https://github.com/azsupport/deb/actions/runs/51123444837) of 22.12.2026, the two sides in turn on one machine for each system; the times are those of all the files of a row together.

The encoders of the distribution: Ubuntu 22.04 — libx264-163 0.163.3060, libaom3 3.3.0, libwebp7 1.2.2, libjpeg-turbo8 2.1.2; Ubuntu 24.04 — libx264-164 0.164.3108, libsvtav1enc1d1 1.7.0, libaom3 3.8.2, libwebp7 1.3.2, libjpeg-turbo8 2.1.5; Debian 12 — libx264-164 0.164.3095, libsvtav1enc1 1.4.1, libaom3 3.6.0, libwebp7 1.2.4, libjpeg62-turbo 2.1.5; Debian 13 — libx264-164 0.164.3108, libsvtav1enc2 2.3.0, libaom3 3.12.1, libwebp7 1.5.0, libjpeg62-turbo 2.1.5.

Ours: x264, SVT-AV1 (video and AVIF), libwebp and mozjpeg of [inside.tsv](inside.tsv), the same on every system.

## The commands

```
/usr/local/bin/ffmpeg -hide_banner -version
/usr/local/bin/magick -version
/usr/local/bin/magick photo.jpg -resize 360x -strip -quality 85 azsupport.jpg
/usr/local/bin/magick photo.jpg -resize 1280x -strip -quality 85 azsupport.jpg
/usr/local/bin/magick photo.jpg -resize 1280x -strip -quality 80 azsupport.webp
/usr/local/bin/magick photo.jpg -resize 1280x -strip -quality 60 azsupport.avif
/usr/local/bin/magick photo.heic -resize 1280x -strip -quality 85 azsupport.jpg
/usr/local/bin/magick 01.jpg -resize 360x -strip -quality 85 azsupport.jpg (and 23 more)
/usr/local/bin/ffmpeg -nostdin -hide_banner -loglevel error -y -ss 2 -i upload.mp4 -frames:v 1 -vf scale=640:-2 -q:v 3 -update 1 azsupport.jpg
/usr/local/bin/ffmpeg -nostdin -hide_banner -loglevel error -y -i upload.mp4 -vf scale=-2:720 -c:v libx264 -preset medium -crf 23 -an azsupport.mp4
/usr/local/bin/ffmpeg -nostdin -hide_banner -loglevel error -y -i upload.mp4 -c:v libx264 -preset medium -crf 23 -an azsupport.mp4
/usr/local/bin/ffmpeg -nostdin -hide_banner -loglevel error -y -i upload.mp4 -vf scale=-2:720 -c:v libsvtav1 -preset 8 -crf 35 -an azsupport.mp4
```

The other side is the same with `/usr/bin`. Every round: [speed.tsv](speed.tsv); every file and its quality: [images.tsv](images.tsv), [videos.tsv](videos.tsv); the pictures and the videos: [inputs.tsv](inputs.tsv).

© [aZsupport.com](https://azsupport.com)
