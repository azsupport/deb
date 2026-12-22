# deb.azsupport.dev

[English](README.md) · **Русский**

**FFmpeg 9.1, ImageMagick 7 и Manticore Search 32 и 14 для Ubuntu 24.04 и 22.04 и Debian 13 и 12: свежие, защищённые,
только с тем, что нужно сайту, обновляются через `apt upgrade`.**

Не связано с Canonical, проектом Debian, FFmpeg, ImageMagick и Manticore Software. Предоставляется как есть, без гарантий, — [aZsupport.com](https://azsupport.com).

## Содержание

- [Открытые уязвимости](#открытые-уязвимости)
- [Зачем](#зачем)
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
<picture><source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="charts/cve-ru-dark-narrow.svg"><source media="(max-width: 640px)" srcset="charts/cve-ru-light-narrow.svg"><source media="(prefers-color-scheme: dark)" srcset="charts/cve-ru-dark.svg"><img alt="Известные уязвимости (CVE), ещё открытые в ffmpeg, ImageMagick и каждой библиотеке, которую они грузят. Ubuntu 22.04: пакеты Ubuntu и Debian — 520, из них 5 в glibc, пакеты этого сайта — 54, из них 5 в glibc; Ubuntu 24.04: 527, из них 5 в glibc, 58, из них 5 в glibc; Debian 12: 746, из них 31 в glibc, 88, из них 31 в glibc; Debian 13: 421, из них 11 в glibc, 67, из них 11 в glibc." src="charts/cve-ru-light.svg"></picture>
<!--/chart-->

Вместе с `ffmpeg` и `imagemagick` из Ubuntu и Debian на сервер приходят сотни библиотек, и в них — от <!--n:cve_his_min-->421<!--/n-->
до <!--n:cve_his_max-->746<!--/n--> известных уязвимостей (CVE), которых `apt upgrade` не закрывает. У пакетов этого сайта — от <!--n:cve_ours_min-->54<!--/n-->
до <!--n:cve_ours_max-->88<!--/n-->. Списки, каждая CVE со ссылкой на трекер: [Ubuntu 22.04](facts/cve/ubuntu-22.04.tsv),
[Ubuntu 24.04](facts/cve/ubuntu-24.04.tsv), [Debian 12](facts/cve/debian-12.tsv), [Debian 13](facts/cve/debian-13.tsv),
[наши](facts/cve/azsupport.tsv) — открытые и закрытые, у каждой — чем и почему.

### glibc: одна для всех программ

glibc — библиотека C самой системы, через неё работают почти все программы сервера. Её грузят и пакеты дистрибутива, и
пакеты этого сайта: один и тот же файл, одни и те же открытые CVE — на графике это одинаковая жёлтая часть обеих полос.
Исправление приходит с `apt upgrade` системы, сразу всем программам. Внутрь ffmpeg её, в отличие от остальных библиотек,
не вшить: во время работы он загружает драйвер NVIDIA, а драйверу нужна glibc самой системы.

<!--table:glibc-->
| Система | Открыто | Пометки дистрибутива | 2019 года и старше | Уже исправлены в Debian 13 |
|---|---|---|---|---|
| Ubuntu 22.04 | 5 | `medium` 4, `negligible` 1; ещё не оценено 1 | 1 | 1 |
| Ubuntu 24.04 | 5 | `medium` 4, `negligible` 1; ещё не оценено 1 | 1 | 1 |
| Debian 12 | 31 | без пометки 11, `postponed` 9, `unimportant` 7, `no-dsa` 4 | 7 | 20 |
| Debian 13 | 11 | `unimportant` 7, `no-dsa` 4 | 7 |  |
<!--/table-->

Пометки Debian: `unimportant` — по его оценке, на собранные пакеты не влияет; `no-dsa` — слишком мелкая для своего бюллетеня;
`postponed` — исправят вместе с чем-то более важным ([его определения](https://security-team.debian.org/security_tracker.html)). Те <!--n:glibc_old-->7<!--/n-->,
что 2019 года и старше, открыты и в unstable; почему авторы glibc (о самой старой — Debian) не считают их уязвимостями — [по каждой](facts/cve/glibc.ru.md#что-говорят-авторы-о-старых).
Из <!--n:glibc_12-->31<!--/n--> открытых в Debian 12 в Debian 13 исправлены уже <!--n:glibc_12_fixed13-->20<!--/n-->. Обычная поддержка Debian 12 закончилась
12.07.2026, до 30.06.2028 его ведёт команда LTS ([сообщение Debian](https://www.debian.org/News/2026/20260712)).

Все <!--n:glibc_all-->32<!--/n--> по одной — [день, пометка, версия с исправлением, вызывают ли эту функцию наши программы](facts/cve/glibc.ru.md).

### Что открыто у пакетов этого сайта

Остальные библиотеки — внутри программ и обновляются вместе с пакетом. Всё, что у нас ещё открыто, по библиотекам:

<!--table:left-->
| Библиотека | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 | Можно ли вшить? |
|---|---|---|---|---|---|
| glibc | 5 | 5 | 31 | 11 | нет: драйвер NVIDIA, который ffmpeg загружает во время работы, требует glibc самой системы; внутрь ImageMagick — можно, но тогда до него перестали бы доходить исправления системы, а сейчас они приходят с `apt upgrade` |
| библиотека C++ (GCC) | 1 | 5 | 7 | 7 | да: библиотека C++, нужна только ImageMagick; со следующей сборки — внутри программы |
| bzip2 |  |  | 1 | 1 | да: со следующей сборки — внутри программ |
| zlib |  |  | 1 |  | да: со следующей сборки — внутри программ |
| FFmpeg | 44 | 44 | 44 | 44 | уже внутри программ; исправления — наши или авторов — придут со следующей сборкой |
| expat | 3 | 3 | 3 | 3 | уже внутри программ; исправления — наши или авторов — придут со следующей сборкой |
| ImageMagick | 1 | 1 | 1 | 1 | маленькая копия снимка в данных EXIF остаётся прежней, когда картинку меняют; `-strip` её убирает. Исправления у авторов нет; Debian помечает её `unimportant` |
<!--/table-->

## Зачем

В Ubuntu `ffmpeg` и `imagemagick` лежат в universe: бесплатный `apt upgrade` исправлений безопасности им не приносит,
Ubuntu отдаёт их только подписчикам Ubuntu Pro. По данным самой Ubuntu (бюллетени USN и её записи CVE, OSV и VEX), подсчёт <!--n:ubuntu_day-->22.12.2026<!--/n-->:

| Что | Ubuntu 22.04 | Ubuntu 24.04 |
|---|---|---|
| ffmpeg | 4.4.2, последнее бесплатное обновление — 19.05.2022 | 6.1.1, с пакета от 05.04.2024 бесплатных обновлений нет |
| ImageMagick | 6.9.11-60, ImageMagick 7 нет | 6.9.12-98, ImageMagick 7 нет |
| CVE, которые Ubuntu исправила, но без Pro они открыты (ffmpeg, ImageMagick и библиотеки, которые они грузят) | <!--n:ubuntu_2204-->438<!--/n--> | <!--n:ubuntu_2404-->430<!--/n--> |
| CVE, уязвимые по Ubuntu и не исправленные нигде, даже в Pro | <!--n:ubuntu_2204_vuln-->87<!--/n--> | <!--n:ubuntu_2404_vuln-->99<!--/n--> |
| **Всего CVE, открытых без Pro** | **<!--n:ubuntu_2204_open-->520<!--/n-->** | **<!--n:ubuntu_2404_open-->527<!--/n-->** |
| — по приоритету Ubuntu `medium` | <!--n:ubuntu_2204_medium-->484<!--/n--> | <!--n:ubuntu_2404_medium-->504<!--/n--> |
| — `low` | <!--n:ubuntu_2204_low-->25<!--/n--> | <!--n:ubuntu_2404_low-->14<!--/n--> |
| — `negligible` | <!--n:ubuntu_2204_negligible-->10<!--/n--> | <!--n:ubuntu_2404_negligible-->8<!--/n--> |
| — без приоритета | <!--n:ubuntu_2204_nomark-->1<!--/n--> | <!--n:ubuntu_2404_nomark-->1<!--/n--> |
| — с номерами 2023 года и старше | <!--n:ubuntu_2204_old-->79<!--/n--> | <!--n:ubuntu_2404_old-->49<!--/n--> |
| — самая старая | <!--n:ubuntu_2204_oldest-->CVE-2016-3715<!--/n--> | <!--n:ubuntu_2404_oldest-->CVE-2016-3715<!--/n--> |
| CVE, которые Ubuntu ещё не оценила (needs-triage) | <!--n:ubuntu_2204_triage-->349<!--/n--> | <!--n:ubuntu_2404_triage-->344<!--/n--> |
| Ещё CVE, которых трекер Ubuntu не считает: по данным Debian или записи CVE эта версия затронута (наша сверка) | <!--n:ubuntu_2204_extra-->1<!--/n--> (и возможно ещё <!--n:ubuntu_2204_extra_possible-->47<!--/n-->) | <!--n:ubuntu_2404_extra-->15<!--/n--> (и возможно ещё <!--n:ubuntu_2404_extra_possible-->53<!--/n-->) |

В Debian `ffmpeg` и `imagemagick` лежат в main, но трекер безопасности Debian держит многие их уязвимости открытыми
в выпуске: исправленной версии для него нет вовсе. По трекеру, подсчёт <!--n:debian_day-->22.12.2026<!--/n-->:

| Что | Debian 12 | Debian 13 |
|---|---|---|
| ffmpeg | 5.1.9 | 7.1.5 |
| ImageMagick | 6.9.11-60, ImageMagick 7 нет | 7.1.1-43 |
| CVE, открытые в выпуске, без исправления вовсе (ffmpeg, ImageMagick и библиотеки, которые они грузят) | <!--n:debian_12-->746<!--/n--> | <!--n:debian_13-->421<!--/n--> |
| — помечены `unimportant`: по оценке Debian, на собранные пакеты не влияют | <!--n:debian_12_unimportant-->119<!--/n--> | <!--n:debian_13_unimportant-->95<!--/n--> |
| — `ignored`: исправлять в этом выпуске не будут | <!--n:debian_12_ignored-->20<!--/n--> | <!--n:debian_13_ignored-->4<!--/n--> |
| — `postponed`: исправят вместе с чем-то более важным | <!--n:debian_12_postponed-->112<!--/n--> | <!--n:debian_13_postponed-->67<!--/n--> |
| — `no-dsa`: слишком мелкие для своего бюллетеня | <!--n:debian_12_nodsa-->46<!--/n--> | <!--n:debian_13_nodsa-->146<!--/n--> |
| — пометки ещё нет | <!--n:debian_12_nomark-->449<!--/n--> | <!--n:debian_13_nomark-->109<!--/n--> |
| — с номерами 2023 года и старше | <!--n:debian_12_old-->88<!--/n--> | <!--n:debian_13_old-->61<!--/n--> |
| — самая старая | <!--n:debian_12_oldest-->CVE-2005-0406<!--/n--> | <!--n:debian_13_oldest-->CVE-2005-0406<!--/n--> |
| Ещё CVE, которых трекер Debian не считает: по данным Ubuntu или записи CVE эта версия затронута (наша сверка) | <!--n:debian_12_extra-->2<!--/n--> (и возможно ещё <!--n:debian_12_extra_possible-->33<!--/n-->) | <!--n:debian_13_extra-->3<!--/n--> (и возможно ещё <!--n:debian_13_extra_possible-->24<!--/n-->) |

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

## Manticore Search: зачем

В Debian и Ubuntu Manticore Search нет: только Sphinx 2.2.11 от 19.07.2016 (Debian main, Ubuntu universe) —
поисковый сервер, продолжением которого Manticore стал в 2017 году. Manticore Software даёт Manticore в своём
репозитории apt и образом Docker; в Snap Store нет ни того, ни другого. Проверено 07.12.2026 на Ubuntu 24.04 и 22.04 и
Debian 13 и 12: apt — версии и размеры, `readelf` — каждая программа и библиотека пакетов:

| Что | Sphinx в Debian и Ubuntu | Manticore Software (repo.manticoresearch.com) | Здесь |
|---|---|---|---|
| Версия | 2.2.11 от 19.07.2016 | 32.1.3 от 20.11.2026 (32.2.4 от 03.12.2026 — только сборкой dev); Ubuntu 24.04 и Debian 13 получают сборки для 22.04 и 12 | 32.2.25 и 14.7.6 — последний выпуск линии 14; собраны на каждом выпуске |
| Скачать, на диске | 1,9–2,2 МБ, 8–19 МБ | 149 МБ, 607 МБ: один пакет `manticore` с Buddy, колоночными библиотеками, backup, load и Galera | 32 с колоночными библиотеками: 56–57 МБ, 376–388 МБ; 14: 50–51 МБ, 324–332 МБ |
| OpenSSL | не использует | OpenSSL 3.6.1 вкомпилирован в searchd, 3.5.9 — в `manticore-executor` (PHP для Buddy): обновления OpenSSL системы до них не доходят | системный, у searchd и Galera: его обновления до них доходят |
| Полный RELRO (BIND_NOW) | Ubuntu: да; Debian: нет | ни в одной из 6 программ (searchd, indexer…), ни в библиотеках колоночной, вторичной, KNN и Galera | в каждой программе и библиотеке |
| Защита стека | в каждой программе | Ubuntu: 6 программ; Debian: ни одной; из библиотек — только embeddings | в каждой программе и библиотеке |
| `_FORTIFY_SOURCE` (вызовов функций `__*_chk`) | 12–13 в searchd | 2 в searchd на Ubuntu, 0 на Debian, 0 в остальных программах; из библиотек — только embeddings (7) | 15–17 в searchd, 13–15 в остальных программах, 3–10 в каждой библиотеке |
| Метки CET (IBT, SHSTK) | Ubuntu: да; Debian: нет | нет | Ubuntu 24.04: программы и библиотеки на C++; 22.04: библиотеки на C++; Debian: нет |
| Логи | раз в неделю, 4 файла | раз в неделю, 10 файлов, `copytruncate`: что searchd пишет между копированием и обрезкой, теряется | каждый день в 00:00, 14 файлов, searchd переоткрывает их (USR1) |
| Конфиг | только образец (`sphinx-min.conf.dist`) | `/etc/manticoresearch/manticore.conf` пользователя `manticore`, читают все (644) | `/usr/local/etc/manticore.conf` у root, читает группа `manticore` (640) |
| Каталоги данных и логов | — | открыты всем (755) | 750 |
| Пользователь `manticore` | — | номера, которые даёт система (в чистых контейнерах проверки: uid 100–101, gid 101–102) | uid и gid 312 на каждом сервере, как в пакетах FreeBSD; 312 занят — номера системы и предупреждение |
| Ядро: `vm.max_map_count` (отображения памяти процесса; в Linux по умолчанию 65530) | — | 262144 на всю машину на любой системе: conffile `/etc/sysctl.d/70-manticore.conf`, читается при следующей загрузке (пакет сразу его не ставит); на Ubuntu 24.04 и Debian 13, где 1048576, понижает до 262144 | 262144 только если у системы меньше, сейчас или после перезагрузки: `/etc/sysctl.d/70-azsupport-manticore.conf`, если файлы sysctl системы дают меньше при загрузке, а значение сейчас меньше — ставится сразу (в контейнере — предупреждение поставить на хосте); 262144 и больше, как 1048576 у Ubuntu 24.04 и Debian 13, не трогается; purge удаляет файл, если он не изменён |

Образ Docker `manticoresearch/manticore:latest` от 20.11.2026 — тот же пакет 32.1.3 с теми же итогами `readelf`:
726 МБ, внутри Ubuntu 24.04.

## Manticore Search: что вы получаете

| Что | Подробно |
|---|---|
| **Свежие, две линии** | Manticore Search 32.2.25, текущая линия, и 14.7.6, последний выпуск линии 14, ставится одна из двух; их колоночные библиотеки 14.5.10 и 9.0.0; версии, патчи и опции их пакетов FreeBSD из [azsupport/ports](https://github.com/azsupport/ports) |
| **Защищённые** | PIE, полный RELRO (BIND_NOW), защита стека и `_FORTIFY_SOURCE` в каждой программе и библиотеке, защита от stack clash, метки CET на Ubuntu; OpenSSL, zlib и среда C++ — системные; ICU 79.1, RE2, zstd 1.6.0, expat 2.11.0, xxHash 0.8.4 и Oniguruma 6.9.10 — внутри, символы ICU, zstd и expat наружу не видны (не подменяют системные) |
| **Репликация** | Galera (`CREATE CLUSTER`), её модуль — в пакете |
| **Колоночные — по процессору** | колоночное хранение, вторичные индексы и библиотека KNN, каждая собрана под уровень пакета (v3, v2), под AVX2 и, у 32, под AVX-512 (F и VPOPCNTDQ): searchd берёт ту, что тянет процессор; какую он взял, проверяется в каждой сборке, как и то, что в сборках под AVX2 и под уровень нет ни одной инструкции AVX-512: у 32.2.22 для Ubuntu 24.04, Debian 12 v2 и Debian 13 v3 они были (как и у сборок 32.2.19) и останавливали searchd и indexer по SIGILL на процессоре без AVX-512 (исправлено в 32.2.25) |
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

- `azsupport-ffmpeg` — FFmpeg 9.1 (`/usr/local/bin/ffmpeg`, `ffprobe`), с кодеками NVIDIA и фильтрами CUDA;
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
