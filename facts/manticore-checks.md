# What is checked of each build of Manticore

**English** · [Русский](manticore-checks.ru.md)

Each of the eight builds of each line (four systems, two levels of the processor) is installed by apt and run before it is published. Checks of a
build: <!--n:checks_manticore-->61–67<!--/n-->, [by build](checks.tsv). One that fails, and the build is not published. On Ubuntu the services run under systemd; Debian is a
container without it: searchd is started there as its service starts it, and the services are read by `systemd-analyze verify`.

## Installing

- The packages install with their dependencies from apt; what they recommend is in the repositories of the system.
- The versions of `searchd`, `indexer`, `indextool` and of the columnar libraries that searchd has loaded.
- Which libraries of the system searchd and Galera load; the data of ICU, the time zones and the module of Galera are in their places.
- The user `manticore`, 312, and the rights of the config, of `manticore.d`, of the data and of the logs.
- After the install the service is off, the timer of the logs is on.
- 312 taken by another user: ids of the system, and the warning.
- The description of a package says who built it and where; its configuration files have our copyright line.

## The search

- A table with `stem_enru` finds its words, one with `icu_chinese` and one with `jieba_chinese` theirs.
- The lemmatizers with the dictionaries of `azsupport-manticore-lemmatizer`: `en`, `ru_all` and `de`; with the line 32 also `de_v2` and `uk`.
- A columnar table with a vector search (KNN) and a filter on a columnar attribute; KNN on an ordinary table.
- searchd took the build of the columnar libraries for the processor of the machine: AVX2 or AVX-512.
- A cluster: `CREATE CLUSTER`, its state primary (Galera).

## The config and the logs

- The sections `indexer` and `common` in `manticore.d`: each once.
- A moved config that has these sections itself: no second copy is made, `indexer` builds a plain table, searchd serves it.
- A config with another `pid_file` than its service has: the service refuses it at once.
- The rotation: the old log is kept, searchd opens the new one.

## An upgrade and a removal

- An upgrade: searchd is restarted, the table is kept.
- A removal: no process and no service is left, the data stay.

## `vm.max_map_count`

- The value at a boot is read as `systemd-sysctl` reads it.
- No file sets it and it is 65530: our file is written, 262144 set at once.
- A file of the system gives 1048576: our file is not made.
- A change of the line with `apt-get install --purge` and in two steps: the file is in its place.
- `/proc/sys` read-only: a warning, the install goes on.
- An upgrade: a file changed by hand is kept, one as written is removed when it is not needed any more.
- A file read after ours gives less: a warning.
- A purge: our file is removed as it was written, and kept when it was changed.

© [aZsupport.com](https://azsupport.com)
