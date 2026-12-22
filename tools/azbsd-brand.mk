# Mk/azbsd-brand.mk - the names, links and e-mails of aZBSD and aZsupport and the forms of the
# copyright lines: the one place of them. Two products:
#   AZBSD_* - two names: these ports, their packages, the fork azsupport/php-src;
#   DEB_*   - one name: the .deb and their apt repository, the site azsupport.com.
# A form CR_* names the values of its product by {TXT} {MD} {HTML} {SHORT}, the licence by
# {LICENSE} and the source of a file by {SRC}. Read by make (.include of Mk/bsd.overlay.mk), by
# sh and the workflows through azbsd-brand.sh next to this file (sh azbsd-brand.sh <AZBSD|DEB>
# <NAME> [<SRC>]), by python through brand.py. The other repositories have copies of it byte for
# byte (freebsd/ of azsupport/php-src, tools/ of azsupport/deb, copyright/ of the others): this one
# is changed, tools/brand-sync.py of azsupport/azsupport writes the copies and compares them. A
# value a line, NAME=<tab>value: no $, no # and no blank at the end in it (make and awk read it
# alike). *_WWW: the page of our packages, the repository of the ports (the second WWW of a port
# of ours, the annotation built_by, the Homepage of a .deb). A name written in a new way here: the
# way it was goes into _NAMES of tools/copyright/forms.py there, and copyright-check.py --fix puts
# every line of ours right.
# Copyright (c) aZBSD.com (https://azbsd.com), aZsupport.com (https://azsupport.com). BSD-2-Clause.

# aZBSD: two names
AZBSD_NAME=	aZBSD
AZBSD_HOME=	https://azbsd.com
AZBSD_TXT=	aZBSD.com (https://azbsd.com), aZsupport.com (https://azsupport.com)
AZBSD_MD=	[aZBSD.com](https://azbsd.com), [aZsupport.com](https://azsupport.com)
AZBSD_HTML=	<a href="https://azbsd.com">aZBSD.com</a>, <a href="https://azsupport.com">aZsupport.com</a>
AZBSD_SHORT=	aZBSD.com, aZsupport.com
AZBSD_EMAIL=	ports@azbsd.com
AZBSD_WWW=	https://github.com/azsupport/ports
AZBSD_BUILD_HOST=	azbsd

# aZsupport: one name
DEB_NAME=	aZsupport
DEB_HOME=	https://azsupport.com
DEB_TXT=	aZsupport.com (https://azsupport.com)
DEB_MD=	[aZsupport.com](https://azsupport.com)
DEB_HTML=	<a href="https://azsupport.com">aZsupport.com</a>
DEB_SHORT=	aZsupport.com
DEB_EMAIL=	aZ <github@azsupport.com>
DEB_WWW=	https://github.com/azsupport/ports

# the author of the commits the scripts make (the address of the account on GitHub)
COMMIT_NAME=	aZ
COMMIT_EMAIL=	github@azsupport.com

# what each name is (the credits of the README, the pages of the sites)
ABOUT_AZBSD_EN=	aZBSD, the system based on FreeBSD these packages make up
ABOUT_AZBSD_RU=	aZBSD, система на основе FreeBSD, из которой эти пакеты
ABOUT_AZSUPPORT_EN=	lease, setup and administration of FreeBSD and Linux dedicated web servers since 2004, with monthly managed support (24/7 monitoring, security patching, backups) for projects where downtime costs money
ABOUT_AZSUPPORT_RU=	аренда, настройка и администрирование выделенных веб-серверов на FreeBSD и Linux с 2004 года, с ежемесячным сопровождением (мониторинг 24/7, обновления безопасности, резервные копии) для проектов, где простой стоит денег

# the forms: a file written by us (CR_OWN); a file of the FreeBSD ports changed by us (CR_MOD), as
# it is (CR_FREEBSD); a file or a patch of others, a configuration file of a package (CR_FROM);
# the last line of a document of markdown, of the notes of a release and of an issue (CR_FOOT),
# of a page of HTML (CR_FOOT_HTML); the line under the title of a README (CR_ASIS_EN, CR_ASIS_RU);
# the description and the copyright file of a .deb (CR_BUILT_BY, CR_DEB_COPYRIGHT); the credit of
# a patch of the fork in its DEP-3 header (CR_CREDIT: "adapted to PHP 7.4 by ..."); LICENSE
CR_LICENSE=	BSD-2-Clause
CR_OWN=	Copyright (c) {TXT}. {LICENSE}.
CR_MOD=	Based on the FreeBSD ports. Changes: Copyright (c) {TXT}. {LICENSE}.
CR_FREEBSD=	From the FreeBSD ports ({LICENSE}). Distributed by {TXT}.
CR_FROM=	From {SRC}. Distributed by {TXT}.
CR_FOOT=	© {MD}
CR_FOOT_HTML=	© {HTML}
CR_ASIS_EN=	Provided as is, without warranty, by {MD}.
CR_ASIS_RU=	Предоставляется как есть, без гарантий, — {MD}.
CR_BUILT_BY=	Built by {TXT}.
CR_DEB_COPYRIGHT=	Copyright (c) {TXT}: the build and the packaging. {LICENSE}.
CR_CREDIT=	by {SHORT}
CR_LICENSE_FILE=	Copyright (c) 2026, {TXT}
