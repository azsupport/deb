# deb.azsupport.dev

[English](README.md) · **Русский**

**FFmpeg <!--n:v_ffmpeg-->9.1<!--/n-->, ImageMagick 7 и Manticore Search 32 и 14 для Ubuntu 24.04 и 22.04 и Debian 13 и 12: свежие, защищённые,
только с тем, что нужно сайту, обновляются через `apt upgrade`.**

Не связано с Canonical, проектом Debian, FFmpeg, ImageMagick и Manticore Software. Предоставляется как есть, без гарантий, — [aZsupport.com](https://azsupport.com).

Каждое число ниже посчитано скриптами из открытых таблиц: [источники, команды замеров и как всё повторить](facts/README.ru.md).

## Содержание

- [Открытые уязвимости](#открытые-уязвимости)
- [Библиотеки и чужие файлы](#библиотеки-и-чужие-файлы)
- [Скорость и размер](#скорость-и-размер)
- [Что здесь хуже](#что-здесь-хуже)
- [Ubuntu и Debian подробно](#ubuntu-и-debian-подробно)
- [Что вы получаете](#что-вы-получаете)
- [Manticore Search: зачем](#manticore-search-зачем)
- [Manticore Search: что вы получаете](#manticore-search-что-вы-получаете)
- [Пакеты](#пакеты)
- [Установка](#установка)
- [Ключ](#ключ)
- [Раскладка](#раскладка)
- [Авторы и лицензии](#авторы-и-лицензии)

## Открытые уязвимости

<!--chart:cve-->
<picture><source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="charts/cve-ru-dark-narrow.svg"><source media="(max-width: 640px)" srcset="charts/cve-ru-light-narrow.svg"><source media="(prefers-color-scheme: dark)" srcset="charts/cve-ru-dark.svg"><img alt="Открытые уязвимости (CVE) в ffmpeg, ImageMagick и их библиотеках, без glibc системы. Ubuntu 22.04 (glibc: 5): пакеты Ubuntu и Debian — 515, пакеты этого сайта — 49; Ubuntu 24.04 (glibc: 5): 522, 53; Debian 12 (glibc: 31): 715, 57; Debian 13 (glibc: 11): 410, 56." src="charts/cve-ru-light.svg"></picture>
<!--/chart-->

Вместе с `ffmpeg` и `imagemagick` из Ubuntu и Debian на сервер приходят сотни библиотек, и `apt upgrade` этих уязвимостей не
закрывает: исправления либо нет вовсе, либо оно есть только у подписчиков Ubuntu Pro. Каждая CVE — со ссылкой на трекер:
[Ubuntu 22.04](facts/cve/ubuntu-22.04.tsv), [Ubuntu 24.04](facts/cve/ubuntu-24.04.tsv), [Debian 12](facts/cve/debian-12.tsv),
[Debian 13](facts/cve/debian-13.tsv); [наши](facts/cve/azsupport.tsv) — открытые и закрытые, у каждой — чем и почему.

### glibc: одна для всех программ

glibc — библиотека C самой системы, через неё работают почти все программы сервера. Её грузят и пакеты дистрибутива, и
пакеты этого сайта: один и тот же файл, одни и те же открытые CVE, поэтому на графике она отдельно. Исправление приходит с
`apt upgrade` системы, сразу всем программам. Внутрь ffmpeg её, в отличие от остальных библиотек, не вшить: во время работы он
загружает драйвер NVIDIA, а драйверу нужна glibc самой системы; внутрь ImageMagick — можно, но тогда исправления системы до него
перестали бы доходить.

<!--table:glibc-->
| Система | Как дистрибутив помечает открытые CVE своей glibc |
|---|---|
| Ubuntu 22.04 | `medium` 4, `negligible` 1; ещё 1 не оценена, в счёт не входит |
| Ubuntu 24.04 | `medium` 4, `negligible` 1; ещё 1 не оценена, в счёт не входит |
| Debian 12 | без пометки 11, `postponed` 9, `unimportant` 7, `no-dsa` 4 |
| Debian 13 | `unimportant` 7, `no-dsa` 4 |
<!--/table-->

Пометки Debian: `unimportant` — по его оценке, на собранные пакеты не влияет; `no-dsa` — слишком мелкая для своего бюллетеня;
`postponed` — исправят вместе с чем-то более важным ([его определения](https://security-team.debian.org/security_tracker.html)). `unimportant` здесь —
CVE <!--n:glibc_old-->2010–2019<!--/n--> годов, они открыты и в unstable; почему авторы glibc (о самой старой — Debian) не считают их уязвимостями — [по каждой](facts/cve/glibc.ru.md#что-говорят-авторы-о-старых).
В Debian 13 исправлены уже <!--n:glibc_12_fixed13-->20<!--/n--> из тех, что открыты в Debian 12. Обычная поддержка Debian 12 закончилась 12.07.2026, до
30.06.2028 его ведёт команда LTS ([сообщение Debian](https://www.debian.org/News/2026/20260712)).

Все по одной — [день, пометка, версия с исправлением, вызывают ли эту функцию наши программы](facts/cve/glibc.ru.md).

### Что ещё открыто у пакетов этого сайта

Остальные библиотеки — внутри программ и обновляются вместе с пакетом. Всё, что у нас ещё открыто, по библиотекам; одно число —
на каждой из четырёх систем:

<!--table:left-->
| Библиотека | Открыто | Можно ли вшить? |
|---|---|---|
| библиотека C++ (GCC) | Ubuntu 22.04 — 1, Ubuntu 24.04 — 5, Debian 12 — 7, Debian 13 — 7 | да: библиотека C++, нужна только ImageMagick; со следующей сборки — внутри программы |
| bzip2 | Debian 12 — 1, Debian 13 — 1 | да: со следующей сборки — внутри программ |
| zlib | Debian 12 — 1 | да: со следующей сборки — внутри программ |
| FFmpeg | 44 | уже внутри программ; исправления — наши или авторов — придут со следующей сборкой |
| expat | 3 | уже внутри программ; исправления — наши или авторов — придут со следующей сборкой |
| ImageMagick | 1 | маленькая копия снимка в данных EXIF остаётся прежней, когда картинку меняют; `-strip` её убирает. Исправления у авторов нет; Debian помечает её `unimportant` |
<!--/table-->

## Библиотеки и чужие файлы

<!--chart:libraries-->
<picture><source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="charts/libraries-ru-dark-narrow.svg"><source media="(max-width: 640px)" srcset="charts/libraries-ru-light-narrow.svg"><source media="(prefers-color-scheme: dark)" srcset="charts/libraries-ru-dark.svg"><img alt="Библиотеки и модули, которые грузят ffmpeg и ImageMagick. грузится: Ubuntu 22.04: пакеты Ubuntu и Debian — 356, пакеты этого сайта — 6; Ubuntu 24.04: 367, 6; Debian 12: 367, 6; Debian 13: 379, 6. из них без полного RELRO (BIND_NOW): Ubuntu 22.04: 232, 5; Ubuntu 24.04: 215, 3; Debian 12: 222, 5; Debian 13: 220, 3." src="charts/libraries-ru-light.svg"></picture>
<!--/chart-->

Чужой файл разбирает каждая из этих библиотек, и в каждой может быть ошибка. Без полного RELRO таблица адресов функций
открыта для записи, и через неё ошибка в памяти превращается в выполнение чужого кода
([как это работает](https://www.redhat.com/en/blog/hardening-elf-binaries-using-relocation-read-only-relro)). Каждый файл —
пакет, версия, что о нём говорит `readelf`: [elf.tsv](facts/elf.tsv).

Имя файла, который прислал посетитель, ничего не значит. Вот что делают с такими файлами пакеты дистрибутивов в своих настройках;
пакеты этого сайта отклоняют все ([команды и ответы](facts/uploads.tsv), [сами файлы](tools/measure/uploads.py)):

<!--table:uploads-->
| Что прислали сайту | Срабатывает у пакетов |
|---|---|
| SVG под именем `photo.png`: в картинке — текст файла сервера | Ubuntu 22.04, Ubuntu 24.04 |
| PostScript под именем `photo.jpg`: его выполняет Ghostscript | Ubuntu 24.04, Debian 13 |
| список под именем `video.mp4`: на выходе — другое видео сервера | Ubuntu 22.04, Ubuntu 24.04, Debian 12, Debian 13 |
| имя `text:<файл>` вместо картинки: файл нарисован | Ubuntu 22.04, Ubuntu 24.04, Debian 13 |
| имя `msl:<файл>` вместо картинки: сценарий ImageMagick пишет файлы | Ubuntu 22.04, Debian 13 |
<!--/table-->

## Скорость и размер

Одна и та же работа программами из Ubuntu 24.04 и отсюда, по очереди, на одной машине с 4 потоками. Фото — 9,4 мегапикселя, на выходе
1280 px в ширину; видео — 12 секунд 1080p.

<!--table:speed-->
| Та же работа | Ubuntu 24.04 | Здесь | Здесь это |
|---|---|---|---|
| запуск ffmpeg | 28 мс | 0,9 мс | **в 32 раза быстрее** |
| видео в AV1, 720p | 12,3 с | 5,1 с | **в 2,4 раза быстрее** |
| фото в AVIF | 419 мс | 261 мс | **на 38% быстрее** |
| фото HEIC в JPEG | не открывает | 673 мс | **можно** |
| кадр видео в JPEG | 280 мс | 267 мс | так же |
| видео в H.264, 720p | 7,0 с | 6,9 с | так же |
| фото в WebP | 240 мс | 299 мс | на 24% дольше |
| фото в JPEG | 180 мс | 320 мс | на 78% дольше |
| 24 превью, JPEG | 348 мс | 838 мс | в 2,4 раза дольше |
<!--/table-->

ImageMagick отсюда работает в один поток, а JPEG сжимает кодером mozjpeg: ждать дольше, но процессора на то же фото уходит меньше — <!--n:photo_cpu_ours-->319<!--/n--> мс против <!--n:photo_cpu_his-->456<!--/n-->, а занятому серверу важно именно это.

<!--table:size-->
| Файл того же качества | Ubuntu 24.04 | Здесь | Здесь он |
|---|---|---|---|
| фото, JPEG | 57 КБ | 49 КБ | **на 14% меньше** |
| фото, WebP | один размер при любом `-quality` | 51 КБ | **слушает `-quality`** |
| фото, AVIF | 45 КБ | 54 КБ | на 20% больше |
| видео, H.264 | 8,3 МБ | 8,3 МБ | такой же |
| видео, AV1 | 5,9 МБ | 6,9 МБ | на 17% больше |
<!--/table-->

AVIF и AV1 здесь сжимает SVT-AV1: он быстрее, но при настройках по умолчанию сжимает слабее. Качество мерили программы, а не глаз:
SSIMULACRA2 на 24 фото, VMAF на трёх роликах.

[Ubuntu 22.04, Debian 12 и 13, память, процессор, разброс, команды, прогоны](facts/speed.ru.md).

## Что здесь хуже

- **Поддержка.** Пакеты собирает и проверяет один администратор, без договора и гарантий. За пакетами дистрибутива — команда
  безопасности, за Ubuntu Pro — компания.
- **Исправления вшитых библиотек приходят только отсюда.** `apt upgrade` самой системы до них не доходит: нет новой сборки — нет и
  исправления ([что внутри, по версиям](facts/inside.tsv)).
- **Форматов меньше.** ffmpeg читает <!--n:demuxers_ours-->9<!--/n--> форматов против <!--n:demuxers_his-->340–366<!--/n-->, декодеров <!--n:decoders_ours-->27<!--/n--> против <!--n:decoders_his-->507–537<!--/n-->,
  кодеров <!--n:encoders_ours-->11<!--/n--> против <!--n:encoders_his-->209–225<!--/n-->: нет HLS, DASH и субтитров, кодеров VP9, Opus и MP3, а HEVC кодирует только видеокарта.
  ImageMagick открывает <!--n:coders_ours-->32<!--/n--> формата против <!--n:coders_his-->247–271<!--/n-->: нет SVG, PDF, TIFF и PSD ([полные списки](facts/formats.tsv)).
- **JPEG и WebP ждать дольше**, а превью из маленьких фото — и процессора не меньше: это цена mozjpeg и одного потока.
- **ImageMagick берёт больше памяти**: <!--n:photo_rss_ours-->160<!--/n--> МБ против <!--n:photo_rss_his-->109<!--/n--> на одном и том же фото, Ubuntu 24.04. ffmpeg — наоборот, меньше: <!--n:x264_rss_ours-->304<!--/n--> против <!--n:x264_rss_his-->361<!--/n--> МБ на видео 720p.
- **Только программы, без библиотек.** Расширению imagick для PHP, libvips и другим нужны библиотеки дистрибутива — со всеми их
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
| [ImageMagick](https://launchpad.net/ubuntu/+source/imagemagick) | 6.9.11-60, последнее бесплатное обновление — 19.07.2024; ImageMagick 7 нет | 6.9.12-98, с пакета от 31.03.2024 бесплатных обновлений нет; ImageMagick 7 нет |
| CVE с графика: исправлены, но только для подписчиков Ubuntu Pro | 438 | 430 |
| — не исправлены нигде, даже в Pro | 77 | 92 |
| — какой приоритет им даёт Ubuntu | `medium` 480, `low` 25, `negligible` 9, без приоритета 1 | `medium` 500, `low` 14, `negligible` 7, без приоритета 1 |
| — с номерами 2023 года и старше; самая старая | 78; CVE-2016-3715 | 48; CVE-2016-3715 |
| Сверх графика: Ubuntu их ещё не оценила (needs-triage) | 349 | 344 |
| Сверх графика: трекер Ubuntu их не считает, а по данным Debian или записи CVE эта версия затронута ([наша сверка](facts/cve/extra.tsv)) | 0 (и возможно ещё 45) | 9 (и возможно ещё 51) |
<!--/table-->

В Debian `ffmpeg` и `imagemagick` лежат в main, но [трекер безопасности Debian](https://security-tracker.debian.org/tracker/) держит
многие их уязвимости открытыми в выпуске: исправленной версии для него нет вовсе.

<!--table:debian-->
| Что | Debian 12 | Debian 13 |
|---|---|---|
| [ffmpeg](https://tracker.debian.org/pkg/ffmpeg) | 5.1.9 от 13.05.2026 | 7.1.6 от 04.12.2026 |
| [ImageMagick](https://tracker.debian.org/pkg/imagemagick) | 6.9.11-60; ImageMagick 7 нет | 7.1.1-43 от 25.11.2026 |
| CVE с графика по пометкам Debian: `unimportant` | 112 | 88 |
| — `ignored`: исправлять в этом выпуске не будут | 20 | 4 |
| — `postponed` | 103 | 67 |
| — `no-dsa` | 42 | 142 |
| — без пометки | 438 | 109 |
| — с номерами 2023 года и старше; самая старая | 81; CVE-2005-0406 | 54; CVE-2005-0406 |
| Сверх графика: трекер Debian их не считает, а по данным Ubuntu или записи CVE эта версия затронута ([наша сверка](facts/cve/extra.tsv)) | 2 (и возможно ещё 32) | 3 (и возможно ещё 24) |
<!--/table-->

Наша сверка — отдельный счёт, к графику она не прибавляется: CVE тех же исходных пакетов, для которых у трекера дистрибутива в этом
выпуске нет записи (или он считает выпуск не затронутым), а другой дистрибутив находит их в той же версии апстрима или их запись в
CVE List эту версию включает. «Возможно» — те, что данные не решают: в записи нет версий, граница — в другой линии версий или
источники расходятся.

## Что вы получаете

<!--chart:install-->
<picture><source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="charts/install-ru-dark-narrow.svg"><source media="(max-width: 640px)" srcset="charts/install-ru-light-narrow.svg"><source media="(prefers-color-scheme: dark)" srcset="charts/install-ru-dark.svg"><img alt="Что apt-get install ffmpeg и ImageMagick приносит на чистый сервер. пакетов: Ubuntu 22.04: ffmpeg imagemagick из Ubuntu и Debian — 243, azsupport-ffmpeg azsupport-imagemagick7 — 5; Ubuntu 24.04: 321, 5; Debian 12: 281, 4; Debian 13: 312, 5. МБ на диске: Ubuntu 22.04: 591, 80; Ubuntu 24.04: 822, 91; Debian 12: 726, 81; Debian 13: 813, 92." src="charts/install-ru-light.svg"></picture>
<!--/chart-->

| Что | Подробно |
|---|---|
| **Свежие** | FFmpeg <!--n:v_ffmpeg-->9.1<!--/n--> и ImageMagick <!--n:v_imagemagick-->7.1.2<!--/n--> и свежие их библиотеки (libheif, libde265, dav1d, SVT-AV1, x264, FreeType, libpng, libwebp…), все внутри программ ([версии и суммы](facts/inside.tsv)) |
| **Защищённые** | PIE, полный RELRO (BIND_NOW), `_FORTIFY_SOURCE`, защита стека и защита от stack clash в каждой программе ([readelf](facts/elf.tsv)) |
| **Только то, что нужно сайту** | ffmpeg: короткий список форматов и декодеров, из протоколов — только `file` и `pipe`; ImageMagick: JPEG, PNG, WebP, GIF, BMP, HEIC и AVIF и политика, которая отклоняет остальное (SVG, PDF, PostScript, MSL, TIFF, `text:`, адреса, файлы `@`) |
| **JPEG легче** | ImageMagick и собственный кодер JPEG в ffmpeg на mozjpeg; точный DCT при любом качестве; превью прямо из кадра видео — одним сжатием и в его цветах |
| **Играет везде** | H.264 всегда 8 бит 4:2:0 в ограниченном диапазоне — такое играют телефоны и Safari, и из источника в 10 бит или 4:2:2 тоже; пакеты дистрибутивов такой источник отдают как есть, и он не играет ([проверка](facts/playback.tsv)) |
| **NVIDIA** | NVENC (H.264, HEVC, AV1), NVDEC и фильтры CUDA при драйвере 530.41 и новее; без видеокарты ffmpeg работает как обычно |
| **Проверены** | тесты пакетов FreeBSD из [azsupport/ports](https://github.com/azsupport/ports): около 200 проверок ffmpeg и 80 ImageMagick на всех восьми сборках (четыре выпуска, два уровня процессора) |
| **Обновляются через apt** | репозиторий собирается заново сразу после каждой сборки и приходит с `apt upgrade`; предыдущая версия остаётся в пуле — путь назад |

## Manticore Search: зачем

В Debian и Ubuntu Manticore Search нет: только Sphinx 2.2.11 от 19.07.2016 (Debian main, Ubuntu universe) —
поисковый сервер, продолжением которого Manticore стал в 2017 году. Manticore Software даёт Manticore в своём
репозитории apt и образом Docker; в Snap Store нет ни того, ни другого.

<!--chart:manticore-->
<picture><source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="charts/manticore-ru-dark-narrow.svg"><source media="(max-width: 640px)" srcset="charts/manticore-ru-light-narrow.svg"><source media="(prefers-color-scheme: dark)" srcset="charts/manticore-ru-dark.svg"><img alt="Manticore Search 32: размер пакетов. скачать, МБ: Ubuntu 22.04: manticore от Manticore Software — 149, azsupport-manticore32 с колоночными библиотеками — 57; Ubuntu 24.04: 149, 57; Debian 12: 149, 57; Debian 13: 149, 57. на диске, МБ: Ubuntu 22.04: 607, 380; Ubuntu 24.04: 607, 383; Debian 12: 607, 380; Debian 13: 607, 391." src="charts/manticore-ru-light.svg"></picture>
<!--/chart-->

Линия 14 с колоночными библиотеками: скачать <!--n:manticore14_down-->50–51<!--/n--> МБ, на диске <!--n:manticore14_disk-->327–335<!--/n--> МБ. На четырёх системах — [версии и размеры из apt](facts/manticore.tsv),
[`readelf` каждой программы и библиотеки](facts/manticore-elf.tsv), [служба: права, логи, ядро](facts/manticore-service.tsv):

| Что | Sphinx в Debian и Ubuntu | Manticore Software (repo.manticoresearch.com) | Здесь |
|---|---|---|---|
| Версия | 2.2.11 от 19.07.2016 | <!--n:theirs_manticore-->32.1.3<!--/n--> от 20.11.2026; Ubuntu 24.04 и Debian 13 получают сборки для 22.04 и 12 | <!--n:v_manticore32-->32.2.25<!--/n--> и <!--n:v_manticore14-->14.7.6<!--/n--> — последний выпуск линии 14; собраны на каждом выпуске |
| OpenSSL | не использует | OpenSSL <!--n:theirs_openssl_searchd-->3.6.1<!--/n--> вкомпилирован в searchd, <!--n:theirs_openssl_php-->3.5.9<!--/n--> — в `manticore-executor` (PHP для Buddy): обновления OpenSSL системы до них не доходят | системный, у searchd и Galera: его обновления до них доходят |
| Полный RELRO (BIND_NOW) | Ubuntu: да; Debian: нет | ни в одной из 6 программ (searchd, indexer…), ни в библиотеках колоночной, вторичной, KNN и Galera | в каждой программе и библиотеке |
| Защита стека | в каждой программе | Ubuntu: 6 программ; Debian: ни одной; из библиотек — только embeddings | в каждой программе и библиотеке |
| `_FORTIFY_SOURCE` (вызовов функций `__*_chk`) | 12–13 в searchd | 2 в searchd на Ubuntu, 0 на Debian, 0 в остальных программах; из библиотек — только embeddings (7) | <!--n:fortify_searchd-->15–17<!--/n--> в searchd, <!--n:fortify_prog-->13–15<!--/n--> в остальных программах, <!--n:fortify_lib-->3–10<!--/n--> в каждой библиотеке |
| Метки CET (IBT, SHSTK) | Ubuntu: да; Debian: нет | нет | Ubuntu 24.04: программы и библиотеки на C++; 22.04: библиотеки на C++; Debian: нет |
| Логи | раз в неделю, 4 файла | раз в неделю, 10 файлов, `copytruncate`: что searchd пишет между копированием и обрезкой, теряется | каждый день в 00:00, 14 файлов, searchd переоткрывает их (USR1) |
| Конфиг | только образец (`sphinx-min.conf.dist`) | `/etc/manticoresearch/manticore.conf` пользователя `manticore`, читают все (644) | `/usr/local/etc/manticore.conf` у root, читает группа `manticore` (640) |
| Каталоги данных и логов | — | открыты всем (755) | 750 |
| Пользователь `manticore` | — | номера, которые даёт система (в чистых контейнерах проверки: uid 100–101, gid 101–102) | uid и gid 312 на каждом сервере, как в пакетах FreeBSD; 312 занят — номера системы и предупреждение |
| Ядро: `vm.max_map_count` (отображения памяти процесса; в Linux по умолчанию 65530) | — | 262144 на всю машину на любой системе: conffile `/etc/sysctl.d/70-manticore.conf`, читается при следующей загрузке (пакет сразу его не ставит); на Ubuntu 24.04 и Debian 13, где 1048576, понижает до 262144 | 262144 только если у системы меньше, сейчас или после перезагрузки: `/etc/sysctl.d/70-azsupport-manticore.conf`, если файлы sysctl системы дают меньше при загрузке, а значение сейчас меньше — ставится сразу (в контейнере — предупреждение поставить на хосте); 262144 и больше, как 1048576 у Ubuntu 24.04 и Debian 13, не трогается; purge удаляет файл, если он не изменён |

[Образ Docker](facts/manticore-image.tsv) `manticoresearch/manticore:latest` от 20.11.2026 — тот же пакет 32.1.3 с теми же итогами `readelf`:
726 МБ, внутри Ubuntu 24.04.

## Manticore Search: что вы получаете

| Что | Подробно |
|---|---|
| **Свежие, две линии** | Manticore Search <!--n:v_manticore32-->32.2.25<!--/n-->, текущая линия, и <!--n:v_manticore14-->14.7.6<!--/n-->, последний выпуск линии 14, ставится одна из двух; их колоночные библиотеки <!--n:v_columnar32-->14.5.10<!--/n--> и <!--n:v_columnar14-->9.0.0<!--/n-->; версии, патчи и опции их пакетов FreeBSD из [azsupport/ports](https://github.com/azsupport/ports) |
| **Защищённые** | PIE, полный RELRO (BIND_NOW), защита стека и `_FORTIFY_SOURCE` в каждой программе и библиотеке, защита от stack clash, метки CET на Ubuntu; OpenSSL, zlib и среда C++ — системные; ICU <!--n:v_icu-->79.1<!--/n-->, RE2, zstd <!--n:v_zstd-->1.6.0<!--/n-->, expat <!--n:v_expat-->2.11.0<!--/n-->, xxHash <!--n:v_xxhash-->0.8.4<!--/n--> и Oniguruma <!--n:v_oniguruma-->6.9.10<!--/n--> — внутри, символы ICU, zstd и expat наружу не видны (не подменяют системные) |
| **Репликация** | Galera (`CREATE CLUSTER`), её модуль — в пакете |
| **Колоночные — по процессору** | колоночное хранение, вторичные индексы и библиотека KNN, каждая собрана под уровень пакета (v3, v2), под AVX2 и, у 32, под AVX-512 (F и VPOPCNTDQ): searchd берёт ту, что тянет процессор; какую он взял, проверяется в каждой сборке, как и то, что в сборках под AVX2 и под уровень нет ни одной инструкции AVX-512 |
| **Векторы** | KNN (HNSW) и автоэмбеддинги: локальные модели Hugging Face, скачиваются при первом использовании (Sentence Transformers; у 32 и GGUF), или API OpenAI, Voyage и Jina |
| **Конфиг** | `/usr/local/etc/manticore.conf` — скрипт, печатает `searchd` и `/usr/local/etc/manticore.d/*.conf`: там разделы `common` и `indexer` в любом режиме (`indexer.conf` с `mem_limit` 1024M — при установке, если в конфиге нет `indexer`; каждый раздел один раз) и таблицы в режиме plain: root:manticore, конфиг 640, каталог 750, пишет только root; таблицы plain, режим RT описан в нём; только 127.0.0.1 (9312, 9306 MySQL, 9308 HTTP) |
| **Пользователь** | `manticore` с uid и gid 312, как в пакетах FreeBSD, одинаковыми на каждом сервере; если 312 у другого — номера системы и предупреждение, у кого 312; пользователь `manticore`, который уже есть (например, от пакетов Manticore Software), остаётся со своими номерами |
| **Ядро** | `vm.max_map_count` 262144, который нужен searchd для многих или больших таблиц (он отображает их файлы в память), только если у системы меньше, сейчас или после перезагрузки: `/etc/sysctl.d/70-azsupport-manticore.conf`, если файлы sysctl системы дают меньше при загрузке (читаются, как их читает systemd-sysctl), а значение сейчас меньше — ставится сразу; 262144 и больше не трогается; purge удаляет файл, если он не изменён |
| **Логи** | каждый день в 00:00 своим таймером `manticore-logrotate.timer` (и после загрузки, если время пропущено), 14 файлов, сжатые; searchd переоткрывает логи, ни одна строка не теряется |
| **systemd** | `manticore.service` и `manticore@<имя>.service` для других searchd, у каждого свои конфиг, порты, данные и pid-файл; конфиг, чей `pid_file` не тот, что у юнита, отвергается сразу; при установке не включается; обновление перезапускает работающие searchd |
| **Проверены** | каждая из восьми сборок каждой линии ставится через apt и запускается: 61 (14) и 63 (32) проверки на Ubuntu (с systemd), 57 и 59 в контейнерах Debian (16.12.2026): пользователь (312) и права, библиотеки, которые грузит searchd, RT-таблица со stem_enru, icu_chinese и jieba_chinese, лемматизаторы со словарями `azsupport-manticore-lemmatizer` (en, ru_all и de; de_v2 и uk в 32), разделы `manticore.d` и перенесённый конфиг, ротация, обновление, кластер Galera, колоночная таблица с KNN, сборка библиотек под процессор, удаление, 312, занятый другим пользователем (номера системы и предупреждение), и `vm.max_map_count`: значение при загрузке, как его читает systemd-sysctl, ни один файл его не задаёт (файл записан; 65530 поставлен в 262144 сразу), файл системы с 1048576 (файла нет), смена линии через `apt-get install --purge` и в два шага (файл на месте), `/proc/sys` только для чтения (предупреждение, установка идёт дальше), обновление (изменённый файл остаётся, записанный удаляется, когда не нужен), файл, читаемый после, с меньшим значением (предупреждение), purge (записанный удаляется, изменённый остаётся) |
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
`azsupport-<ubuntu24|ubuntu22|debian13|debian12>-amd64<v3|v2>` (каждый собран на своём выпуске); этот репозиторий
делает из них репозиторий apt (`tools/build.sh`, workflow `apt.yml`, на GitHub Pages: сразу после каждой новой сборки
и по ежечасному расписанию, которое GitHub запускает раз в несколько часов).

## Установка

Уровень процессора:

```
/lib64/ld-linux-x86-64.so.2 --help | grep supported
```

`x86-64-v3` (или `x86-64-v4`) — компонент `v3`; только `x86-64-v2` — `v2`. Пакет не того уровня не встанет.

```
sudo install -d -m 0755 /etc/apt/keyrings
sudo curl -fsSL -o /etc/apt/keyrings/azsupport.gpg https://deb.azsupport.dev/azsupport.gpg
echo "deb [signed-by=/etc/apt/keyrings/azsupport.gpg] https://deb.azsupport.dev $(. /etc/os-release && echo $VERSION_CODENAME) v3" | sudo tee /etc/apt/sources.list.d/azsupport.list
sudo apt-get update
sudo apt-get install -y azsupport-ffmpeg azsupport-imagemagick7
```

Выпуск (`noble`, `jammy`, `trixie`, `bookworm`) — из `/etc/os-release`. От root, где `sudo` не установлен (Debian с
паролем root), — те же строки без `sudo`; где нет `curl` — сначала `apt-get install -y curl ca-certificates`.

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

## Ключ

`066D1CFEC0E3E3FA2CBA4B64261ACA1444125709` — `aZ <github@azsupport.com>`, RSA 4096:

```
gpg --show-keys /etc/apt/keyrings/azsupport.gpg
```

## Раскладка

```
pool/<v3|v2>/a/<package>/<package>_<version>_amd64.deb
dists/<noble|jammy|trixie|bookworm>/<v3|v2>/binary-amd64/Packages(.gz, .xz)
dists/<noble|jammy|trixie|bookworm>/Release, InRelease, Release.gpg
azsupport.gpg, azsupport.asc
```

Версия перед самой новой остаётся в пуле и в `Packages` до следующей. Файлы каждого выпуска — его собственные сборки
(версии кончаются на `~ubuntu24.04`, `~ubuntu22.04`, `~debian13`, `~debian12`). Выпуск и уровень, которые ports ещё не
опубликовал и которых нет и на сайте, пропускаются с предупреждением.

## Авторы и лицензии

- Этот репозиторий и сборки (сборка [azsupport/ports](https://github.com/azsupport/ports), `tools/ubuntu`):
  [aZsupport.com](https://azsupport.com) — аренда, настройка и администрирование выделенных веб-серверов на FreeBSD
  и Linux с 2004 года, с ежемесячным сопровождением (мониторинг 24/7, обновления безопасности, резервные копии) для
  проектов, где простой стоит денег.
- FFmpeg и ImageMagick: у каждого своя лицензия, она в его пакете (`/usr/local/share/licenses/ffmpeg/`,
  `/usr/local/share/licenses/ImageMagick7/`); у библиотек, встроенных в программы (x264, dav1d, libheif…), — свои, в
  `/usr/local/share/doc/<пакет>/licenses/<библиотека>/` каждого пакета, внутри которого библиотека; о лицензии FFmpeg —
  в разделе [Что вы получаете](#что-вы-получаете).
- Manticore Search (GPL-3.0-or-later) и Manticore Columnar (Apache-2.0): лицензии — в их пакетах
  (`/usr/local/share/licenses/manticore<линия>/`, `/usr/local/share/licenses/manticore<линия>-columnar/`), с
  библиотеками, встроенными в них (`/usr/local/share/doc/<пакет>/licenses/<библиотека>/`), и крейтами embeddings
  (`crates.txt`).
- Словари лемматизаторов (`azsupport-manticore-lemmatizer`): de, en и ru — словари AOT Алексея Сокирко и других
  ([sokirko74/aot](https://github.com/sokirko74/aot)), LGPL-2.1; uk — LGPL-2.1-or-later; лицензии — в пакете
  (`/usr/local/share/licenses/manticore-lemmatizer/`).
- Файлы этого репозитория, написанные для него: BSD-2-Clause, см. [LICENSE](LICENSE).
