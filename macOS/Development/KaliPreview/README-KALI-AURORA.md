# Aurora Kali Linux ARM64 Beta 1

Voir le [rapport de qualification actuel](FINALISATION.md). Les lots et résultats ci-dessous sont historiques.

Cette expérience locale cible le MacBook Air M5 J813. **Aucune image installable.** Aucun fichier de ce dossier ne doit être écrit sur un disque de démarrage. Le mot « Beta » désigne le projet local.

## Résultats

Le [lot Minimal](../../.build/kali-beta1/beta1-3xqyshm0/) contient les trois listes verrouillées, une archive Linux préparatoire, deux fichiers ext4, le noyau, le DTB, un initramfs et un diagnostic EFI sans console interactive. Le diagnostic reste distinct des fichiers ext4. Il ne monte aucune racine persistante.

Les archives [XFCE](../../.build/kali-beta1/beta1-3xqyshm0-xfce/) et [GNOME](../../.build/kali-beta1/beta1-3xqyshm0-gnome/) contiennent des fichiers extraits. Aucun des trois systèmes ne possède de base dpkg configurée. Les [sources APT proposées](../../.build/kali-beta1/beta1-3xqyshm0-config/) sont désactivées. Les [journaux](../../.build/kali-beta1/tests/) incluent les contrôles de livraison et les résultats des tests.

La [prévisualisation](../../.build/KaliPreview/build.LzYgguHm/Aurora%20Kali%20Preview.app) affiche les sélections et le rapport intégré lors de la compilation. Le bouton Continue mène au tableau de bord. Les données du Mac sont simulées. Les résultats des vérifications proviennent du lot local. La capacité affichée par le simulateur ne décrit pas le Mac physique.

## Documentation

- [Construction locale](BUILD-KALI-ARM64.md)
- [Matrice et limites](COMPATIBILITY.md)
- [Protocole matériel](HARDWARE-M5-J813.md)
- [Sécurité](SECURITY.md)
- [Résultats des tests](TEST-RESULTS.md)
- [Modifications](CHANGELOG.md)

Les fichiers générés sous `.build` sont locaux et peuvent disparaître lors du nettoyage SwiftPM. Les noms de lot changent à chaque construction.
