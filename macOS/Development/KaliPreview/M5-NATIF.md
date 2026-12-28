# Construction locale sur Mac17,3

Le fichier macOS/scripts/supported-models.json documente un démarrage Debian Minimal sur J813, noyau 7.3.0-10-aurora, macOS 27.2 ou ultérieur, stub 26B123. La préparation Kali utilise 7.3.0-11-aurora. La validation de Debian ne se transfère pas à Kali. Prévoir Ethernet USB pour le cas où la puce N1 ne démarre pas.

Ce dossier transportable sert à contrôler et construire les paquets sur un Linux ARM64 natif déjà démarré. Il ne contient aucun installateur et ne change pas le démarrage. Une installation indépendante de Debian nécessite une décision séparée, une sauvegarde restaurable, un parcours de récupération vérifié et un canal signé disponible pour la carte. Ne pas réaffecter de volume existant.

Depuis le dossier extrait, en utilisateur ordinaire sur Debian ARM64, avec Bash 5, Python 3.11+, gpgv, mmdebstrap, espaces de noms utilisateur et trousseaux de construction vérifiés préinstallés, exécuter les commandes suivantes.

```bash
sha256sum -c SHA256SUMS
python3 -B rootfs.py minimal --cache indexes
bash build-rootfs.sh minimal indexes --userspace-only
```

Le constructeur exige les trousseaux de confiance correspondants sous /usr/share/keyrings et un accès HTTPS aux dépôts. Ne pas remplacer les clés système. Les métadonnées signées sont datées du 24 décembre 2026. En cas d’expiration, de changement de miroir ou de divergence d’empreinte, arrêter et requalifier les entrées. Les sommes locales contrôlent le transport uniquement.

Le résultat attendu sous Linux est une archive userspace-only.tar avec rapport userspace.json. Ne pas écrire cette archive sur un volume. Ne pas réutiliser les UUID, la configuration ESP ou le fichier image-layout de Debian. L’initramfs persistant et la chaîne Stage 2 exigent ensuite une configuration de stockage propre à Kali et une livraison qualifiée par Aurora. Aucun démarrage Kali n’est autorisé par cette étape.

## Lot des trois profils

Depuis macOS/Development/KaliPreview, exécuter `python3 export_profiles.py` puis `shasum -a 256 /chemin/vers/kali-j813.tar`. Transférer le fichier indiqué vers Debian. Comparer la somme obtenue par `sha256sum kali-j813.tar` à celle affichée sur le Mac avant extraction dans un dossier vide.

Sur Debian J813, utiliser un compte ordinaire avec les prérequis ci-dessus. Le constructeur compare les deux trousseaux du système aux copies du lot, sans les installer. Il télécharge les paquets à nouveau pour que mmdebstrap configure les dépendances et les scripts de maintenance dans son environnement de construction jetable. Ne jamais extraire les archives de préparation par-dessus Debian.

```bash
tar -xf kali-j813.tar
bash kali-j813/build-profiles.sh 2>&1 | tee construction.log
test "${PIPESTATUS[0]}" -eq 0
```

Le lot s’arrête au premier échec. Si les index distants ont changé, les anciennes versions peuvent être indisponibles avant même la date limite du 31 décembre 2026 à 11 h 56 UTC. Requalifier les index dans ce cas. Conserver le journal, les trois fichiers userspace.json, seeds.json et SHA256SUMS pour le contrôle. La création du propriétaire par Aurora en mode texte pour XFCE avant LightDM et par GNOME Initial Setup pour GNOME reste à tester. Aucun fichier produit ici ne doit être confié au helper macOS.
