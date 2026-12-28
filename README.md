# Kali Aurora Beta 2 · Apple Silicon

**Le test de démarrage de la Beta 2 a réussi sur Apple J813.** Lors de l’essai rapporté par le mainteneur, Kali a démarré sur une base minimale avec le bureau XFCE. L’installation de l’ensemble des modules GNOME du profil Kali, puis celle de la sélection standard d’outils Kali (« Kali normal »), ont fonctionné. GNOME et les outils standard s’ajoutent après le premier démarrage.

**Pas encore testés** — son, accélération GPU, webcam et autres périphériques. La récupération après incident reste à valider. Ce résultat concerne la configuration testée et ne garantit pas la compatibilité avec d’autres Mac.

**Beta 3 en développement** — l’objectif est de proposer dès l’installation Kali standard avec le choix entre KDE Plasma, GNOME et XFCE.

> [!WARNING]
> Préversion expérimentale pour Apple J813 uniquement. Le paquet macOS n’est pas signé. L’installation modifie le disque et le démarrage du Mac. Réservez-la à une machine de test avec une sauvegarde vérifiée. Si macOS bloque le paquet ou si une vérification échoue, arrêtez-vous sans désactiver les protections.

## Installation de la Beta 2

### 1. Préparer le Mac

La configuration ciblée par les métadonnées est **J813 (j813ap), firmware 27.2**. Vérifiez le modèle et la version du programme interne dans Informations système. La version du firmware est distincte de celle de macOS. Branchez le Mac au secteur, gardez une connexion Internet pour les composants Apple et [sauvegardez vos données](https://support.apple.com/fr-fr/102603). Prévoyez de l’espace libre pour le cache, la préparation et Linux.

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

### 4. Activer le mode DEV et installer

1. Ouvrez **Kali-Beta-2-Installer-fixed.pkg** si vous avez vérifié sa provenance et si macOS l’autorise. Lancez ensuite **Kali Beta 2 Installer** dans Applications.
2. Sur l’écran de choix du système, appuyez sur **⌘ D** pour activer **Developer Mode** dans l’application. Ce réglage vaut pour la session en cours et se désactive avec le même raccourci.
3. Dans **Developer setup**, choisissez **Install**. Conservez les réglages de démarrage proposés par défaut. Choisissez **Aurora, based on Kali Linux** puis **XFCE**. La commande *Verify Kali Beta 2 Installer Payload…* sert uniquement à la revue des fichiers.
4. Examinez le plan de disque, l’espace alloué à Linux et la conservation de macOS. Si Kali n’apparaît pas, si le modèle est refusé ou si le plan ne correspond pas à vos attentes, arrêtez-vous. Ne forcez aucune option de compatibilité.
5. Validez uniquement le plan attendu. Suivez les demandes d’autorisation du propriétaire et les instructions de l’assistant pour l’arrêt, la récupération macOS (Recovery) et le choix du système au démarrage. Ne coupez pas l’alimentation pendant les écritures.
6. Au premier démarrage, vérifiez que le bureau XFCE s’ouvre avant d’ajouter les composants facultatifs.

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
