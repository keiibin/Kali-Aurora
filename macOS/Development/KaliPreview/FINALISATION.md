# Qualification locale Kali ARM64 sur Mac17,3

Le lot `beta1-0nxffx3x` remplace les mesures historiques du prototype. Décision **BLOCKED**. Ne pas écrire ces fichiers sur un support de démarrage. Le registre de production et le catalogue signé ne proposent aucun profil Kali. Aucun essai matériel effectué.

| Profil | Paquets vérifiés | Scripts postinst en attente | Cible préparée |
|---|---:|---:|---|
| Minimal | 373 | 105 | multi-user |
| XFCE | 785 | 164 | graphique, LightDM |
| GNOME | 1097 | 204 | graphique, GDM |

Les trois archives contiennent APT, dpkg et systemd AArch64, deux sources main avec clés et empreintes distinctes, des préférences supplémentaires pour les paquets Aurora, NetworkManager, resolved, la synchronisation horaire, Bluetooth et le marqueur aurora-firstboot. C.UTF-8 et le clavier US sont des valeurs provisoires. Aucun compte ni mot de passe préconfiguré. Tester la création du propriétaire et son interaction avec GNOME Initial Setup. Contrôler les priorités avec apt-cache policy dans la cible avant toute mise à jour, y compris pour les paquets audio. Les exclusions calculées sur l’index actuel ne couvrent pas les futurs noms de paquets.

## Reconstruction et contrôle

Suivre les prérequis et la préparation des entrées de [BUILD-KALI-ARM64](BUILD-KALI-ARM64.md). Depuis ce dossier, lancer `python3 local_build.py`, puis `python3 check_profiles.py NOM_DU_NOUVEAU_LOT` une seule fois. La reconstruction Minimal a reproduit l’archive et ses métadonnées à l’identique. La reproductibilité des systèmes configurés et des images de disque reste à démontrer. Les index Kali rolling doivent rester valides.

Pour contrôler le lot existant depuis macOS/Development/KaliPreview, exécuter les commandes suivantes.

```bash
python3 -m py_compile *.py
python3 -m unittest discover -v
python3 readiness.py beta1-0nxffx3x
```

L’audit vérifie les sommes SHA-256 locales, les listes verrouillées, les clés contenues dans les archives contre les InRelease en cache, les déclarations APT, les exécutables et les services. Le code 2 accompagne le rapport BLOCKED. Une exception signale une erreur de contrôle. Les sommes locales ne constituent aucune signature de diffusion. Le rapport est disponible [ici](../../.build/kali-phase2/readiness.json). Les archives se trouvent dans [Minimal](../../.build/kali-beta1/beta1-0nxffx3x/), [XFCE](../../.build/kali-beta1/beta1-0nxffx3x-xfce/) et [GNOME](../../.build/kali-beta1/beta1-0nxffx3x-gnome/).

Depuis macOS, utiliser un dossier de sortie neuf pour l’application de simulation.

```bash
AURORA_PLAYGROUND=1 bash Packaging/build-aurora-preview.sh "$PWD/.build/kali-phase2/preview-new"
AURORA_PLAYGROUND=1 swift test -c debug -j 10
AURORA_PLAYGROUND=1 swift test -c release -j 10
bash test/all
xcrun swift-format lint --strict --recursive Package.swift Sources Plugins Tests Recovery/Package.swift Recovery/Sources Recovery/Tests Development/PlaygroundFixtures
```

## Conditions du futur dual boot

1. Finaliser la configuration Linux ARM64 en environnement isolé. Le constructeur macOS extrait les paquets sans exécuter leurs scripts Linux. Contrôler dpkg, passwd, group, PAM, le réseau, les locales et le premier démarrage sur chaque variante. Le constructeur mmdebstrap Linux expérimental reste non qualifié.
2. Faire valider un contrat de volumes Kali. [Debian Aurora](https://github.com/aurora-silicon/debian-aurora/blob/main/scripts/build-image) utilise ESP, boot ext4 et racine Btrfs avec sous-volumes. [Arch Linux ARM](https://github.com/aurora-silicon/alarm-aurora) utilise pacman et ses propres profils ext4 ou Btrfs. Les deux fichiers ext4 de travail ne satisfont aucun contrat Kali. Tester fstab et UUID sur images jetables, conserver macOS, ses conteneurs de récupération et le système de secours.
3. Qualifier le noyau 7.3.0-11-aurora à pages de 16 Kio et t8142-j813.dtb. L’initramfs diagnostique de 24 modules ne démarre aucune racine persistante. Construire et vérifier le véritable initramfs, Stage 2, U-Boot, ESP, GRUB et les entrées de démarrage avec les mainteneurs. Vérifier les firmwares autorisés et la mise à jour noyau. Aucun firmware du Mac n’a été extrait pour ce test.
4. Appliquer la [matrice J813](HARDWARE-M5-J813.md) et examiner la [fiche Aurora](https://github.com/aurora-silicon/hardware-validation/blob/main/Boards/j813.md). Le modèle local Mac17,3 correspond au M5 J813. Le test synthétique de planification couvre la contrainte de version et l’intervention du propriétaire en récupération. La référence expérimentale macOS 27.2 et stub 26B123 ne qualifie pas Kali. Vérifier notamment la détection N1, le Wi-Fi, Bluetooth, G17G, la sécurité des haut-parleurs, les entrées, NVMe, USB-C et la veille.
5. Exiger des artefacts signés et un catalogue approuvé pour ce modèle et ce profil, puis tester téléchargement interrompu, signature invalide, espace insuffisant, reprise et retour macOS sur banc autorisé. L’admission dans le registre de production reste conditionnée à ces validations. Le simulateur s’arrête à la remise en récupération. Aucun dry-run Kali réel de bout en bout disponible.

## Retour à macOS

Aucune restauration n’est requise pour cette simulation. Avant un futur essai physique, vérifier une sauvegarde restaurable et l’accès à la récupération avec le propriétaire. Pour un retour à macOS sur Apple Silicon, éteindre le Mac et maintenir le bouton d’alimentation jusqu’aux options de démarrage. Sélectionner le volume macOS et Continuer. Si le volume est absent, choisir Options puis Continuer pour accéder à la [récupération Apple](https://support.apple.com/fr-fr/guide/mac-help/mchl82829c17/mac). Suspendre l’essai si la récupération est indisponible. Ne supprimer aucun volume et ne modifier aucune politique de sécurité.

## Résultats sur macOS 27.3

- [Inventaire de travail](../../.build/kali-phase2/files.txt) sous macOS, y compris les fichiers déjà modifiés ou indexés avant la finalisation. Les résultats sous .build sont locaux et peuvent disparaître au nettoyage.
- Construction et intégration des profils dans rootfs.py, system_config.py, archive_root.py, local_build.py et check_profiles.py. Vérification des trousseaux partagée par staging_config.py et readiness.py. Cas négatifs dans test_readiness.py.
- Python compilé, 18 tests ciblés réussis. Audit des trois profils terminé avec le refus attendu. Vérification e2fsck en lecture seule des images de préparation Minimal réussie.
- Swift Debug et Release compilés avec Playground. KaliPlaygroundTests et NativeInstallerDryRunTests réussis dans les deux configurations. La simulation utilise les données du simulateur et le contrôle J813 utilise une configuration synthétique distincte. Vérification locale codesign de la Preview et lint strict réussis.
- Deux échecs dans chaque suite Swift complète, InstallerLogTests.swift ligne 324 (ko contre KB) et SpaceSplitCardTests.swift ligne 209 (détection du contrôle SwiftUI). Voir [Debug](../../.build/kali-phase2/final-debug.log) et [Release](../../.build/kali-phase2/final-release.log).
- [Suite portable](../../.build/kali-phase2/portable.log) avec 197 tests de scripts et 59 de conformité réussis, puis 880 tests à la racine dont 4 échecs de bornes APFS, 18 erreurs et 89 ignorés. Neuf erreurs concernent /proc/mounts et sept des permissions locales. Les [13 scripts shell](../../.build/kali-phase2/shell-results.log) exécutés séparément passent.
- [Relance hors bac à sable](../../.build/kali-phase2/retry.log) sur 121 tests concernés. Les erreurs de permissions disparaissent. Deux erreurs persistent dans les tests ISP et de reprise Wi-Fi.
