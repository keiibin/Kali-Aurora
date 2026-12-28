# Kali-Aurora · Licenses and credits / Licences et crédits

[English](#english) · [Français](#français)

## English

### Kali-Aurora Beta 2

[keiibin](https://github.com/keiibin) maintains this independent adaptation of [Aurora Installer](https://github.com/aurora-silicon/aurora-installer/commits/d25f5af42e6c1fd5c1c20f55d8944640c73c541f). The project integrates Kali Minimal with the macOS installer for dual boot on the MacBook Air M5 (J813). The Beta 2 work includes the Kali XFCE profile, local image preparation and verification, integration tests and the bilingual installation guide.

The installer is distributed under the [MIT license](LICENSE), including the original notice “Copyright (c) 2021 The Asahi Linux contributors”. Keep this notice and the permission text with copies or substantial portions of the software. Separate terms apply to the bootloader, distribution packages, fonts, logos and third-party components.

### Installer and distribution

- **Aurora Silicon and Asahi Linux** — installer, firmware support and Apple Silicon boot infrastructure. See the [upstream credits](README-Aurora.md#credits), [installer provenance](macOS/docs/extraction.md) and [firmware provenance](macOS/Sources/AuroraFirmware/PROVENANCE.md).
- **Omarchy macOS installer** — [macOS MIT notice](macOS/LICENSE) for David Heinemeier Hansson and [third-party notices](macOS/Resources/Flavours/Omarchy/THIRD_PARTY_NOTICES-Omarchy.txt).
- **RestoreImage** — Eryk Wieliczko and Aurora Silicon contributors ([MIT](macOS/RestoreImage/LICENSE)). **Image builder** — Anton Hvornum ([MIT](macOS/image-builder/LICENSE)).
- **Kali Linux and Debian contributors** — distribution and packages. Individual packages retain their own licenses. Kali-Aurora is unofficial and independent. See the [Kali Linux trademark policy](https://www.kali.org/docs/policy/trademark/).

### Aura bootloader

Kali-Aurora references [Aura at revision 11f47bf](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/README.md). Inherited m1n1 portions remain under [MIT](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/LICENSES/MIT.txt). Aurora Silicon contributions to Aura use [GPL-2.0-only](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/LICENSES/GPL-2.0-only.txt). In mixed files, `MIT AND GPL-2.0-only` identifies the terms for the respective portions. See [Aura licensing](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/LICENSE), [provenance policy](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/docs/licensing.md) and [separate Aurora Silicon logo terms](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.AURORA-LOGO).

The Beta 2 sources were imported as a snapshot. For authorship, consult the [Kali-Aurora history](https://github.com/keiibin/Kali-Aurora/commits/main/), [installer history](https://github.com/aurora-silicon/aurora-installer/commits/d25f5af42e6c1fd5c1c20f55d8944640c73c541f) and [Aura history](https://github.com/aurora-silicon/aura/commits/11f47bfdc777da4dbbc44524ffe83883099c4c5e). The following notices come from [Aura’s credits](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/README.md#credits).

### Aura component notices

Aura started from m1n1, by the Asahi Linux project. Code inherited from it
remains under its MIT licence and notice:

* Copyright The Asahi Linux Contributors

m1n1 in turn is based on mini:

* Copyright (C) 2008-2010 Hector Martin "marcan" <marcan@marcan.st>
* Copyright (C) 2008-2010 Sven Peter <sven@svenpeter.dev>
* Copyright (C) 2008-2010 Andre Heider <a.heider@gmail.com>

Aura embeds libfdt, which is dual [BSD](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.BSD-2.libfdt) and
[GPL-2](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.GPL-2) licensed and copyright:

* Copyright (C) 2014 David Gibson <david@gibson.dropbear.id.au>
* Copyright (C) 2018 embedded brains GmbH
* Copyright (C) 2006-2012 David Gibson, IBM Corporation.
* Copyright (C) 2012 David Gibson, IBM Corporation.
* Copyright 2012 Kim Phillips, Freescale Semiconductor.
* Copyright (C) 2016 Free Electrons
* Copyright (C) 2016 NextThing Co.

The ADT code in mini is also based on libfdt and subject to the same license.

Aura embeds [minlzma](https://github.com/ionescu007/minlzma), which is
[MIT](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.minlzma) licensed and copyright:

* Copyright (c) 2020 Alex Ionescu

Aura embeds a slightly modified version of [tinf](https://github.com/jibsen/tinf), which is
[ZLIB](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.tinf) licensed and copyright:

* Copyright (c) 2003-2019 Joergen Ibsen

Aura embeds portions taken from
[arm-trusted-firmware](https://github.com/ARM-software/arm-trusted-firmware), which is
[BSD](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.BSD-3.arm) licensed and copyright:

* Copyright (c) 2013-2020, ARM Limited and Contributors. All rights reserved.

Aura embeds Doug Lea's malloc (dlmalloc), which is in
the public domain ([CC0](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.CC0)).

Aura embeds portions of [PDCLib](https://github.com/DevSolar/pdclib), which is in the public
domain ([CC0](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.CC0)).

Aura embeds the [Source Code Pro](https://github.com/adobe-fonts/source-code-pro) font, which is
licensed under the [OFL-1.1](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.OFL-1.1) license and copyright:

* Copyright 2010-2019 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'. All Rights Reserved. Source is a trademark of Adobe in the United States and/or other countries.
* This Font Software is licensed under the SIL Open Font License, Version 1.1.

Aura embeds portions of the [dwc3 usb linux driver](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/tree/drivers/usb/dwc3/core.h?id=7bc5a6ba369217e0137833f5955cf0b0f08b0712), which was [BSD-or-GPLv2 dual-licensed](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.BSD-3.dwc3) and copyright
* Copyright (C) 2010-2011 Texas Instruments Incorporated - http://www.ti.com

Aura embeds portions of [musl-libc](https://musl.libc.org/)'s floating point library, which are MIT licensed and copyright
* Copyright (c) 2017-2018, Arm Limited.

Aura embeds [rust-fatfs](https://github.com/aurora-silicon/fatfs), which is
[MIT licensed](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.MIT.fatfs). The pinned fork revision is
retained by the protected [`aurora-m1n1-v1` tag](https://github.com/aurora-silicon/fatfs/tree/aurora-m1n1-v1).
The fork's [AURORA.md](https://github.com/aurora-silicon/fatfs/blob/aurora-m1n1-v1/AURORA.md)
describes the changes from upstream.

Aura embeds other Rust crates (rust/Cargo.toml). Their licenses ship with each
crate's source.

---

## Français

### Kali-Aurora Beta 2

[keiibin](https://github.com/keiibin) maintient cette adaptation indépendante d’[Aurora Installer](https://github.com/aurora-silicon/aurora-installer/commits/d25f5af42e6c1fd5c1c20f55d8944640c73c541f). Le projet intègre Kali Minimal à l’installateur macOS pour permettre le double démarrage sur MacBook Air M5 (J813). La Beta 2 comprend le profil Kali XFCE, les outils de préparation et de vérification de l’image locale, les tests d’intégration et le guide bilingue.

L’installateur est distribué sous [licence MIT](LICENSE) avec la mention d’origine « Copyright (c) 2021 The Asahi Linux contributors ». Conservez cette mention et le texte d’autorisation dans les copies ou portions substantielles du logiciel. Le chargeur de démarrage, les paquets, les polices, les logos et les composants tiers conservent leurs conditions respectives.

### Installateur et distribution

- **Aurora Silicon et Asahi Linux** — installateur, prise en charge du micrologiciel et démarrage sur Apple Silicon. Voir les [crédits d’origine](README-Aurora.md#credits), la [provenance de l’installateur](macOS/docs/extraction.md) et celle du [code de gestion du micrologiciel](macOS/Sources/AuroraFirmware/PROVENANCE.md).
- **Installateur macOS d’Omarchy** — [mention MIT](macOS/LICENSE) de David Heinemeier Hansson et [mentions des tiers](macOS/Resources/Flavours/Omarchy/THIRD_PARTY_NOTICES-Omarchy.txt).
- **RestoreImage** — Eryk Wieliczko et les contributeurs d’Aurora Silicon ([MIT](macOS/RestoreImage/LICENSE)). **Création d’images** — Anton Hvornum ([MIT](macOS/image-builder/LICENSE)).
- **Contributeurs de Kali Linux et Debian** — distribution et paquets. Chaque paquet conserve sa licence. Kali-Aurora est un projet indépendant et non officiel. Voir la [politique de marque de Kali Linux](https://www.kali.org/docs/policy/trademark/).

### Chargeur de démarrage Aura

Kali-Aurora référence [Aura à la révision 11f47bf](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/README.md). Le code hérité de m1n1 reste sous [MIT](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/LICENSES/MIT.txt). Les contributions d’Aurora Silicon à Aura sont sous [GPL-2.0-only](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/LICENSES/GPL-2.0-only.txt). Dans les fichiers mixtes, `MIT AND GPL-2.0-only` indique que chaque partie conserve ses conditions. Voir la [licence d’Aura](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/LICENSE), la [politique de provenance](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/docs/licensing.md) et les [conditions propres aux logos Aurora Silicon](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses/LICENSE.AURORA-LOGO).

Les sources de la Beta 2 ont été importées en un seul instantané. Pour retrouver les auteurs, consultez les historiques de [Kali-Aurora](https://github.com/keiibin/Kali-Aurora/commits/main/), de [l’installateur](https://github.com/aurora-silicon/aurora-installer/commits/d25f5af42e6c1fd5c1c20f55d8944640c73c541f) et d’[Aura](https://github.com/aurora-silicon/aura/commits/11f47bfdc777da4dbbc44524ffe83883099c4c5e).

### Composants intégrés à Aura

Les [mentions originales des auteurs](#aura-component-notices) sont reproduites intégralement en anglais ci-dessus.

- **m1n1 et mini** — Aura dérive de m1n1 du projet Asahi Linux, lui-même issu de mini. Le code hérité de m1n1 reste sous MIT.
- **libfdt et code ADT de mini** — double licence BSD ou GPLv2.
- **minlzma**, **fonctions de calcul flottant de musl-libc** et **rust-fatfs** — MIT. Voir la [révision de fatfs](https://github.com/aurora-silicon/fatfs/tree/aurora-m1n1-v1) et les [modifications apportées](https://github.com/aurora-silicon/fatfs/blob/aurora-m1n1-v1/AURORA.md).
- **tinf** légèrement modifié — zlib. **Arm Trusted Firmware** — BSD. **Pilote USB Linux dwc3** — parties sous double licence BSD ou GPLv2.
- **dlmalloc et PDCLib** — domaine public, CC0. **Source Code Pro** — SIL OFL 1.1, nom réservé « Source ».
- **Autres dépendances Rust** — voir [Cargo.toml](https://github.com/aurora-silicon/aura/blob/11f47bfdc777da4dbbc44524ffe83883099c4c5e/rust/Cargo.toml) et les licences fournies avec les sources de chaque dépendance.

[Textes des licences tierces d’Aura](https://github.com/aurora-silicon/aura/tree/11f47bfdc777da4dbbc44524ffe83883099c4c5e/3rdparty_licenses)
