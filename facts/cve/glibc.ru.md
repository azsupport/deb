# Открытые CVE в glibc, библиотеке C системы

[English](glibc.md) · **Русский**

glibc грузит каждая программа сервера — и пакеты дистрибутива, и пакеты этого сайта: один и тот же файл с одними и теми же открытыми CVE. Подсчёт 22.12.2026: открыто по данным [Canonical](https://github.com/canonical/ubuntu-security-notices) и [трекера безопасности Debian](https://security-tracker.debian.org/tracker/source-package/glibc).

В столбцах систем — пометка дистрибутива там, где CVE открыта: у Ubuntu — её приоритет; у Debian — `unimportant`, `ignored`, `postponed`, `no-dsa` (слишком мелкая для своего бюллетеня) или пометки ещё нет ([что они значат](https://security-team.debian.org/security_tracker.html)). Пусто — там не открыта. День — дата записи в CVE List.

| CVE | Опубликована | Что это | Ubuntu 22.04 | Ubuntu 24.04 | Debian 12 | Debian 13 | Исправлена в Debian 13 | Исправлена в unstable | В наших программах |
|---|---|---|---|---|---|---|---|---|---|
| [CVE-2010-4756](https://security-tracker.debian.org/tracker/CVE-2010-4756) | 02.03.2011 | glob(): шаблоны, которым ничего не подходит, съедают время и память |  |  | `unimportant` | `unimportant` | нет | нет | ffmpeg вызывает: шаблон — только из командной строки (-pattern_type glob) |
| [CVE-2016-20013](https://ubuntu.com/security/CVE-2016-20013) | 19.02.2022 | crypt() с SHA-256 и SHA-512: время растёт с квадратом длины пароля | `negligible` | `negligible` |  |  | нет в его списке | нет в его списке | наши программы её не вызывают |
| [CVE-2018-20796](https://security-tracker.debian.org/tracker/CVE-2018-20796) | 26.02.2019 | регулярные выражения: особый шаблон уходит в рекурсию до конца стека |  |  | `unimportant` | `unimportant` | нет | нет | наши программы её не вызывают |
| [CVE-2019-9192](https://security-tracker.debian.org/tracker/CVE-2019-9192) | 26.02.2019 | та же функция, другой шаблон |  |  | `unimportant` | `unimportant` | нет | нет | наши программы её не вызывают |
| [CVE-2019-1010022](https://security-tracker.debian.org/tracker/CVE-2019-1010022) | 15.07.2019 | защиту стека может обойти тот, кто уже переполняет стек потока |  |  | `unimportant` | `unimportant` | нет | нет | защита любой программы, не функция |
| [CVE-2019-1010023](https://security-tracker.debian.org/tracker/CVE-2019-1010023) | 15.07.2019 | ldd выполняет код файла, который ему дали |  |  | `unimportant` | `unimportant` | нет | нет | отдельная утилита |
| [CVE-2019-1010024](https://security-tracker.debian.org/tracker/CVE-2019-1010024) | 15.07.2019 | ASLR: адреса можно угадать по кэшу стеков потоков |  |  | `unimportant` | `unimportant` | нет | нет | защита любой программы, не функция |
| [CVE-2019-1010025](https://security-tracker.debian.org/tracker/CVE-2019-1010025) | 15.07.2019 | ASLR: адреса кучи потока можно угадать |  |  | `unimportant` | `unimportant` | нет | нет | защита любой программы, не функция |
| [CVE-2026-5435](https://security-tracker.debian.org/tracker/CVE-2026-5435) | 28.04.2026 | печать записей DNS для отладки: запись за буфер |  |  | `no-dsa` |  | `2.41-12+deb13u5` | `2.43-3` | наши программы её не вызывают |
| [CVE-2026-5450](https://security-tracker.debian.org/tracker/CVE-2026-5450) | 20.04.2026 | scanf() с %mc и шириной больше 1024: байт за буфером |  |  | `no-dsa` |  | `2.41-12+deb13u4` | `2.42-17` | ffmpeg, magick вызывает: ни разу с %mc |
| [CVE-2026-5928](https://security-tracker.debian.org/tracker/CVE-2026-5928) | 20.04.2026 | ungetwc() в некоторых кодировках: чтение перед буфером |  |  | `no-dsa` |  | `2.41-12+deb13u4` | `2.42-17` | наши программы её не вызывают |
| [CVE-2026-6238](https://security-tracker.debian.org/tracker/CVE-2026-6238) | 28.04.2026 | печать записей DNS для отладки: чтение за записью |  |  | `no-dsa` |  | `2.41-12+deb13u5` | `2.43-3` | наши программы её не вызывают |
| [CVE-2026-6368](https://security-tracker.debian.org/tracker/CVE-2026-6368) | 10.08.2026 | wordexp() с WRDE_APPEND возвращает негодную память |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-4` | наши программы её не вызывают |
| [CVE-2026-6791](https://security-tracker.debian.org/tracker/CVE-2026-6791) | 10.08.2026 | wordexp(): длинное имя после ~ съедает стек |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-3` | наши программы её не вызывают |
| [CVE-2026-8674](https://security-tracker.debian.org/tracker/CVE-2026-8674) | 17.09.2026 | поиск DNS останавливает программу, если в resolv.conf домен поиска длиной около 200 букв |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-6` | magick вызывает: только для кэша, общего у нескольких серверов (-define registry:cache:hosts); здесь его ничто не включает |
| [CVE-2026-18374](https://security-tracker.debian.org/tracker/CVE-2026-18374) | 27.08.2026 | fopen() с пустым ",ccs=" в режиме: запись за буфер |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-5` | ffmpeg, magick вызывает: ни разу с ,ccs= |
| [CVE-2026-19499](https://security-tracker.debian.org/tracker/CVE-2026-19499) | 14.09.2026 | strfmon(): денежные суммы с выравниванием вправо: запись за буфер |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-5` | наши программы её не вызывают |
| [CVE-2026-19542](https://security-tracker.debian.org/tracker/CVE-2026-19542) | 14.09.2026 | tdelete() на глубоком дереве: указатель за массивом в стеке |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-4` | наши программы её не вызывают |
| [CVE-2026-77117](https://security-tracker.debian.org/tracker/CVE-2026-77117) | 15.09.2026 | iconv() из SHIFT_JISX0213: зависает на особом тексте |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-5` | наши программы её не вызывают |
| [CVE-2026-80489](https://security-tracker.debian.org/tracker/CVE-2026-80489) | 15.09.2026 | iconv() из EUC_JISX0213: зависает на особом тексте |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-5` | наши программы её не вызывают |
| [CVE-2026-84243](https://security-tracker.debian.org/tracker/CVE-2026-84243) | 30.10.2026 | gettext: каталог сообщений из любого места через переменную LANGUAGE |  |  | без пометки |  | `2.41-12+deb13u6` | `2.43-8` | наши программы её не вызывают |
| [CVE-2026-86805](https://security-tracker.debian.org/tracker/CVE-2026-86805) | 22.09.2026 | загрузчик и $ORIGIN у программ setuid: код местного пользователя |  |  | без пометки |  | `2.41-12+deb13u5` | `2.43-7` | не setuid |
| [CVE-2026-89092](https://security-tracker.debian.org/tracker/CVE-2026-89092) | 11.09.2026 | служба nscd: большой ответ DNS переполняет её стек |  |  | `postponed` |  | `2.41-12+deb13u5` | `2.43-7` | отдельная служба |
| [CVE-2026-95818](https://security-tracker.debian.org/tracker/CVE-2026-95818) | 22.09.2026 | загрузчик и $ORIGIN у программ setuid: запись за буфер |  |  | без пометки |  | `2.41-12+deb13u5` | `2.43-7` | не setuid |
| [CVE-2026-97399](https://security-tracker.debian.org/tracker/CVE-2026-97399) | 28.09.2026 | strncasecmp() на процессорах Power8: чтение лишнего байта |  |  | без пометки |  | `2.41-12+deb13u5` | `2.43-7` | ffmpeg вызывает: ошибка в коде для Power8, пакеты — для amd64 |
| [CVE-2026-100290](https://security-tracker.debian.org/tracker/CVE-2026-100290) | 11.11.2026 | регулярные выражения: память освобождается дважды, когда её не хватило |  |  | без пометки |  | `2.41-12+deb13u6` | `2.43-8` | наши программы её не вызывают |
| [CVE-2026-121757](https://security-tracker.debian.org/tracker/CVE-2026-121757) | 17.11.2026 | iconv() из CP949: чтение за текстом | `medium` | `medium` | без пометки |  | `2.41-12+deb13u6` | `2.43-9` | наши программы её не вызывают |
| [CVE-2026-124024](https://security-tracker.debian.org/tracker/CVE-2026-124024) | 17.11.2026 | iconv() в IBM1390 и IBM1399: чтение за текстом |  |  | без пометки |  | `2.41-12+deb13u6` | `2.43-8` | наши программы её не вызывают |
| [CVE-2026-145112](https://security-tracker.debian.org/tracker/CVE-2026-145112) | 08.12.2026 | как CVE-2026-100290, в другой функции | `medium` | `medium` | без пометки | `no-dsa` | нет | `2.43-10` | наши программы её не вызывают |
| [CVE-2026-146837](https://security-tracker.debian.org/tracker/CVE-2026-146837) | 08.12.2026 | catopen(): каталог сообщений из любого места через переменную LANG | `medium` | `medium` | без пометки | `no-dsa` | нет | нет | наши программы её не вызывают |
| [CVE-2026-146838](https://security-tracker.debian.org/tracker/CVE-2026-146838) | 08.12.2026 | wcrtomb() в кодировке CP1255, только у локали yi_US: запись за буфер | `medium` | `medium` | без пометки | `no-dsa` | нет | `2.43-10` | наши программы её не вызывают |
| [CVE-2026-148716](https://security-tracker.debian.org/tracker/CVE-2026-148716) | 11.12.2026 | поиск DNS с параметром no-aaaa: чтение за особым ответом | `medium (not evaluated)` | `medium (not evaluated)` | без пометки | `no-dsa` | нет | `2.43-10` | magick вызывает: только для кэша, общего у нескольких серверов (-define registry:cache:hosts); здесь его ничто не включает |

## Что говорят авторы о старых

- CVE-2010-4756: так требует стандарт; программа, которая берёт шаблоны у чужих, ограничивает их сама (заметка Debian) ([трекер Debian](https://security-tracker.debian.org/tracker/CVE-2010-4756)).
- CVE-2018-20796: шаблон, который лишь заставляет её уходить в рекурсию или долго работать, для них обычная ошибка, а не уязвимость ([правила безопасности glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)).
- CVE-2019-9192: шаблон, который лишь заставляет её уходить в рекурсию или долго работать, для них обычная ошибка, а не уязвимость ([правила безопасности glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)); сама запись помечена как [оспариваемая](https://www.cve.org/CVERecord?id=CVE-2019-9192).
- CVE-2019-1010022: такая защита лишь затрудняет использование другой ошибки; то, что её можно обойти, само по себе не уязвимость ([правила безопасности glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)); сама запись помечена как [оспариваемая](https://www.cve.org/CVERecord?id=CVE-2019-1010022).
- CVE-2019-1010023: ldd не предназначена для чужих файлов ([правила безопасности glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)); сама запись помечена как [оспариваемая](https://www.cve.org/CVERecord?id=CVE-2019-1010023).
- CVE-2019-1010024: такая защита лишь затрудняет использование другой ошибки; то, что её можно обойти, само по себе не уязвимость ([правила безопасности glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)); сама запись помечена как [оспариваемая](https://www.cve.org/CVERecord?id=CVE-2019-1010024).
- CVE-2019-1010025: такая защита лишь затрудняет использование другой ошибки; то, что её можно обойти, само по себе не уязвимость ([правила безопасности glibc](https://sourceware.org/git/?p=glibc.git;a=blob;f=SECURITY.md)); сама запись помечена как [оспариваемая](https://www.cve.org/CVERecord?id=CVE-2019-1010025).

То же таблицей для программ: [glibc.tsv](glibc.tsv), с функциями и записями. Какие функции вызывают наши программы: [calls.tsv](../calls.tsv), неопределённые символы `readelf --dyn-syms`.

© [aZsupport.com](https://azsupport.com)
