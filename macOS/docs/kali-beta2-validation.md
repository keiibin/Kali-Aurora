# Kali Aurora Beta 2 depuis Private V1 — 27 décembre 2026

**Décision de validation — bloquée.** Le paquet macOS est un candidat développeur local non signé et non notarié. Ne pas le déployer. Il réutilise les identifiants V1 et son installation pourrait remplacer l’application et le helper V1. Aucun paquet installé, aucune inscription de service, aucune manipulation de partition ou de Debian, aucun démarrage matériel.

## Référence et parcours

Travail sur feat/kali-beta2-from-v1. Les SHA-256 du paquet et du binaire de kali-private-native-20261227-135050 (build 2612271250) concordent dans la copie, aurora-kali-private et V1-Backup-20261227-161135. Paquet v3 `8969bf5fb015978f71f34f58ce7d4160d50371a8daf6ba44000753e9bec54c8d`. Les relevés .build/b2logs/v1-hashes, diff-v1 et diff-beta2 comparent les artefacts et les arbres hors caches.

Le registre Swift expose Kali XFCE uniquement en Debug local avec les deux options de test. Le choix de distribution et de bureau, le contrôle du modèle, le catalogue signé, la sélection de la charge locale, la préparation, la confirmation et le passage au helper puis à Recovery restent ceux de V1. Ce parcours a été inspecté dans les sources, sans installation. Le catalogue V1 testing cible apple,j813 et kali-xfce, utilise local-test.invalid et attend le ZIP V1 de 1 019 000 285 octets. Il ne référence aucune nouvelle image. La vérification XFCE V1 reste disponible. Le menu Kali Aurora Beta 2 ajoute une vérification indépendante de kali-review.json, des tailles, empreintes, métadonnées et du catalogue désactivé, sans machine qualifiée. Ces sommes locales ne prouvent pas la provenance.

## Intégration et limites

Reprise de la résolution des alternatives ARM, des contrôles du noyau et de la chaîne de démarrage, du kit VM et de l’assemblage pour examen de la Beta 2 existante. XFCE conserve la sélection légère V1, car l’extension de la Beta 2 existante avait des dépendances non résolues. Les anciens outils RAM Beta 1 restent hors du parcours.

Les index signés Kali du 25 décembre et Aurora du 27 décembre ont été vérifiés à la préparation. Revalider leur fraîcheur avant toute reconstruction. La version 2026.4.6 désigne kali-system-core dans kali-rolling. base-files indique 1:2026.4.0. Aucun numéro de version global de l’OS n’a été réécrit.

| Plan ARM64 | Paquets résolus | Absents du cache local | Interface |
|---|---:|---:|---|
| Minimal | 415 | 412 | console |
| XFCE | 775 | 772 | LightDM |
| GNOME | 1126 | 1123 | GDM |

Aucune anomalie du résolveur statique. Les plans .build/kali-beta2/*.json restent marqués non configurés et non installables. Le kit transfer-vts72vf_/kali-j813.tar contient les scripts et index. Les scripts refusent macOS. Il manque un environnement Linux ARM64 isolé compatible à pages de 16 Kio pour confirmer APT, configurer les trois systèmes et valider les images. Aucune image Beta 2 scellée.

Le paquet linux-image-7.4.0-aurora24 version 7.4.0-aurora24-1 correspond à la dépendance du métapaquet signé. Vérification du contenu, des options 16 Kio, Apple mailbox, NVMe Apple, Btrfs et dm-crypt, puis du DTB J813 et des fichiers Stage 2 relus. 112 variantes issues de 140 arbres. Stage 1 validé par Swift en Debug et Release. Le rapport .build/kali-beta2/boot-review-7_peblyj/review.json reste BLOCKED. Aucun test de démarrage, de périphériques, de session graphique ou de récupération physique.

## Paquet et contrôles

Depuis macOS, la construction a utilisé AURORA_KALI_BETA=1, AURORA_KALI_NATIVE_TEST=1, AURORA_LOCAL_PAYLOAD_TEST_BUILD=1, AURORA_DEVELOPER_BUILD=1 et AURORA_APP_VERSION=0.2.1 avec Packaging/build-app.sh, les entrées .build/private-release-5MZWn6iU et Packaging/build-developer-pkg.sh. Build 2612271518. Seul un séparateur numérique Swift sans effet sur la valeur a été reformatté après compilation.

Paquet .build/Beta2/Kali-Aurora-Beta-2.pkg de 20 646 461 octets. SHA-256 `062bad13d2e10b7446bcb1101a29f3fd66b8e0a129d7b972dec297fbb0beeb9b`. Sommes vérifiées via .build/b2logs/SHA256SUMS. Extraction pkgutil sans exécution, binaire identique à celui de l’app construite, helper root:wheel 0755, codesign strict et exigences réciproques du helper et de l’app vérifiées. Les deux signatures Ed25519 des catalogues embarqués sont valides avec la clé publique du build privé V1. Catalogue racine, signature et clé identiques octet pour octet à V1.

## Résultats dans .build/b2logs

- lint-final — lint strict du périmètre CI réussi après formatage. Le contrôle étendu Development signale séparément l’ordre des imports dans ReadinessCheck/main.swift.
- payload — 42 tests réussis. Compilation Python réussie. python-final — 29 sur 30. test_local_assembly_stays_out_of_live_installation_and_trust signale cinq fichiers déjà modifiés dans V1 par rapport à HEAD, dont le registre, l’identité et Recovery. Aucune exemption ajoutée.
- all — 198 tests scripts et 59 de conformité réussis. Sur 880 tests racine, 18 échecs, 13 erreurs et 89 ignorés. Domaines concernés : audio, bootpolicy, ISP, restauration, Wi-Fi et limites mémoire APFS.
- shell — 12 des 13 fixtures exécutées séparément réussissent. Le test d’identité échoue sur Release/trust-root.ed25519.pub (5e510a66…) face à la clé privée de distribution configurée (empreinte de clé publique 554474ea…). Aucune racine de confiance remplacée.
- debug et release — suites globales en échec, 19 assertions ou erreurs chacune, dont 17 invalidHelperIdentity, une attente de journal et la détection des cases à cocher. Les tests sans KALI_BOOT_TEST_DIR ont ignoré le contrôle Stage 1, repris avec les objets réels.
- native — 5 tests sur 8 réussis avec les options locales. Trois tests de sélection et de simulation supposent Kali absent alors que le registre Debug privé expose XFCE. Les 12 assertions en échec sont conservées. Le registre limité, le Stage 1, le transport, les trois cartes et les catalogues désactivés passent.
- release-focused — 20 tests Kali et hôtes non pris en charge réussis avec KALI_BOOT_TEST_DIR. Les deux scripts Linux refusent macOS avec le code 1.

La validation exige encore la résolution des écarts d’identité et des échecs de tests, des images configurées contrôlées et une qualification matérielle séparée avant toute décision de diffusion.
