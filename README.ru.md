# deb.azsupport.com

[English](README.md) · **Русский**

**FFmpeg <!--n:v_ffmpeg-->9.1<!--/n-->, ImageMagick 7 и Manticore Search 32 и 14 для Ubuntu 24.04 и 22.04 и Debian 13 и 12: свежие, защищённые,
только с тем, что нужно сайту, обновляются через `apt upgrade`.**

Не связано с Canonical, проектом Debian, FFmpeg, ImageMagick и Manticore Software. Предоставляется как есть, без гарантий, — [aZsupport.com](https://azsupport.com).

Каждое число ниже посчитано скриптами из открытых таблиц: [источники, команды замеров и как всё повторить](facts/README.ru.md).

[Дыры](#сколько-дыр-в-ffmpeg-и-imagemagick)&nbsp;· [Библиотеки](#сколько-чужих-библиотек-внутри)&nbsp;· [Место](#сколько-места-займёт)&nbsp;· [Фото](#фото-весит-меньше)&nbsp;·
[Видео](#видео-готово-быстрее)&nbsp;· [Другая&nbsp;работа](#другая-работа)&nbsp;· [Чужие&nbsp;файлы](#что-будет-если-вместо-картинки-прислать-не-картинку)&nbsp;·
[Что&nbsp;хуже](#что-здесь-хуже)&nbsp;· [Ubuntu&nbsp;и&nbsp;Debian](#ubuntu-и-debian-подробно)&nbsp;· [Что&nbsp;внутри](#что-вы-получаете)&nbsp;·
[Manticore&nbsp;Search](#manticore-search-зачем)&nbsp;· [Пакеты](#пакеты)&nbsp;· [Установка](#установка)&nbsp;· [Прежняя&nbsp;строка](#сервер-с-прежней-строкой)&nbsp;·
[Ключ](#ключ)&nbsp;· [Раскладка](#раскладка)&nbsp;· [Лицензии](#авторы-и-лицензии)

## Сколько дыр в ffmpeg и ImageMagick

Известных всем и ещё не закрытых, вместе с&nbsp;библиотеками программ. Ubuntu&nbsp;24.04 [без&nbsp;подписки&nbsp;Pro](#ubuntu-и-debian-подробно)

<!--chart:holes-->
<img align="left" alt="Ubuntu 24.04: из Ubuntu — 522 дыры открыты; от нас — 1, остальные закрыты." src="charts/holes-ru.svg">
<!--/chart-->

<!--table:holes-->
|  | из системы | от нас |
|---|--:|--:|
| Ubuntu 22.04 | *515* | **1** |
| Debian 12 | *603* | **1** |
| Debian 13 | *322* | **1** |
<!--/table-->

Счёт Ubuntu и&nbsp;Debian&nbsp;— их&nbsp;собственный. Дыры самой системы не&nbsp;считаем: они одни и&nbsp;те&nbsp;же, откуда программы ни&nbsp;ставь.

[Как считали](facts/README.ru.md#cve)

<br clear="left">

### Дыры самой системы: одни и те же у всех

У системы есть главная библиотека: через неё работают почти все программы сервера, и из Ubuntu или Debian, и от нас, поэтому и дыры в ней
общие. Внутрь программ её, в отличие от остальных, не положить: ffmpeg во время работы загружает драйвер видеокарты NVIDIA, а драйверу
нужна библиотека самой системы. Зато `apt upgrade` закрывает её дыру сразу для всех программ.

Называется она glibc. Сколько в ней открыто и как это помечают сами дистрибутивы:

<!--table:glibc-->
| Система | Открыто | Как их помечает дистрибутив |
|---|---|---|
| Ubuntu 22.04 | 5 | `medium` 4, `negligible` 1; ещё 1 не оценена, в счёт не входит |
| Ubuntu 24.04 | 5 | `medium` 4, `negligible` 1; ещё 1 не оценена, в счёт не входит |
| Debian 12 | 31 | без пометки 11, `postponed` 9, `unimportant` 7, `no-dsa` 4 |
| Debian 13 | 11 | `unimportant` 7, `no-dsa` 4 |
<!--/table-->

Пометки Debian: `unimportant` — по его оценке, на собранные пакеты не влияет; `no-dsa` — слишком мелкая для своего бюллетеня;
`postponed` — исправят вместе с чем-то более важным ([его определения](https://security-team.debian.org/security_tracker.html)). `unimportant` здесь —
CVE <!--n:glibc_old-->2010–2019<!--/n--> годов, они открыты и в unstable; почему авторы glibc (о самой старой — Debian) не считают их уязвимостями — [по каждой](facts/cve/glibc.ru.md#что-говорят-авторы-о-старых).
В Debian 13 исправлены уже <!--n:glibc_12_fixed13-->20<!--/n--> из тех, что открыты в Debian 12. Обычная поддержка Debian 12 закончилась 12.07.2026, до
30.06.2028 его ведёт команда LTS ([сообщение Debian](https://www.debian.org/News/2026/20260712)).

[Все по одной](facts/cve/glibc.ru.md): день, пометка, где исправлена, вызывают ли эту функцию наши программы.

### Что ещё открыто у нас

<!--table:left-->
Остальные библиотеки — внутри программ и обновляются вместе с пакетом. О них и о самих программах известно 2 245 CVE: исправлены в наших версиях — 2 144, закрыты нашими заплатками — 54, не касаются этой сборки — 46 ([причина у каждой](facts/cve/azsupport.tsv)). Открыта одна (ImageMagick): маленькая копия снимка в данных EXIF остаётся прежней, когда картинку меняют; `-strip` её убирает. Исправления у авторов нет; Debian помечает её `unimportant`.
<!--/table-->

## Сколько чужих библиотек внутри

Дыра в&nbsp;библиотеке&nbsp;— дыра в&nbsp;программе. Вшитые считаем тоже. Ubuntu&nbsp;24.04

<!--chart:libraries-->
<img align="left" alt="Ubuntu 24.04: из Ubuntu — 176 библиотек; от нас — 17 библиотек." src="charts/libraries-ru.svg">
<!--/chart-->

<!--table:libraries-->
|  | из системы | от нас |
|---|--:|--:|
| Ubuntu 22.04 | *164* | **17** |
| Debian 12 | *174* | **17** |
| Debian 13 | *173* | **17** |
<!--/table-->

Из системы — <!--n:system_libs-->одна glibc<!--/n-->; остальные&nbsp;— внутри программ ([список](facts/inside.tsv)).

[Как считали](facts/README.ru.md#замеры)

<br clear="left">

## Сколько места займёт

ffmpeg и&nbsp;ImageMagick со&nbsp;всем, что apt ставит следом по&nbsp;умолчанию. Ubuntu&nbsp;24.04

<!--chart:space-->
<img align="left" alt="Ubuntu 24.04: из Ubuntu — 822 МБ, 321 пакет; от нас — 93 МБ, 5 пакетов." src="charts/space-ru.svg">
<!--/chart-->

<!--table:space-->
|  | из системы | от нас |
|---|--:|--:|
| Ubuntu 22.04 | *591* | **83** |
| Debian 12 | *726* | **83** |
| Debian 13 | *813* | **95** |

Без пакетов, которые apt только рекомендует, — 467 МБ, 204 пакета; наших это не меняет.
<!--/table-->

[Как считали](facts/README.ru.md#замеры)

<br clear="left">

## Фото весит меньше

Одни и&nbsp;те&nbsp;же фото в&nbsp;JPEG при одном качестве: без оригинала рядом потерь не&nbsp;заметно ([чем&nbsp;мерили](facts/speed.ru.md#время-и-размер-при-том-же-качестве)). Ubuntu&nbsp;24.04

<!--chart:photo-->
<img align="left" alt="Ubuntu 24.04: из Ubuntu — 57 килобайт; от нас — 49 килобайт." src="charts/photo-ru.svg">
<!--/chart-->

**Чем платим: сжатие дольше**

<!--table:photo-->
|  | из системы | от нас |
|---|--:|--:|
| Ubuntu 24.04 | **21 мс** | *44 мс* |
| Ubuntu 22.04 | **18 мс** | *44 мс* |
| Debian 12 | **16 мс** | *43 мс* |
| Debian 13 | **17 мс** | *51 мс* |
<!--/table-->

Сжимают фото один раз, а&nbsp;скачивает его каждый посетитель.

<br clear="left">

На других системах файлы того же размера.

## Видео готово быстрее

Одни и&nbsp;те&nbsp;же десять секунд видео 1080p в&nbsp;AV1 при одном качестве: 90&nbsp;из&nbsp;100 по&nbsp;VMAF, оценке Netflix ([чем&nbsp;мерили](facts/speed.ru.md#время-и-размер-при-том-же-качестве)). Ubuntu&nbsp;24.04

<!--chart:video-->
<img align="left" alt="Ubuntu 24.04: из Ubuntu — 24,9 секунды; от нас — 13,0 секунды." src="charts/video-ru.svg">
<!--/chart-->

**Чем платим: файл больше**

<!--table:video-->
|  | из системы | от нас |
|---|--:|--:|
| Ubuntu 24.04 | **5,9 МБ** | *6,9 МБ* |
| Ubuntu 22.04 | **6,4 МБ** | *6,9 МБ* |
| Debian 12 | **5,9 МБ** | *6,9 МБ* |
| Debian 13 | **6,4 МБ** | *6,9 МБ* |
<!--/table-->

<!--table:preset-->
С `-preset 6` файл лишь на 2 % больше, чем у Ubuntu, и всё равно готов на 27 % быстрее.
<!--/table-->

<br clear="left">

<!--table:elsewhere-->
На других системах, из системы → от нас: Ubuntu 22.04 — 87,0 → 15,1 с, Debian 12 — 23,2 → 13,2 с, Debian 13 — 23,2 → 16,0 с. В Ubuntu 22.04 нет SVT-AV1: там её libaom, на самой быстрой ступени обычного режима. С `-preset 6`: Debian 12 — файл на 2 % больше, быстрее на 17 %; Debian 13 — файл на 5 % меньше, дольше на 7 %.
<!--/table-->

## Другая работа

Одна и&nbsp;та&nbsp;же команда на&nbsp;одной машине, по&nbsp;очереди. Ubuntu&nbsp;24.04

<!--table:work-->
|  | из Ubuntu | от нас |
|---|--:|--:|
| запуск ffmpeg | *47 мс* | **1,5 мс** |
| большое фото в JPEG | **237 мс** | *477 мс* |
| 24 превью в JPEG | **532 мс** | *1,3 с* |
| фото HEIC в JPEG | **895 мс** | *981 мс* |
| кадр видео в JPEG | *365 мс* | **339 мс** |
| фото в WebP | **46 мс**, 49 КБ | *49 мс*, 49 КБ |
| фото в AVIF | *123 мс*, **45 КБ** | **43 мс**, *54 КБ* |
| видео в H.264 | 17,0 с, 8,3 МБ | 16,8 с, 8,3 МБ |
<!--/table-->

WebP, AVIF и H.264 — время и файл при том же качестве, как выше. HEIC в Ubuntu 24.04 открывается только с пакетом `libheif-plugin-libde265`, а сам он с
ImageMagick не ставится: мерили с ним. Что бы ни стояло в `-quality`, любой WebP там сжат с&nbsp;качеством&nbsp;75.

Наш ImageMagick работает в один поток: большое фото в JPEG ждать дольше, а процессора на него уходит на <!--n:photo_cpu_less-->26 %<!--/n--> меньше. AVIF у нас сжимает
SVT-AV1: быстрее, но файл больше.

[Как мерили, другие системы, память](facts/speed.ru.md)

## Что будет, если вместо картинки прислать не картинку

Имя файла, который прислал посетитель, ничего не значит. Наши программы такие файлы отклоняют, все. Пакеты дистрибутивов в своих настройках —
не все:

<!--table:uploads-->
| Что прислали сайту | Срабатывает у пакетов |
|---|---|
| SVG под именем `photo.png`: в картинке — текст файла сервера | Ubuntu 22.04, Ubuntu 24.04 |
| PostScript под именем `photo.jpg`: его выполняет Ghostscript | Ubuntu 24.04, Debian 13 |
| список под именем `video.mp4`: на выходе — другое видео сервера | Ubuntu 22.04, Ubuntu 24.04, Debian 12, Debian 13 |
| имя `text:<файл>` вместо картинки: файл нарисован | Ubuntu 22.04, Ubuntu 24.04, Debian 13 |
| имя `msl:<файл>` вместо картинки: сценарий ImageMagick пишет файлы | Ubuntu 22.04, Debian 13 |
<!--/table-->

[Как проверяли](facts/uploads.tsv)

## Что здесь хуже

- **Поддержка.** Пакеты собирает и проверяет один администратор, без договора и гарантий. За пакетами дистрибутива — команда
  безопасности, за Ubuntu Pro — компания.
- **Исправления вшитых библиотек приходят только отсюда.** `apt upgrade` самой системы до них не доходит: нет новой сборки — нет и
  исправления ([что внутри, по версиям](facts/inside.tsv)).
- **Форматов меньше.** ffmpeg читает <!--n:demuxers_ours-->9<!--/n--> форматов против <!--n:demuxers_his-->340–372<!--/n-->, декодеров <!--n:decoders_ours-->27<!--/n--> против <!--n:decoders_his-->507–537<!--/n-->,
  кодеров <!--n:encoders_ours-->11<!--/n--> против <!--n:encoders_his-->209–225<!--/n-->: нет HLS, DASH и субтитров, кодеров VP9, Opus и MP3, а HEVC кодирует только видеокарта.
  ImageMagick открывает <!--n:coders_ours-->32<!--/n--> формата против <!--n:coders_his-->247–271<!--/n-->: нет SVG, PDF, TIFF и PSD ([полные списки](facts/formats.tsv)).
- **JPEG и WebP ждать дольше**, а на превью из маленьких фото и процессора уходит не меньше: это цена mozjpeg и одного потока.
- **AVIF и AV1 весят больше** при том же качестве: это цена скорости SVT-AV1.
- **ImageMagick берёт больше памяти**: <!--n:photo_rss_ours-->159<!--/n-->&nbsp;МБ против <!--n:photo_rss_his-->109<!--/n--> на одном и том же фото, Ubuntu 24.04. ffmpeg — наоборот, меньше: <!--n:x264_rss_ours-->297<!--/n--> против <!--n:x264_rss_his-->355<!--/n-->&nbsp;МБ на видео&nbsp;720p.
- **Только программы, без библиотек.** Расширению imagick для PHP, libvips и другим нужны библиотеки дистрибутива&nbsp;— со всеми их
  уязвимостями.
- **FFmpeg с несвободной частью.** Собран с кодером AAC `libfdk_aac` (`--enable-nonfree`): такую сборку FFmpeg называет
  нераспространяемой; она здесь под ответственность владельца, как и его пакет для FreeBSD в
  [azsupport/ports](https://github.com/azsupport/ports/blob/main/README.ru.md#сервер-репозитория-az).
- **Только amd64**, процессор — не ниже x86-64-v2.
- **Ещё один источник apt** и ещё один [ключ](#ключ), которому сервер доверяет.

## Ubuntu и Debian подробно

В Ubuntu `ffmpeg` и `imagemagick` лежат в universe: бесплатный `apt upgrade` исправлений безопасности им почти не приносит, Ubuntu
отдаёт их [подписчикам Ubuntu Pro](https://ubuntu.com/security/esm) (для личного использования есть
[план до 5 машин](https://www.ubuntu.com/pricing/pro)). По данным самой Ubuntu — её [бюллетени и записи CVE](https://github.com/canonical/ubuntu-security-notices),
версии и дни — [из apt](facts/versions.tsv):

<!--table:ubuntu-->
| Что | Ubuntu 22.04 | Ubuntu 24.04 |
|---|---|---|
| [ffmpeg](https://launchpad.net/ubuntu/+source/ffmpeg) | 4.4.2, последнее бесплатное обновление — 19.05.2022 | 6.1.1, с пакета от 05.04.2024 бесплатных обновлений нет |
| [ImageMagick](https://launchpad.net/ubuntu/+source/imagemagick) | 6.9.11-60, последнее бесплатное обновление — 19.07.2024; ImageMagick 7 нет | 6.9.12-98, с пакета от 31.03.2024 бесплатных обновлений нет; ImageMagick 7 нет |
| Открытые CVE: исправлены, но только для подписчиков Ubuntu Pro | 438 | 430 |
| — не исправлены нигде, даже в Pro | 77 | 92 |
| — какой приоритет им даёт Ubuntu | `medium` 480, `low` 25, `negligible` 9, без приоритета 1 | `medium` 500, `low` 14, `negligible` 7, без приоритета 1 |
| — с номерами 2023 года и старше; самая старая | 78; CVE-2016-3715 | 48; CVE-2016-3715 |
| Сверх этого счёта: Ubuntu их ещё не оценила (needs-triage) | 349 | 344 |
| Сверх этого счёта: трекер Ubuntu их не считает, а по данным Debian или записи CVE эта версия затронута ([наша сверка](facts/cve/extra.tsv)) | 0 (и возможно ещё 45) | 9 (и возможно ещё 51) |
<!--/table-->

В Debian `ffmpeg` и `imagemagick` лежат в main, но [трекер безопасности Debian](https://security-tracker.debian.org/tracker/) держит
многие их уязвимости открытыми в выпуске: исправленной версии для него нет вовсе.

<!--table:debian-->
| Что | Debian 12 | Debian 13 |
|---|---|---|
| [ffmpeg](https://tracker.debian.org/pkg/ffmpeg) | 5.1.9 от 13.05.2026 | 7.1.6 от 04.12.2026 |
| [ImageMagick](https://tracker.debian.org/pkg/imagemagick) | 6.9.11-60; ImageMagick 7 нет | 7.1.1-43 от 25.11.2026 |
| Открытые CVE, по пометкам Debian: пометки ещё нет | 438 | 109 |
| — `no-dsa` | 42 | 142 |
| — `postponed` | 103 | 67 |
| — `ignored`: исправлять в этом выпуске не будут | 20 | 4 |
| — с номерами 2023 года и старше; самая старая | 24; CVE-2017-7475 | 5; CVE-2017-7475 |
| Сверх этого счёта: `unimportant`, те, что по оценке Debian не влияют на собранные пакеты | 112 | 88 |
| Сверх этого счёта: трекер Debian их не считает, а по данным Ubuntu или записи CVE эта версия затронута ([наша сверка](facts/cve/extra.tsv)) | 2 (и возможно ещё 32) | 3 (и возможно ещё 24) |
<!--/table-->

Наша сверка — отдельный счёт, к числам выше она не прибавляется: CVE тех же исходных пакетов, для которых у трекера дистрибутива в этом
выпуске нет записи (или он считает выпуск не затронутым), а другой дистрибутив находит их в той же версии апстрима или их запись в
CVE List эту версию включает. «Возможно» — те, что данные не решают: в записи нет версий, граница — в другой линии версий или
источники расходятся.

## Что вы получаете

| Что | Подробно |
|---|---|
| **Свежие** | FFmpeg <!--n:v_ffmpeg-->9.1<!--/n-->, ImageMagick <!--n:v_imagemagick-->7.1.2<!--/n--> и внутри них — свежие выпуски их библиотек ([файлы и суммы](facts/inside.tsv)).<br>В обеих: <!--n:inside_both-->SVT-AV1 4.3.1, dav1d 1.5.5, mozjpeg 4.1.5, libwebp 1.6.0, zlib 1.4<!--/n-->.<br>В ffmpeg: <!--n:inside_ffmpeg-->x264 0.165.3223, fdk-aac 3.0.0<!--/n-->.<br>В ImageMagick: <!--n:inside_imagemagick-->libheif 1.23.7, libde265 1.1.3, libpng 1.6.59, FreeType 2.15.0, Fontconfig 2.18.4, Expat 2.11.0, Little CMS 2.20, bzip2 1.0.8, библиотека C++ из GCC 16.2.0<!--/n-->.<br>Из системы: <!--n:system_libs-->одна glibc<!--/n--> |
| **Защищённые** | PIE, полный RELRO (BIND_NOW), `_FORTIFY_SOURCE`, защита стека и защита от stack clash в каждой программе ([readelf](facts/elf.tsv)) |
| **Только то, что нужно сайту** | ffmpeg: короткий список форматов и декодеров, из протоколов — только `file` и `pipe`; ImageMagick: JPEG, PNG, WebP, GIF, BMP, HEIC и AVIF и политика, которая отклоняет остальное (SVG, PDF, PostScript, MSL, TIFF, `text:`, адреса, файлы `@`) |
| **JPEG легче** | ImageMagick и собственный кодер JPEG в ffmpeg на mozjpeg; точный DCT при любом качестве; превью прямо из кадра видео — одним сжатием и в его цветах |
| **Играет везде** | H.264 всегда 8 бит 4:2:0 в ограниченном диапазоне — такое играют телефоны и Safari, и из источника в 10 бит или 4:2:2 тоже; пакеты дистрибутивов такой источник отдают как есть, и он не играет ([проверка](facts/playback.tsv)) |
| **NVIDIA** | NVENC (H.264, HEVC, AV1), NVDEC и фильтры CUDA при драйвере 530.41 и новее; без видеокарты ffmpeg работает как обычно |
| **Проверены** | каждая из восьми сборок (четыре системы, два уровня процессора) до публикации проходит тесты пакетов FreeBSD из [azsupport/ports](https://github.com/azsupport/ports); проверок: ffmpeg — <!--n:checks_ffmpeg-->208<!--/n-->, ImageMagick — <!--n:checks_imagemagick-->95–96<!--/n--> ([по сборкам](facts/checks.tsv)) |
| **Обновляются через apt** | репозиторий собирается заново сразу после каждой сборки и приходит с `apt upgrade`; предыдущая версия остаётся рядом — путь назад |

## Manticore Search: зачем

В Debian и Ubuntu Manticore Search нет: только Sphinx 2.2.11 от 19.07.2016 (Debian main, Ubuntu universe) —
поисковый сервер, продолжением которого Manticore стал в 2017 году. Manticore Software даёт Manticore в своём
репозитории apt и образом Docker; в Snap Store нет ни того, ни другого.

Сколько места займёт линия&nbsp;32 с&nbsp;колоночными библиотеками. Ubuntu&nbsp;24.04

<!--chart:manticore-->
<img align="left" alt="Ubuntu 24.04: от авторов — 607 МБ; от нас — 383 МБ." src="charts/manticore-ru.svg">
<!--/chart-->

<!--table:manticore-->
|  | от авторов | от нас |
|---|--:|--:|
| Ubuntu 22.04 | *607* | **380** |
| Debian 12 | *607* | **380** |
| Debian 13 | *607* | **391** |

В пакетах авторов есть ещё Buddy и PHP для него, 174 МБ: у нас их нет.
<!--/table-->

<br clear="left">

Линия 14 с колоночными библиотеками: скачать <!--n:manticore14_down-->37–38<!--/n--> МБ, на диске <!--n:manticore14_disk-->327–335<!--/n--> МБ. На четырёх системах — [версии и размеры из apt](facts/manticore.tsv),
[`readelf` каждой программы и библиотеки](facts/manticore-elf.tsv), [служба: права, логи, ядро](facts/manticore-service.tsv):

| Что | Sphinx в Debian и Ubuntu | Manticore Software (repo.manticoresearch.com) | Здесь |
|---|---|---|---|
| Версия | 2.2.11 от 19.07.2016 | <!--n:theirs_manticore-->32.1.3<!--/n--> от <!--n:theirs_manticore_day-->20.11.2026<!--/n-->; Ubuntu 24.04 и Debian 13 получают сборки для 22.04 и 12 | <!--n:v_manticore32-->32.2.27<!--/n--> и <!--n:v_manticore14-->14.7.6<!--/n--> — последний выпуск линии 14; собраны на каждом выпуске |
| OpenSSL | не использует | OpenSSL <!--n:theirs_openssl_searchd-->3.6.1<!--/n--> вкомпилирован в searchd, <!--n:theirs_openssl_php-->3.5.9<!--/n--> — в `manticore-executor` (PHP для Buddy): обновления OpenSSL системы до них не доходят | системный, у searchd и Galera: его обновления до них доходят |
| Полный RELRO (BIND_NOW) | Ubuntu: да; Debian: нет | ни в одной из 6 программ (searchd, indexer…), ни в библиотеках колоночной, вторичной, KNN и Galera | в каждой программе и библиотеке |
| Защита стека | в каждой программе | Ubuntu: 6 программ; Debian: ни одной; из библиотек — только embeddings | в каждой программе и библиотеке |
| `_FORTIFY_SOURCE` (вызовов функций `__*_chk`) | 12–13 в searchd | 2 в searchd на Ubuntu, 0 на Debian, 0 в остальных программах; из библиотек — только embeddings (7) | <!--n:fortify_searchd-->15–17<!--/n--> в searchd, <!--n:fortify_prog-->13–15<!--/n--> в остальных программах, <!--n:fortify_lib-->3–10<!--/n--> в каждой библиотеке |
| Метки CET (IBT, SHSTK) | Ubuntu: да; Debian: нет | нет | Ubuntu 24.04: программы и библиотеки на C++; 22.04: библиотеки на C++; Debian: нет |
| Логи | раз в неделю, 4 файла | раз в неделю, 10 файлов, `copytruncate`: что searchd пишет между копированием и обрезкой, теряется | каждый день в 00:00, 14 файлов, searchd переоткрывает их (USR1) |
| Конфиг | только образец (`sphinx-min.conf.dist`) | `/etc/manticoresearch/manticore.conf` пользователя `manticore`, читают все (644) | `/usr/local/etc/manticore.conf` у root, читает группа `manticore` (640) |
| Каталоги данных и логов | — | открыты всем (755) | 750 |
| Пользователь `manticore` | — | номера, которые даёт система (в чистых контейнерах проверки: uid <!--n:theirs_uid-->100–102<!--/n-->, gid <!--n:theirs_gid-->101–102<!--/n-->) | uid и gid 312 на каждом сервере, как в пакетах FreeBSD; 312 занят — номера системы и предупреждение |
| Ядро: `vm.max_map_count` (отображения памяти процесса; в Linux по умолчанию 65530) | — | 262144 на всю машину на любой системе: conffile `/etc/sysctl.d/70-manticore.conf`, читается при следующей загрузке (пакет сразу его не ставит); на Ubuntu 24.04 и Debian 13, где 1048576, понижает до 262144 | 262144 только если у системы меньше, сейчас или после перезагрузки: `/etc/sysctl.d/70-azsupport-manticore.conf`, если файлы sysctl системы дают меньше при загрузке, а значение сейчас меньше — ставится сразу (в контейнере — предупреждение поставить на хосте); 262144 и больше, как 1048576 у Ubuntu 24.04 и Debian 13, не трогается; purge удаляет файл, если он не изменён |

[Образ Docker](facts/manticore-image.tsv) `manticoresearch/manticore:latest` от <!--n:image_day-->20.11.2026<!--/n--> — тот же пакет с теми же итогами
`readelf`: <!--n:image_size-->726<!--/n--> МБ, внутри Ubuntu 24.04.

## Manticore Search: что вы получаете

| Что | Подробно |
|---|---|
| **Свежие, две линии** | Manticore Search <!--n:v_manticore32-->32.2.27<!--/n-->, текущая линия, и <!--n:v_manticore14-->14.7.6<!--/n-->, последний выпуск линии 14, ставится одна из двух; их колоночные библиотеки <!--n:v_columnar32-->14.5.10<!--/n--> и <!--n:v_columnar14-->9.0.0<!--/n-->; версии, патчи и опции их пакетов FreeBSD из [azsupport/ports](https://github.com/azsupport/ports) |
| **Защищённые** | PIE, полный RELRO (BIND_NOW), защита стека и `_FORTIFY_SOURCE` в каждой программе и библиотеке, защита от stack clash, метки CET на Ubuntu; OpenSSL, zlib и среда C++ — системные; ICU <!--n:v_icu-->79.1<!--/n-->, RE2, zstd <!--n:v_zstd-->1.6.0<!--/n-->, expat <!--n:v_expat-->2.11.0<!--/n-->, xxHash <!--n:v_xxhash-->0.8.4<!--/n--> и Oniguruma <!--n:v_oniguruma-->6.9.10<!--/n--> — внутри, символы ICU, zstd и expat наружу не видны (не подменяют системные) |
| **Репликация** | Galera (`CREATE CLUSTER`), её модуль — в пакете |
| **Колоночные — по процессору** | колоночное хранение, вторичные индексы и библиотека KNN, каждая собрана под уровень пакета (v3, v2), под AVX2 и, у 32, под AVX-512 (F и VPOPCNTDQ): searchd берёт ту, что тянет процессор; какую он взял, проверяется в каждой сборке, как и то, что в сборках под AVX2 и под уровень нет ни одной инструкции AVX-512 |
| **Векторы** | KNN (HNSW) и автоэмбеддинги: локальные модели Hugging Face, скачиваются при первом использовании (Sentence Transformers; у 32 и GGUF), или API OpenAI, Voyage и Jina |
| **Конфиг** | `/usr/local/etc/manticore.conf` — скрипт, печатает `searchd` и `/usr/local/etc/manticore.d/*.conf`: там разделы `common` и `indexer` в любом режиме (`indexer.conf` с `mem_limit` 1024M — при установке, если в конфиге нет `indexer`; каждый раздел один раз) и таблицы в режиме plain: root:manticore, конфиг 640, каталог 750, пишет только root; таблицы plain, режим RT описан в нём; только 127.0.0.1 (9312, 9306 MySQL, 9308 HTTP) |
| **Пользователь** | `manticore` с uid и gid 312, как в пакетах FreeBSD, одинаковыми на каждом сервере; если 312 у другого — номера системы и предупреждение, у кого 312; пользователь `manticore`, который уже есть (например, от пакетов Manticore Software), остаётся со своими номерами |
| **Ядро** | `vm.max_map_count` 262144, который нужен searchd для многих или больших таблиц (он отображает их файлы в память), только если у системы меньше, сейчас или после перезагрузки: `/etc/sysctl.d/70-azsupport-manticore.conf`, если файлы sysctl системы дают меньше при загрузке (читаются, как их читает systemd-sysctl), а значение сейчас меньше — ставится сразу; 262144 и больше не трогается; purge удаляет файл, если он не изменён |
| **Логи** | каждый день в 00:00 своим таймером `manticore-logrotate.timer` (и после загрузки, если время пропущено), 14 файлов, сжатые; searchd переоткрывает логи, ни одна строка не теряется |
| **systemd** | `manticore.service` и `manticore@<имя>.service` для других searchd, у каждого свои конфиг, порты, данные и pid-файл; конфиг, чей `pid_file` не тот, что у юнита, отвергается сразу; при установке не включается; обновление перезапускает работающие searchd |
| **Проверены** | до публикации каждая сборка ставится через apt и работает: поиск, словари, кластер, обновление; проверок: <!--n:checks_manticore-->61–67<!--/n--> ([какие](facts/manticore-checks.ru.md), [по сборкам](facts/checks.tsv)) |
| **Обновляются через apt** | как FFmpeg и ImageMagick: новая сборка приходит с `apt upgrade` |

Не собрано, как и в портах FreeBSD:

- Buddy: по руководству Manticore он нужен поиску `fuzzy`, автосхеме, автошардингу, переименованию таблицы,
  `SHOW QUERIES`, `SHOW VERSION`, `BACKUP` и Kafka; searchd работает без него и пишет в лог
  `[BUDDY] no … found at …, disabled`;
- ONNX Runtime, который апстрим скачивает готовым: модель только с весами ONNX даёт ошибку, хотя руководство называет
  такие модели в 10–20 раз быстрее на процессоре, чем ту же модель в safetensors;
- источники ODBC и PostgreSQL для `indexer`.

## Пакеты

Репозиторий apt azsupport для Ubuntu 24.04 (noble) и 22.04 (jammy) и для Debian 13 (trixie) и 12 (bookworm), amd64:

- `azsupport-ffmpeg` — FFmpeg <!--n:v_ffmpeg-->9.1<!--/n--> (`/usr/local/bin/ffmpeg`, `ffprobe`), с кодеками NVIDIA и фильтрами CUDA;
- `azsupport-imagemagick7` — ImageMagick 7 (`/usr/local/bin/magick` и `convert`, `identify`…), со строгой политикой;
- `azsupport-manticore32` и `azsupport-manticore14` — Manticore Search 32 (текущая линия) и 14 (последний выпуск линии 14),
  ставится один из двух (`/usr/local/bin/searchd`, `indexer`, `indextool`…), с репликацией Galera, службы systemd
  `manticore` и `manticore@<имя>`, конфиг `/usr/local/etc/manticore.conf` на 127.0.0.1;
- `azsupport-manticore32-columnar` и `azsupport-manticore14-columnar` — их колоночное хранение, вторичные индексы и
  векторный поиск (KNN, embeddings);
- `azsupport-manticore-lemmatizer` — словари лемматизаторов обеих линий (`/usr/local/share/manticore/`: `de.pak`,
  `en.pak`, `ru.pak`, `uk.pak`) для `morphology = lemmatize_en` и других; если в конфиге нет раздела `common`, делает
  `/usr/local/etc/manticore.d/lemmatizer.conf` с `lemmatizer_base`.

Их собирает [azsupport/ports](https://github.com/azsupport/ports) (`tools/ubuntu/`, workflow `ubuntu.yml`: версии,
патчи и опции его пакетов FreeBSD, библиотеки внутри программ) и публикует в своих релизах
`azsupport-<система>-amd64<v3|v2>`: по релизу на каждую систему (`ubuntu24`, `ubuntu22`, `debian13`, `debian12`) и
каждый уровень процессора; сборка идёт на самой этой системе. Этот репозиторий делает из них репозиторий apt
(`tools/build.sh`, workflow `apt.yml`, на GitHub Pages: сразу после каждой новой сборки и по ежечасному расписанию,
которое GitHub запускает раз в несколько часов).

## Установка

Уровень процессора:

```
/lib64/ld-linux-x86-64.so.2 --help | grep supported
```

`x86-64-v3` (или `x86-64-v4`) — `v3` в конце строки ниже; только `x86-64-v2` — `v2`. Пакет не того уровня не встанет.

```
sudo install -d -m 0755 /etc/apt/keyrings
sudo curl -fsSL -o /etc/apt/keyrings/azsupport.gpg https://deb.azsupport.com/azsupport.gpg
echo "deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.com $(. /etc/os-release && echo "$ID${VERSION_ID%%.*}")/\$(ARCH)v3/" | sudo tee /etc/apt/sources.list.d/azsupport.list
sudo apt-get update
sudo apt-get install -y azsupport-ffmpeg azsupport-imagemagick7
```

Каталог системы (`ubuntu24`, `ubuntu22`, `debian13`, `debian12`) складывается из `ID` и `VERSION_ID` файла
`/etc/os-release`, а на место `$(ARCH)` apt подставляет архитектуру (`amd64`): на Ubuntu 24.04 строка —
`deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.com ubuntu24/$(ARCH)v3/`.
От root, где `sudo` не установлен (Debian с паролем root), — те же строки без `sudo`; где нет `curl` — сначала
`apt-get install -y curl ca-certificates`.

Manticore Search 32 (вместо пакетов Manticore Software, `manticore-server` и других, с которыми он конфликтует: та же
служба, порты и каталог данных `/var/lib/manticore`; линия 14 —
`azsupport-manticore14 azsupport-manticore14-columnar`):

```
sudo apt-get install -y azsupport-manticore32 azsupport-manticore32-columnar
sudo systemctl enable --now manticore
```

Словари лемматизаторов (`lemmatize_en`, `lemmatize_ru`, `lemmatize_de`…) — там, где они нужны таблицам:
`sudo apt-get install -y azsupport-manticore-lemmatizer`.

Обновления приходят с `apt-get upgrade`. Удалить: `sudo apt-get remove -y azsupport-ffmpeg azsupport-imagemagick7`
(и `azsupport-manticore32-columnar azsupport-manticore32` или пакеты линии 14, и `azsupport-manticore-lemmatizer`; данные
в `/var/lib/manticore` остаются).

## Сервер с прежней строкой

Строка `deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.dev noble v3`
(выпуски `noble`, `jammy`, `trixie` и `bookworm`, компоненты `v3` и `v2`) работает и дальше: deb.azsupport.dev отправляет
на deb.azsupport.com, а в выпусках лежат те же пакеты. Нынешняя строка на её место, того же уровня, ключ тот же:

```
l="$(sed -n -E 's/.*[ )](v[23])\/?$/\1/p' /etc/apt/sources.list.d/azsupport.list)"
echo "deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.com $(. /etc/os-release && echo "$ID${VERSION_ID%%.*}")/\$(ARCH)${l:-v3}/" | sudo tee /etc/apt/sources.list.d/azsupport.list
sudo apt-get update
```

Пакеты остаются как есть; следующие `apt-get upgrade` возьмёт уже по новой строке. `unattended-upgrades`, которому они
разрешены как `"azsupport:noble"` (`Allowed-Origins`), новой строки не увидит: выпуск (suite) у неё — её каталог. Обеим
подходит `"origin=azsupport,codename=noble"` в `Origins-Pattern`.

## Ключ

`066D1CFEC0E3E3FA2CBA4B64261ACA1444125709` — `aZ <github@azsupport.com>`, RSA 4096:

```
gpg --show-keys /etc/apt/keyrings/azsupport.gpg
```

## Раскладка

```
<ubuntu24|ubuntu22|debian13|debian12>/<package>_<version>_amd64<v3|v2>.deb
<ubuntu24|ubuntu22|debian13|debian12>/amd64<v3|v2>/Packages(.gz, .xz), Release, InRelease, Release.gpg
dists/<noble|jammy|trixie|bookworm>/<v3|v2>/binary-amd64/Packages(.gz, .xz)
dists/<noble|jammy|trixie|bookworm>/Release, InRelease, Release.gpg
azsupport.gpg, azsupport.asc
```

Файлы обоих уровней системы лежат рядом, уровень — в имени (`_all<v3|v2>` у словарей лемматизаторов, Architecture
`all`). У каждой системы и уровня — плоский репозиторий apt, его и читает строка выше; выпуски (`noble`, `jammy`…) с
компонентами `v3` и `v2` — для [серверов с прежней строкой](#сервер-с-прежней-строкой), ведут они к тем же файлам. Версия
перед самой новой остаётся рядом с ней и в `Packages` до следующей. Файлы каждой системы — её собственные сборки
(версии кончаются на `~ubuntu24.04`, `~ubuntu22.04`, `~debian13`, `~debian12`). Система и уровень, которые ports ещё не
опубликовал и которых нет и на сайте, пропускаются с предупреждением.

## Авторы и лицензии

- Этот репозиторий и сборки (сборка [azsupport/ports](https://github.com/azsupport/ports), `tools/ubuntu`):
  [aZsupport.com](https://azsupport.com) — аренда, настройка и администрирование выделенных веб-серверов на FreeBSD
  и Linux с 2004 года, с ежемесячным сопровождением (мониторинг 24/7, обновления безопасности, резервные копии) для
  проектов, где простой стоит денег.
- FFmpeg и ImageMagick: у каждого своя лицензия, она в его пакете (`/usr/local/share/licenses/ffmpeg/`,
  `/usr/local/share/licenses/ImageMagick7/`); у библиотек, встроенных в программы (x264, dav1d, libheif…), — свои, в
  `/usr/local/share/doc/<пакет>/licenses/<библиотека>/` каждого пакета, внутри которого библиотека; о лицензии FFmpeg —
  в разделе [Что здесь хуже](#что-здесь-хуже).
- Manticore Search (GPL-3.0-or-later) и Manticore Columnar (Apache-2.0): лицензии — в их пакетах
  (`/usr/local/share/licenses/manticore<линия>/`, `/usr/local/share/licenses/manticore<линия>-columnar/`), с
  библиотеками, встроенными в них (`/usr/local/share/doc/<пакет>/licenses/<библиотека>/`), и крейтами embeddings
  (`crates.txt`).
- Словари лемматизаторов (`azsupport-manticore-lemmatizer`): de, en и ru — словари AOT Алексея Сокирко и других
  ([sokirko74/aot](https://github.com/sokirko74/aot)), LGPL-2.1; uk — LGPL-2.1-or-later; лицензии — в пакете
  (`/usr/local/share/licenses/manticore-lemmatizer/`).
- Буквы картинок — контуры Inter Display проекта [Inter](https://github.com/rsms/inter), SIL Open Font License 1.1
  ([лицензия](tools/glyphs-OFL.txt)).
- Файлы этого репозитория, написанные для него: BSD-2-Clause, см. [LICENSE](LICENSE).
