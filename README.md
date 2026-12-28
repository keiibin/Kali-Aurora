# Kali Aurora Beta 2 · Apple Silicon

**[Télécharger l’installateur macOS (.pkg · 19,6 Mo)](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Beta-2-Installer-fixed.pkg)** · [Mode d’emploi illustré](https://github.com/keiibin/Kali-Aurora#installation-de-la-beta-2)

Le paquet installe l’application sur macOS. Pour installer Kali, téléchargez aussi le ZIP, le JSON Stage 1 et le manifeste indiqués dans le guide.

**Le test de démarrage de la Beta 2 a réussi sur Apple J813.** Lors de l’essai rapporté par le mainteneur, Kali a démarré sur une base minimale avec le bureau XFCE. L’installation de l’ensemble des modules GNOME du profil Kali, puis celle de la sélection standard d’outils Kali (« Kali normal »), ont fonctionné. GNOME et les outils standard s’ajoutent après le premier démarrage.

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
3. **Finish** — lisez les consignes avant l’arrêt. Suivez les instructions affichées pour la récupération macOS (Recovery) et le choix du système de démarrage. Vérifiez ensuite que la session XFCE s’ouvre.

### 5. Ajouter GNOME et les outils Kali standard

Dans un terminal **sous Kali**, vérifiez l’espace disponible et examinez les changements proposés par APT avant de confirmer chaque étape. Si APT propose de retirer des composants de démarrage Aurora, interrompez l’opération.

~~~sh
sudo apt update
sudo apt install kali-desktop-gnome
sudo apt install kali-linux-default
~~~

Si un gestionnaire de connexion est demandé, choisissez GDM pour utiliser GNOME par défaut, ou conservez LightDM pour XFCE. Fermez la session et choisissez le bureau voulu sur l’écran de connexion. Le profil standard installe la sélection d’outils par défaut de Kali.

Documentation Kali · [Environnements de bureau](https://www.kali.org/docs/general-use/switching-desktop-environments/) · [Métapaquets](https://www.kali.org/docs/general-use/metapackages/)

### Code source de la Beta 2

[Télécharger les sources de Kali Aurora Beta 2](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Aurora-beta-2-public.tar.gz) et [leur empreinte SHA-256](https://github.com/keiibin/Kali-Aurora/releases/download/beta-2/Kali-Aurora-beta-2-public.tar.gz.sha256). Vérification dans le dossier de téléchargement avec `shasum -a 256 -c Kali-Aurora-beta-2-public.tar.gz.sha256`.

Les archives automatiques « Source code » du tag initial ne contiennent que le README. Utilisez le lien ci-dessus. Trois fichiers de test contenant des clés sont exclus. Le README de l’archive précise les dépendances et limites de validation.

[Préversion Beta 2](https://github.com/keiibin/Kali-Aurora/releases/tag/beta-2) · [Base Aurora Installer](https://github.com/aurora-silicon/aurora-installer/tree/d25f5af42e6c1fd5c1c20f55d8944640c73c541f)

## Remerciements

Merci aux équipes d’[Aurora Silicon](https://github.com/aurora-silicon) et d’[Asahi Linux](https://asahilinux.org/) pour leur travail sur l’installateur, le démarrage et la prise en charge d’Apple Silicon. Sans leurs contributions, Kali Aurora n’aurait pas été possible. Ce projet communautaire est indépendant et non officiel.
