# deb.azsupport.dev

[English](README.md) · **Русский**

**FFmpeg 9.1 и ImageMagick 7 для Ubuntu 24.04 и 22.04 и Debian 13 и 12: свежие, защищённые, только с теми форматами,
что нужны сайту, обновляются через `apt upgrade`.**

Не связано с Canonical, проектом Debian, FFmpeg и ImageMagick. Предоставляется как есть, без гарантий, — [aZsupport.com](https://azsupport.com).

## Содержание

- [Зачем](#зачем)
- [Что вы получаете](#что-вы-получаете)
- [Пакеты](#пакеты)
- [Установка](#установка)
- [Ключ](#ключ)
- [Раскладка](#раскладка)
- [Авторы и лицензии](#авторы-и-лицензии)

## Зачем

В Ubuntu `ffmpeg` и `imagemagick` лежат в universe: бесплатный `apt upgrade` исправлений безопасности им не приносит,
Ubuntu отдаёт их только подписчикам Ubuntu Pro. По данным самой Ubuntu (бюллетени USN и её записи CVE, OSV и VEX), подсчёт <!--n:ubuntu_day-->07.12.2026<!--/n-->:

| Что | Ubuntu 22.04 | Ubuntu 24.04 |
|---|---|---|
| ffmpeg | 4.4.2, последнее бесплатное обновление — 19.05.2022 | 6.1.1, с пакета от 05.04.2024 бесплатных обновлений нет |
| ImageMagick | 6.9.11-60, ImageMagick 7 нет | 6.9.12-98, ImageMagick 7 нет |
| CVE, которые Ubuntu исправила, но без Pro они открыты (ffmpeg, ImageMagick и библиотеки, которые они грузят) | <!--n:ubuntu_2204-->352<!--/n--> | <!--n:ubuntu_2404-->327<!--/n--> |
| CVE, уязвимые по Ubuntu и не исправленные нигде, даже в Pro | <!--n:ubuntu_2204_vuln-->157<!--/n--> | <!--n:ubuntu_2404_vuln-->179<!--/n--> |
| **Всего CVE, открытых без Pro** | **<!--n:ubuntu_2204_open-->506<!--/n-->** | **<!--n:ubuntu_2404_open-->505<!--/n-->** |
| CVE, которые Ubuntu ещё не оценила (needs-triage) | <!--n:ubuntu_2204_triage-->273<!--/n--> | <!--n:ubuntu_2404_triage-->262<!--/n--> |
| Ещё CVE, которых трекер Ubuntu не считает: по данным Debian или записи CVE эта версия затронута (наша сверка) | <!--n:ubuntu_2204_extra-->3<!--/n--> (и возможно ещё <!--n:ubuntu_2204_extra_possible-->43<!--/n-->) | <!--n:ubuntu_2404_extra-->30<!--/n--> (и возможно ещё <!--n:ubuntu_2404_extra_possible-->43<!--/n-->) |

В Debian `ffmpeg` и `imagemagick` лежат в main, но трекер безопасности Debian держит многие их уязвимости открытыми
в выпуске: исправленной версии для него нет вовсе. По трекеру, подсчёт <!--n:debian_day-->07.12.2026<!--/n-->:

| Что | Debian 12 | Debian 13 |
|---|---|---|
| ffmpeg | 5.1.9 | 7.1.5 |
| ImageMagick | 6.9.11-60, ImageMagick 7 нет | 7.1.1-43 |
| CVE, открытые в выпуске, без исправления вовсе (ffmpeg, ImageMagick и библиотеки, которые они грузят) | <!--n:debian_12-->664<!--/n--> | <!--n:debian_13-->359<!--/n--> |
| Ещё CVE, которых трекер Debian не считает: по данным Ubuntu или записи CVE эта версия затронута (наша сверка) | <!--n:debian_12_extra-->1<!--/n--> (и возможно ещё <!--n:debian_12_extra_possible-->29<!--/n-->) | <!--n:debian_13_extra-->2<!--/n--> (и возможно ещё <!--n:debian_13_extra_possible-->19<!--/n-->) |

Последняя строка каждой таблицы — наша сверка, она считается отдельно от строк выше и к ним не прибавляется: CVE тех
же исходных пакетов, для которых у трекера дистрибутива в этом выпуске нет записи (или он считает выпуск не
затронутым), а другой дистрибутив (Debian для Ubuntu, Ubuntu для Debian) находит их в той же версии апстрима или их
запись в CVE List эту версию включает. «Возможно» — те, что данные не решают: в записи нет версий, граница — в другой
линии версий или источники расходятся.

А серверу, который превращает загруженные файлы в видео и картинки, нужно меньше форматов, а не больше: ffmpeg Ubuntu
читает 341 (22.04) и 367 (24.04) форматов и знает 35 и 40 сетевых протоколов; её ImageMagick открывает SVG, сценарии
MSL и текстовые файлы сервера (`text:`), а на 24.04 — ещё и PostScript через Ghostscript.

## Что вы получаете

| Что | Подробно |
|---|---|
| **Свежие** | FFmpeg 9.1 и ImageMagick 7.1.2 и свежие их библиотеки (libheif, libde265, dav1d, SVT-AV1, x264, FreeType, libpng, libwebp…), все внутри программ: у системы ffmpeg берёт только libc, libm и zlib |
| **Защищённые** | PIE, полный RELRO (BIND_NOW), `_FORTIFY_SOURCE=2`, защита стека и защита от stack clash в каждой программе; ffmpeg Ubuntu 24.04 грузит 215 библиотек, у 80 из них нет BIND_NOW, её ImageMagick — 232 библиотеки и модуля, у 164 нет |
| **Только то, что нужно сайту** | ffmpeg: короткий список форматов и декодеров, из протоколов — только `file` и `pipe`; ImageMagick: JPEG, PNG, WebP, GIF, BMP, HEIC и AVIF и политика, которая отклоняет остальное (SVG, PDF, PostScript, MSL, TIFF, `text:`, адреса, файлы `@`) |
| **JPEG легче** | ImageMagick и собственный кодер JPEG в ffmpeg на mozjpeg: при том же качестве файл на 6,5% меньше, чем с libjpeg-turbo (медиана по 24 фото); точный DCT при любом качестве; превью прямо из кадра видео — одним сжатием и в его цветах |
| **Играет везде** | H.264 всегда 8 бит 4:2:0 в ограниченном диапазоне — такое играют телефоны и Safari, и из источника в 10 бит или 4:2:2 тоже |
| **NVIDIA** | NVENC (H.264, HEVC, AV1), NVDEC и фильтры CUDA при драйвере 530.41 и новее; без видеокарты ffmpeg работает как обычно |
| **Проверены** | тесты пакетов FreeBSD из [azsupport/ports](https://github.com/azsupport/ports): около 200 проверок ffmpeg и 80 ImageMagick на всех восьми сборках (четыре выпуска, два уровня процессора) |
| **Обновляются через apt** | репозиторий собирается заново сразу после каждой сборки и приходит с `apt upgrade`; предыдущая версия остаётся в пуле — путь назад |

FFmpeg собран с AAC-кодером `libfdk_aac` (`--enable-nonfree`): такую сборку FFmpeg называет нераспространяемой; она
здесь под ответственность владельца, пока не уйдёт несвободная часть, как и его пакет для FreeBSD в
[azsupport/ports](https://github.com/azsupport/ports/blob/main/README.ru.md#сервер-репозитория-az).

## Пакеты

Репозиторий apt azsupport для Ubuntu 24.04 (noble) и 22.04 (jammy) и для Debian 13 (trixie) и 12 (bookworm), amd64:

- `azsupport-ffmpeg` — FFmpeg 9.1 (`/usr/local/bin/ffmpeg`, `ffprobe`), с кодеками NVIDIA и фильтрами CUDA;
- `azsupport-imagemagick7` — ImageMagick 7 (`/usr/local/bin/magick` и `convert`, `identify`…), со строгой политикой;
- `azsupport-manticore32` и `azsupport-manticore14` — Manticore Search 32 (текущая линия) и 14 (последний выпуск линии 14),
  ставится один из двух (`/usr/local/bin/searchd`, `indexer`, `indextool`…), с репликацией Galera, службы systemd
  `manticore` и `manticore@<имя>`, конфиг `/usr/local/etc/manticore.conf` на 127.0.0.1;
- `azsupport-manticore32-columnar` и `azsupport-manticore14-columnar` — их колоночное хранение, вторичные индексы и
  векторный поиск (KNN, embeddings).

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

Обновления приходят с `apt-get upgrade`. Удалить: `sudo apt-get remove -y azsupport-ffmpeg azsupport-imagemagick7`
(и `azsupport-manticore32-columnar azsupport-manticore32` или пакеты линии 14; данные в `/var/lib/manticore` остаются).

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
- Файлы этого репозитория, написанные для него: BSD-2-Clause, см. [LICENSE](LICENSE).
