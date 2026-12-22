# facts: что считает страница и как это повторить

[English](README.md) · **Русский**

Каждое число [README.ru.md](../README.ru.md) — из таблиц этого каталога; таблицы, картинки и числа страницы делают скрипты этого
репозитория. Руками написаны только слова: что это за CVE и почему она не относится к сборке.

## Повторить

| Что | Как |
|---|---|
| Счёт открытых CVE Debian | `python3 -I tools/check-cve.py debian-12` считает их заново по открытому [трекеру](https://security-tracker.debian.org/tracker/data/json) и библиотекам из [elf.tsv](elf.tsv) |
| Счёт Ubuntu | `python3 -I tools/check-cve.py ubuntu-24.04` сверяет каждую строку с записью [Canonical](https://github.com/canonical/ubuntu-security-notices), из которой она взята |
| Что ставится, грузится, читается и отклоняется; службы; версии | workflow [measure.yml](../.github/workflows/measure.yml) (`parts=facts`) в чистых контейнерах четырёх систем на машинах GitHub; скрипты — в [tools/measure](../tools/measure/), затем `python3 -I tools/facts.py take <прогон>` |
| Скорость, память и размер при том же качестве | тот же workflow, `parts=speed` и `parts=encode`: [итоги и команды](speed.ru.md) |
| Картинки и числа страницы | `python3 -I tools/charts.py`, `python3 -I tools/tables.py`; с `--check` говорят, совпадает ли страница с таблицами |

Когда и на чём: [systems.tsv](systems.tsv) (образ, процессор, версии и прогон каждой части на каждой системе),
[cve/points.tsv](cve/points.tsv) (день и точное состояние данных, по которым посчитаны CVE, и сборки наших пакетов).

## CVE

CVE считается открытой у `ffmpeg` и `imagemagick` дистрибутива, когда так говорят его собственные данные об одном из исходных пакетов,
которые грузят эти две программы; каждая CVE — один раз:

- Ubuntu: исправлена только для подписчиков Ubuntu Pro (`pro`) или не исправлена нигде, и Ubuntu считает пакет затронутым
  (`vulnerable`). Те, что Ubuntu ещё не оценила (`not-evaluated`), считаются отдельно;
- Debian: `open` в выпуске по его трекеру безопасности, с любой пометкой.

Наши посчитаны так же, [cve/azsupport.tsv](cve/azsupport.tsv): библиотеки системы, которые грузят наши программы, — строками дистрибутива
как есть; то, что внутри программ, — по трекеру Debian для его unstable, где те же версии апстрима. Закрывает CVE только причина, которая
стоит в таблице вместе с доказательством: в версии есть исправление, есть наш патч или этого кода нет в сборке. Неразобранная считается
открытой.

Первая картинка страницы и таблица под ней считают без glibc, библиотеки системы, которую грузят обе стороны: это один и тот же файл с одними и
теми же открытыми CVE, [все по одной](cve/glibc.ru.md). «Остальные закрыты» стоит там, только пока у каждой известной CVE того, что есть в наших
пакетах или приходит с ними, есть своя строка с причиной в [cve/azsupport.tsv](cve/azsupport.tsv).

| Таблица | Что в ней |
|---|---|
| [cve/ubuntu-22.04.tsv](cve/ubuntu-22.04.tsv), [ubuntu-24.04](cve/ubuntu-24.04.tsv), [debian-12](cve/debian-12.tsv), [debian-13](cve/debian-13.tsv) | CVE дистрибутива: программа, исходный пакет, его версия, состояние, версия Pro с исправлением, пометка (приоритет Ubuntu; `unimportant`, `ignored`, `postponed`, `no-dsa` у Debian), страница CVE, бюллетень |
| [cve/azsupport.tsv](cve/azsupport.tsv) | CVE наших пакетов, открытые и закрытые: чем, почему, страница CVE, доказательство |
| [cve/glibc.ru.md](cve/glibc.ru.md), [glibc.tsv](cve/glibc.tsv) | каждая открытая CVE glibc |
| [cve/left.tsv](cve/left.tsv) | что открыто у нас, по библиотекам |
| [cve/extra.tsv](cve/extra.tsv) | сверка: чего трекер дистрибутива не считает, а данные других находят в той же версии. Ни в один счёт не входит |

## Замеры

Файлы библиотек на странице — строки [elf.tsv](elf.tsv): каждая библиотека и каждый модуль, которые грузят `ffmpeg` и ImageMagick, один раз. Место —
[install.tsv](install.tsv): сумма `Installed-Size` всего, что `apt-get install` этих двух приносит на чистую систему вместе с рекомендуемыми
пакетами, как apt делает по умолчанию.

| Таблица | Что в ней |
|---|---|
| [systems.tsv](systems.tsv) | машина, образ, день, прогон и версии каждой части |
| [versions.tsv](versions.tsv) | версия, которую даёт apt, день её changelog, архивы, где она лежит |
| [install.tsv](install.tsv) | что приносит `apt-get install`: сколько пакетов, байт скачать, КБ на диске — с рекомендуемыми и без |
| [elf.tsv](elf.tsv) | каждая программа, библиотека и модуль, которые грузят `ffmpeg` и ImageMagick: пакет и что говорит `readelf` — PIE, RELRO, BIND_NOW, защита стека, сколько функций `_FORTIFY_SOURCE`, CET, путь поиска |
| [calls.tsv](calls.tsv) | функции системы, которые вызывают наши программы |
| [formats.tsv](formats.tsv) | что программы читают и пишут по их собственным спискам |
| [uploads.tsv](uploads.tsv) | файлы, которые не то, чем назвались: команда и что вышло. [Что в каждом файле](../tools/measure/uploads.py) |
| [playback.tsv](playback.tsv) | формат пикселей видео из источника в 10 бит, 4:2:2, 4:4:4 или в полном диапазоне и играют ли его телефоны и Safari |
| [speed.tsv](speed.tsv), [images.tsv](images.tsv), [videos.tsv](videos.tsv), [inputs.tsv](inputs.tsv) | каждый запуск, каждый файл и его качество, картинки и ролики: [speed.ru.md](speed.ru.md) |
| [inside.tsv](inside.tsv) | библиотеки внутри наших программ: версия, файл выпуска, SHA-256 |
| [manticore.tsv](manticore.tsv), [manticore-elf.tsv](manticore-elf.tsv), [manticore-service.tsv](manticore-service.tsv), [manticore-image.tsv](manticore-image.tsv) | пакеты Manticore Search: размеры, `readelf`, служба после установки, образ Docker |

## Картинки на другой странице

`python3 -I tools/charts.py --out <каталог>` рисует те же картинки из тех же таблиц: для широкой страницы и для телефона (`-narrow`), на
английском и русском, один файл — и для светлой страницы, и для тёмной; `python3 -I tools/facts.py numbers` даёт каждое число страницы строкой
`ключ<TAB>английский<TAB>русский`. Другая страница берёт и то, и другое — и остаётся верной, когда таблицы меняются.

© [aZsupport.com](https://azsupport.com)
