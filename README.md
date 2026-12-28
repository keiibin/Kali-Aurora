# Kali-Aurora · Kali Linux + macOS · MacBook Air M5

**Project goal** — Kali Aurora Beta 2 lets developers run Kali Linux on a MacBook Air M5 in dual boot with macOS. On the single J813 tested, Kali Minimal boots directly on Apple Silicon. Choose Kali or macOS at startup.

**But du projet** — Kali Aurora Beta 2 permet aux développeurs de lancer Kali Linux sur un MacBook Air M5 en double démarrage avec macOS. Sur l’unique J813 testé, Kali Minimal démarre directement sur Apple Silicon. Choisissez Kali ou macOS au démarrage.

[English](#english) · [Français](#français) · [License and credits](#license-and-credits) · [Licence et crédits](#licence-et-crédits)

## English

> [!CAUTION]
> **Experimental Beta 2 for developers only.** Installation requires experience with the Linux command line, disk partitioning, macOS Recovery and boot troubleshooting. You install and use this build at your own risk. To the fullest extent permitted by applicable law, the project maintainers accept no liability for technical problems, data loss, boot failures or damage arising from installation or use.

> **Tested on one MacBook Air M5 only.** The maintainer installed and tested Beta 2 on the machine below. No installation was performed on any other MacBook, including other M5 configurations. Compatibility with other models is unknown.

| Component | Test machine |
|---|---|
| Model | MacBook Air · Mac17,3 · J813 |
| Chip and CPU | Apple M5 · 10 cores (4 super cores and 6 efficiency cores) |
| Integrated GPU | 8 cores · hardware acceleration untested |
| Unified memory | 16 GB |
| Internal SSD | Apple AP0512Z · 500.3 GB reported by macOS |

**[Download the macOS installer (.pkg · 19.6 MB)](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Beta-2-Installer-fixed.pkg)** · [Illustrated installation guide](https://github.com/keiibin/Kali-Aurora#installing-beta-2)

The package installs the macOS app. Installing Kali also requires the ZIP, Stage 1 JSON and checksum file linked below.

**Beta 2 boots into Kali Minimal.** XFCE is the installer profile. On the tested MacBook Air M5, the maintainer successfully added the standard Kali tools and GNOME after boot. KDE Plasma is an alternative installation option and has not been tested on this machine.

**Still untested** — audio, GPU acceleration, webcam and other peripherals. Recovery after a failure has yet to be validated.

**Beta 3 is in development.** The goal is to offer the standard Kali tool selection with KDE Plasma, GNOME or XFCE during installation.

> [!WARNING]
> Experimental, unofficial build. The macOS package is unsigned. Installation changes disk partitions and startup settings. Use a test machine with a verified backup. If macOS blocks the package or a check fails, stop and keep security protections enabled.

## Installing Beta 2

### 1. Prepare the Mac

This guide covers the MacBook Air M5 J813 (j813ap). Check that **macOS Stub** offers **27.2 (Qualified Default)**. Connect power, keep an internet connection for Apple components and [back up the Mac](https://support.apple.com/en-us/102603). Allow free space for the cache, staging and Linux.

### 2. Download and verify the files

Save all four files in an empty folder. Leave the ZIP compressed.

- [Kali-Beta-2-Installer-fixed.pkg](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Beta-2-Installer-fixed.pkg)
- [kali-xfce-beta2-native-review-20261228.zip](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/kali-xfce-beta2-native-review-20261228.zip)
- [installer-data-kali-xfce-stage1.json](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/installer-data-kali-xfce-stage1.json)
- [SHA256SUMS-installation](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/SHA256SUMS-installation)

Use the **stage1** JSON. The original review file named `installer-data-kali-xfce.json` has a different checksum from the one required by the corrected installer’s built-in catalogue.

In Terminal, type `cd` followed by a space, drag the folder into the window and press Return. Run this command.

~~~sh
shasum -a 256 -c SHA256SUMS-installation
~~~

All three results must say **OK**. Checksums verify file integrity. They cannot authenticate the publisher.

### 3. Prepare the local cache

The test catalogue URLs cannot download the image automatically. Run the following block in the same folder. It copies the ZIP and saves a copy of the Stage 1 JSON under the filename expected by the app. The original downloads remain unchanged.

~~~sh
(
  set -eu
  shasum -a 256 -c SHA256SUMS-installation
  cache=/Users/Shared/AuroraInstallerTestPayloads
  for file in kali-xfce-beta2-native-review-20261228.zip installer-data-kali-xfce-stage1.json; do
    digest=$(shasum -a 256 "$file" | awk '{print $1}')
    folder="$cache/$digest"
    mkdir -p "$folder"
    name="$file"
    if [ "$file" = installer-data-kali-xfce-stage1.json ]; then
      name=installer-data-kali-xfce.json
    fi
    cp "$file" "$folder/$name"
    cmp "$file" "$folder/$name"
  done
)
~~~

Stop if any command fails. The app also verifies sizes and checksums against its signed catalogue.

### 4. Use the macOS installer

Once you have verified the package’s origin, open **Kali-Beta-2-Installer-fixed.pkg** if macOS allows it. Follow the macOS installer, then open **Applications → Kali Beta 2 Installer**. The window title is **Aurora Installer**.

**Screen 1 · Show Kali with ⌘ D**

On **Choose**, Kali may be hidden. Leave Omarchy and the desktop cards alone. With the installer active, press **Command (⌘) + D**. Developer mode applies to this session.

![Welcome screen before enabling developer mode](01-accueil.png)

**Screen 2 · Configure Developer setup**

Look for the orange **Developer mode** badge. **Turn off** disables it. Keep **27.2 (Qualified Default)** under **macOS Stub**, select **Install** under **Boot Into**, and leave both Aura stages on **Bundled default**. Click **Choose a Distribution**. Avoid *Custom* and *Chainload* for this procedure.

![Developer setup with 27.2 and Install selected](02-mode-dev.png)

**Screen 3 · Select Kali Linux and XFCE**

**Nightly** identifies the testing channel on this build. Select **Kali Linux**, check the orange outline and **XFCE – Lightweight desktop**, then click **Continue**. If Kali is missing or the app rejects your configuration, stop. *Verify Kali Beta 2 Installer Payload…* is for file review only.

![Kali Linux selected with XFCE](03-kali-xfce.png)

**Complete the installation**

1. **Space** — verify the target disk, Linux allocation and preservation of macOS. Stop if the plan differs from your intent.
2. **Install** — review the summary before confirming. Follow owner authorization prompts and keep the Mac plugged in.
3. **Finish** — read the instructions before shutdown. Follow the displayed macOS Recovery and startup selection steps. Continue with Kali Minimal below.

### 5. First boot into Kali Minimal

1. On the tested MacBook Air M5, press **Fn + Control + Option + F3** together to open the Linux text console (TTY3). Sign in with your Kali username and password. Password input stays invisible. This shortcut opens a console. The next commands install a graphical terminal.
2. Connect to the internet and check free disk space. Run these commands **in Kali**, one at a time. Review APT’s proposed changes. Stop if it proposes removing Aurora boot components.

~~~sh
sudo apt update
sudo apt install xfce4-terminal
sudo apt install kali-linux-default
~~~

The terminal emulator becomes available in a graphical session. The last command installs the standard Kali tools. Stay in the text console to add a desktop.

3. **Choose one desktop** if you want to add one. For **GNOME**, run `sudo apt install kali-desktop-gnome`. For **KDE Plasma**, run `sudo apt install kali-desktop-kde`. If asked, choose GDM3 for GNOME or SDDM for KDE. You can keep LightDM for XFCE.
4. Once APT finishes successfully, save your work and run `sudo reboot`. Select the desired desktop at sign-in.

Kali documentation · [Desktop environments](https://www.kali.org/docs/general-use/switching-desktop-environments/) · [Metapackages](https://www.kali.org/docs/general-use/metapackages/)

### Beta 2 source code

[Download the source archive](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Aurora-beta-2-public.tar.gz) and its [SHA-256 checksum](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Aurora-beta-2-public.tar.gz.sha256). Run `shasum -a 256 -c Kali-Aurora-beta-2-public.tar.gz.sha256` in the download folder.

The automatic source archives for the original tag contain only the README. Use the archive linked above. Three test files containing keys are excluded. See the archive README for dependencies and validation limits.

[Beta 2 release](https://github.com/keiibin/Kali-Aurora/releases/tag/beta-2) · [Upstream Aurora Installer](https://github.com/aurora-silicon/aurora-installer/tree/d25f5af42e6c1fd5c1c20f55d8944640c73c541f)

## License and credits

Kali-Aurora adapts [Aurora Installer](https://github.com/aurora-silicon/aurora-installer/tree/d25f5af42e6c1fd5c1c20f55d8944640c73c541f) under the [MIT license](LICENSE). The Aura bootloader retains MIT for inherited m1n1 code and GPL-2.0-only for Aurora Silicon contributions. Logos, fonts and distribution packages have separate terms.

[Full credits, copyright notices and source history](CREDITS.md#english)

## Acknowledgements

Thank you to [Aurora Silicon](https://github.com/aurora-silicon) and [Asahi Linux](https://asahilinux.org/) for their work on the installer, boot process and Apple Silicon support. Kali Aurora would not have been possible without their contributions. This is an independent community project.

---

## Français

> [!CAUTION]
> **Beta 2 expérimentale réservée aux développeurs.** L’installation exige de savoir utiliser la ligne de commande Linux, gérer les partitions, utiliser la récupération macOS et résoudre les problèmes de démarrage. Vous installez et utilisez cette version à vos propres risques. Dans les limites autorisées par la loi applicable, les responsables du projet déclinent toute responsabilité en cas de problème technique, de perte de données, de panne au démarrage ou de dommage lié à l’installation ou à l’utilisation.

> **Tests effectués sur un seul MacBook Air M5.** Le mainteneur a installé et testé la Beta 2 uniquement sur la machine ci-dessous. Aucune installation n’a été effectuée sur un autre MacBook, y compris une autre configuration M5. La compatibilité avec les autres modèles reste inconnue.

| Composant | Machine de test |
|---|---|
| Modèle | MacBook Air · Mac17,3 · J813 |
| Puce et processeur | Apple M5 · 10 cœurs (4 super cœurs et 6 cœurs économes) |
| GPU intégré | 8 cœurs · accélération matérielle non testée |
| Mémoire unifiée | 16 Go |
| SSD interne | Apple AP0512Z · 500,3 Go indiqués par macOS |

**[Télécharger l’installateur macOS (.pkg · 19,6 Mo)](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Beta-2-Installer-fixed.pkg)** · [Mode d’emploi illustré](https://github.com/keiibin/Kali-Aurora#installation-de-la-beta-2)

Le paquet installe l’application sur macOS. Pour installer Kali, téléchargez aussi le ZIP, le JSON Stage 1 et le manifeste indiqués dans le guide.

**La Beta 2 démarre sur Kali Minimal.** XFCE est le profil affiché par l’installateur. Sur le MacBook Air M5 testé, le mainteneur a ensuite installé avec succès les outils Kali standard et GNOME. KDE Plasma est une autre option d’installation dont le fonctionnement reste à confirmer sur cette machine.

**Pas encore testés** — son, accélération GPU, webcam et autres périphériques. La récupération après incident reste à valider. Ce résultat concerne la configuration testée et ne garantit pas la compatibilité avec d’autres Mac.

**Beta 3 en développement** — l’objectif est de proposer dès l’installation Kali standard avec le choix entre KDE Plasma, GNOME et XFCE.

> [!WARNING]
> Préversion expérimentale pour Apple J813 uniquement. Le paquet macOS n’est pas signé. L’installation modifie le disque et le démarrage du Mac. Réservez-la à une machine de test avec une sauvegarde vérifiée. Si macOS bloque le paquet ou si une vérification échoue, arrêtez-vous sans désactiver les protections.

## Installation de la Beta 2

### 1. Préparer le Mac

Ce guide concerne le **MacBook Air M5 J813 (j813ap)**. La valeur **27.2** est celle du champ *macOS Stub* dans l’installateur. Vérifiez que l’application la propose comme *Qualified Default*. Branchez le Mac au secteur, gardez une connexion Internet pour les composants Apple et [sauvegardez vos données](https://support.apple.com/fr-fr/102603). Prévoyez de l’espace libre pour le cache, la préparation et Linux.

### 2. Télécharger et vérifier les fichiers

Enregistrez ces quatre fichiers dans un dossier vide. Conservez le ZIP intact.

- [Kali-Beta-2-Installer-fixed.pkg](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Beta-2-Installer-fixed.pkg)
- [kali-xfce-beta2-native-review-20261228.zip](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/kali-xfce-beta2-native-review-20261228.zip)
- [installer-data-kali-xfce-stage1.json](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/installer-data-kali-xfce-stage1.json)
- [SHA256SUMS-installation](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/SHA256SUMS-installation)

Le fichier sans suffixe `installer-data-kali-xfce.json` de la préversion initiale sert à la revue. Son empreinte diffère de celle du catalogue intégré au paquet corrigé. Pour installer, utilisez exclusivement le fichier **stage1** lié ci-dessus.

Dans Terminal, ouvrez le dossier des téléchargements concernés (tapez `cd` suivi d’une espace, glissez le dossier dans Terminal et validez), puis lancez :

~~~sh
shasum -a 256 -c SHA256SUMS-installation
~~~

Les trois résultats doivent indiquer **OK**. Les sommes vérifient l’intégrité des fichiers, sans authentifier l’éditeur du paquet.

### 3. Préparer le cache local

Cette version cherche l’image et les métadonnées sur le Mac. Les adresses de test du catalogue ne permettent pas leur téléchargement automatique. Dans le même dossier, exécutez ce bloc. Il copie le JSON sous le nom attendu par l’installateur sans modifier le téléchargement original.

~~~sh
(
  set -eu
  shasum -a 256 -c SHA256SUMS-installation
  cache=/Users/Shared/AuroraInstallerTestPayloads
  for fichier in kali-xfce-beta2-native-review-20261228.zip installer-data-kali-xfce-stage1.json; do
    empreinte=$(shasum -a 256 "$fichier" | awk '{print $1}')
    dossier="$cache/$empreinte"
    mkdir -p "$dossier"
    nom="$fichier"
    if [ "$fichier" = installer-data-kali-xfce-stage1.json ]; then
      nom=installer-data-kali-xfce.json
    fi
    cp "$fichier" "$dossier/$nom"
    cmp "$fichier" "$dossier/$nom"
  done
)
~~~

En cas d’erreur, arrêtez-vous. L’application contrôle aussi la taille et l’empreinte des fichiers avec son catalogue signé.

### 4. Utiliser l’installateur sur macOS

**Ouvrir l’application**

Si vous avez vérifié la provenance du paquet et que macOS l’autorise, ouvrez **Kali-Beta-2-Installer-fixed.pkg**. Suivez l’assistant macOS, puis ouvrez **Applications → Kali Beta 2 Installer**. La fenêtre porte le titre **Aurora Installer**.

**Écran 1 · Afficher Kali avec ⌘ D**

Dans **Choose**, la carte Kali peut être absente. Ne sélectionnez ni Omarchy ni les bureaux affichés sur cette première capture. Gardez la fenêtre active et appuyez simultanément sur **Commande (⌘) + D**. Le mode développeur de l’application reste actif pour cette session.

![Accueil avant activation du mode développeur](01-accueil.png)

**Écran 2 · Configurer Developer setup**

Vérifiez que le bandeau orange **Developer mode** apparaît. **Turn off** désactive ce mode. Sous **macOS Stub**, conservez **27.2 (Qualified Default)**. Dans **Boot Into**, sélectionnez **Install**. Laissez **Aura Stage 1** et **Aura Stage 2** sur *Bundled default*. Cliquez sur **Choose a Distribution** en bas à droite. N’utilisez ni *Custom* ni *Chainload* pour ce parcours.

![Developer setup avec 27.2 et Install sélectionnés](02-mode-dev.png)

**Écran 3 · Choisir Kali Linux et XFCE**

Sur la configuration testée, le badge **Nightly** correspond au canal de test. Sélectionnez la carte **Kali Linux**. Vérifiez son contour orange et la mention **XFCE – Lightweight desktop**, puis cliquez sur **Continue**. GNOME s’ajoute après le premier démarrage. Si Kali reste absent ou si la configuration est refusée, arrêtez-vous. La commande *Verify Kali Beta 2 Installer Payload…* sert uniquement à la revue des fichiers.

![Kali Linux sélectionné avec le bureau XFCE](03-kali-xfce.png)

**Terminer l’installation**

1. **Space** — vérifiez le disque cible, l’espace réservé à Linux et la conservation de macOS. Arrêtez-vous si le plan ne correspond pas à votre choix.
2. **Install** — relisez le récapitulatif avant de confirmer et suivez les demandes d’autorisation du propriétaire. Laissez le Mac branché pendant les écritures.
3. **Finish** — lisez les consignes avant l’arrêt. Suivez les instructions affichées pour la récupération macOS (Recovery) et le choix du système de démarrage. Passez ensuite à Kali Minimal ci-dessous.

### 5. Premier démarrage sur Kali Minimal

1. Sur le MacBook Air M5 testé, appuyez simultanément sur **Fn + Control + Option + F3** pour ouvrir la console texte Linux (TTY3). Connectez-vous avec votre identifiant et votre mot de passe Kali. Le mot de passe ne s’affiche pas pendant la saisie. Ce raccourci ouvre la console. Les commandes suivantes installent le terminal graphique.
2. Connectez-vous à Internet et vérifiez l’espace libre. Lancez ces commandes **dans Kali**, une par une. Examinez les changements proposés par APT. Arrêtez-vous si APT propose de supprimer des composants de démarrage Aurora.

~~~sh
sudo apt update
sudo apt install xfce4-terminal
sudo apt install kali-linux-default
~~~

Le terminal graphique sera accessible dans une session de bureau. La dernière commande installe les outils standard de Kali (« Kali normal »). Restez dans la console pour ajouter un bureau.

3. **Choisissez un seul bureau** si vous souhaitez en ajouter un. Pour **GNOME**, lancez `sudo apt install kali-desktop-gnome`. Pour **KDE Plasma**, lancez `sudo apt install kali-desktop-kde`. Si un gestionnaire de connexion est demandé, choisissez GDM3 pour GNOME ou SDDM pour KDE. Vous pouvez conserver LightDM pour XFCE.
4. Une fois les installations terminées sans erreur, enregistrez votre travail et lancez `sudo reboot`. Sélectionnez le bureau souhaité à la connexion.

Documentation Kali · [Environnements de bureau](https://www.kali.org/docs/general-use/switching-desktop-environments/) · [Métapaquets](https://www.kali.org/docs/general-use/metapackages/)

### Code source de la Beta 2

[Télécharger les sources de Kali Aurora Beta 2](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Aurora-beta-2-public.tar.gz) et [leur empreinte SHA-256](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Aurora-beta-2-public.tar.gz.sha256). Vérification dans le dossier de téléchargement avec `shasum -a 256 -c Kali-Aurora-beta-2-public.tar.gz.sha256`.

Les archives automatiques « Source code » du tag initial ne contiennent que le README. Utilisez le lien ci-dessus. Trois fichiers de test contenant des clés sont exclus. Le README de l’archive précise les dépendances et limites de validation.

[Préversion Beta 2](https://github.com/keiibin/Kali-Aurora/releases/tag/beta-2) · [Base Aurora Installer](https://github.com/aurora-silicon/aurora-installer/tree/d25f5af42e6c1fd5c1c20f55d8944640c73c541f)

## Licence et crédits

Kali-Aurora adapte [Aurora Installer](https://github.com/aurora-silicon/aurora-installer/tree/d25f5af42e6c1fd5c1c20f55d8944640c73c541f) sous [licence MIT](LICENSE). Dans le chargeur de démarrage Aura, le code hérité de m1n1 reste sous MIT et les contributions d’Aurora Silicon sont sous GPL-2.0-only. Les logos, les polices et les paquets de la distribution ont leurs propres conditions.

[Crédits complets, mentions de droits d’auteur et historique des sources](CREDITS.md#français)

## Remerciements

Merci aux équipes d’[Aurora Silicon](https://github.com/aurora-silicon) et d’[Asahi Linux](https://asahilinux.org/) pour leur travail sur l’installateur, le démarrage et la prise en charge d’Apple Silicon. Sans leurs contributions, Kali Aurora n’aurait pas été possible. Ce projet communautaire est indépendant et non officiel.
