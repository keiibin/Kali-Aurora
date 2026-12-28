# Protocole de qualification J813

Document uniquement. Aucun essai physique autorisé à ce stade. Aucun résultat ci-dessous n'est acquis pour Kali.

## Conditions préalables

1. Confirmer localement Mac17,3, J813, T8142, GPU G17G et variante exacte 8 ou 10 cœurs. Ne collecter aucun numéro de série ou identifiant personnel. Consulter la [matrice M5](https://github.com/aurora-silicon/hardware-validation/blob/main/Series/M5.md).
2. Exiger un système configuré, un initramfs d'installation validé et une livraison signée autorisant précisément cette carte et ce profil. Vérifier la plage de firmware et les avertissements dans scripts/supported-models.json. Le dossier J813 décrit un essai Debian avec stub 26B123 et macOS 27.2 ou ultérieur. Il ne qualifie pas Kali.
3. Faire examiner le parcours de restauration et de retour à macOS. Exiger une sauvegarde restaurable vérifiée, une récupération éprouvée, une alimentation stable, un moyen d'entrée indépendant et une autorisation explicite ultérieure du propriétaire. Toute exigence de changement des protections suspend le protocole.

## Matrice de recette future

Pour chaque ligne, noter versions et empreintes publiques, résultat observé, limites et retour macOS. Écarter tout journal contenant données privées, tickets de firmware ou secrets. Arrêter à la première incohérence.

| Phase | Conditions de réussite |
|---|---|
| Démarrage et récupération | Stage 1, Aura, Stage 2, U-Boot, UEFI, GRUB et noyau identifiés. Contrôler le choix de démarrage et le retour macOS, à froid et après redémarrage |
| Stockage | NVMe stable, volumes Linux identifiés par UUID, macOS préservé, absence d'erreur I/O et chiffrement conforme |
| Affichage et entrée | DCP, écran Retina, luminosité, clavier interne, trackpad, gestes et clavier USB opérationnels avant puis après ouverture de session |
| USB et réseau | Contrôleurs et branchements à chaud, N1 Wi-Fi et Bluetooth, reconnexion après veille. Vérifier la limitation connue d'initialisation N1 de la version de référence. Prévoir Ethernet externe |
| GPU | Vérifier le rendu matériel G17G, le compositeur, le changement d'échelle et la stabilité. Distinguer un rendu logiciel d'une accélération effective |
| Alimentation | Contrôler charge, décharge, alimentation USB-C, températures et régulation sous charge, puis plusieurs cycles de veille et réveil |
| Audio | Maintenir les haut-parleurs muets jusqu'à preuve du profil de calibration, de la chaîne DSP et du service de protection. Arrêter si un mécanisme manque |
| Mise à jour | Valider les hooks noyau et initrd, la régénération contrôlée de Stage 2 et GRUB, la restauration d'une version antérieure et le retour vers macOS |

Aucune validation d'un autre modèle ou d'une autre distribution ne remplace cette recette.
