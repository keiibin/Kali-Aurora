# Résultats du 24 décembre 2026

Lot local `beta1-3xqyshm0`. Les [journaux bruts](../../.build/kali-beta1/tests/) restent dans le projet. Darwin ARM64, aucun démarrage Linux.

| Vérification | Résultat |
|---|---|
| Signature des deux InRelease | Réussite avec le cache et avec les trousseaux provenant des paquets |
| Trois profils | 359/359, 775/775, 1 085/1 085 paquets contrôlés. Les ensembles se recouvrent |
| Relations déclarées | Aucune dépendance obligatoire manquante ni incompatibilité déclarée résiduelle pour les sélections calculées |
| Archives | 19 574 entrées Minimal, 48 693 XFCE, 117 689 GNOME. Deux diversions prévues, aucune collision restante ni cible de lien physique manquante |
| Reproductibilité | Même SHA-256 du tar Minimal et des inventaires après reconstruction. Diagnostic EFI identique après deux assemblages. Les ext4 ne sont pas revendiqués reproductibles |
| Contrôle des images | e2fsck -fn réussi sur boot et root. Relecture du noyau et de usr/lib/os-release. Les 16 contrôles SHA-256 du lot Minimal et les 8 contrôles des bureaux passent |
| Contrat local | Présence et empreintes de dix composants, comparaison des sections EFI, manifestes confrontés aux index signés. Voir [contract.json](../../.build/kali-beta1/tests/contract.json) |
| Tests Python locaux | 14/14, dont refus des signatures altérées, profil, modèle, architecture, image incomplète, dépendance de module absente, empreinte et chemins dangereux |
| Scripts de distribution du projet | 89/89 |
| Syntaxe et formatage | py_compile, bash -n, swift-format strict récursif et git diff HEAD --check réussis |
| Sélecteur Swift | 14/14 en debug et 14/14 en release, dont les deux tests Kali |
| Prévisualisation | Compilation et signature ad hoc vérifiées. Ouverture et contrôle des trois compteurs, du rapport Minimal et de l'inspection simulée. Exécutable unique KaliPreview |
| Production | Aucun changement détecté dans Sources, Release, Packaging, Recovery, Package.swift ou scripts par rapport à HEAD |

## Échecs indépendants du prototype

Les suites Swift complètes restent en échec. Debug a exécuté 2 080 cas XCTest dont 13 ignorés et 2 échecs. Release a exécuté 2 057 cas XCTest dont 11 ignorés et 2 échecs. Les deux échecs déjà observés concernent InstallerLogTests.swift ligne 324 (1 ko au lieu de 1 KB) et SpaceSplitCardTests.swift ligne 209 (le témoin SwiftUI ne détecte pas la case à cocher).

Le dernier lancement de bash test/all valide les groupes de 197 et 59 tests, puis s'arrête dans le groupe de 880 avec 4 échecs, 18 erreurs et 89 ignorés. Les modules concernés sont bootpolicy_iscp, ipsw_source, isp, wifi_firmware_apfs_bounds, wifi_firmware_refresh et wifi_names. Plusieurs tests présupposent /proc/mounts. Ces familles présentaient déjà des erreurs lors des exécutions précédentes. Les étapes suivant cette interruption ne sont pas comptées comme validées.

La configuration Linux, la validation de la pile graphique, le démarrage réel, la signature officielle et la récupération restent non testés.
