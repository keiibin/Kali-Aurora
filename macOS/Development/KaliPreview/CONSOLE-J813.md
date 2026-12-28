# J813 — préparation du terminal Kali

Lot local beta1-nboq80sk. Le profil minimal désigne la base Kali rolling sans bureau. Il ne contient pas la collection kali-linux-everything. Aucun accès au disque physique, aucune nouvelle entrée de démarrage. L’application Preview est indépendante du lot.

Depuis macOS/Development/KaliPreview avec les [prérequis de construction](BUILD-KALI-ARM64.md) et les index signés encore valides, reproduire les fichiers dans un nouveau dossier.

```bash
python3 -B cache_packages.py minimal
python3 -B local_build.py
```

Pour contrôler le lot existant, utiliser les commandes suivantes. Pour un nouveau lot, remplacer le nom par celui imprimé à la fin de la construction.

```bash
python3 -B -m unittest discover
python3 -B readiness.py beta1-nboq80sk --console
```

Le code 2 signifie BLOCKED. Les 376 paquets ont été vérifiés. L’archive contient les six exécutables ARM64 de console contrôlés et 106 scripts postinst non exécutés. Voir le [rapport](../../.build/kali-phase2/console.json). Le fichier initramfs.img sert au diagnostic, sans shell interactif. Ne démarrer aucun artefact de ce dossier.

## Suite de la qualification

- Obtenir un environnement Linux ARM64 isolé et non privilégié. Ne pas utiliser l’installation Aurora courante comme racine cible. Valider mmdebstrap, les clés et les préférences APT, dpkg, les comptes et PAM sans connexion automatique ni mot de passe prédéfini.
- Le module dracut 97aurora-root exige /etc/aurora/image-layout. Le constructeur Linux reste bloqué tant qu’un contrat de stockage distinct, revu et vérifiable n’est pas fourni. Ne jamais copier la configuration ou les UUID du système existant. Les contrôles Linux n’ont pas été exécutés.
- Faire valider les identifiants propres à la nouvelle installation, la sélection de la racine, le montage persistant, les pilotes NVMe, le clavier interne, la console et le maintien des protections audio. Exiger un initramfs final inspecté, Stage 2, ESP, GRUB et un catalogue signé adapté. Aucun de ces éléments ne peut être déduit du succès d’e2fsck.
- Avant toute intervention matérielle, vérifier indépendamment le retour à macOS et Aurora, les sauvegardes et la récupération. Premier critère de succès futur, connexion locale authentifiée et identification de Kali ARM64 sur la racine attendue, puis retour vérifié aux deux systèmes initiaux. Voir le [protocole J813](HARDWARE-M5-J813.md).

## Assemblage de travail J813

Depuis ce dossier, `python3 -B stage2_candidate.py beta1-nboq80sk` contrôle le lot console puis écrit dans un répertoire de revue distinct un assemblage mono-carte Aura + DTB J813 + U-Boot compressé selon la formule du bootchain.py fourni. [Rapport de relecture](../../.build/kali-beta1/j813-review-eq4n2_eb/review.json). Ce fichier non signé ne valide ni la sélection ABI, ni les options de plateforme, ni la politique de confinement. Aucune copie sur ESP. Le lot initial reste inchangé et bloqué.

Le constructeur Linux demande au profil minimal la création du marqueur de premier démarrage, la cible texte et le service propriétaire. Il contrôle les utilitaires de gestion du compte, PAM et le contenu de l’initramfs. Ces changements ne sont pas exécutés sous macOS. Aucun compte par défaut.

## Construire et contrôler les paquets avant le stockage

Sur un hôte Linux ARM64 isolé uniquement, depuis ce dossier, avec Python 3.11+, Bash 5, mmdebstrap, gpgv, les trousseaux officiels vérifiés et les espaces de noms utilisateur activés, exécuter sans sudo la commande suivante.

```bash
bash build-rootfs.sh minimal ../../.build/kali-beta1 --userspace-only
```

Le mode produit uniquement userspace-only.tar, seeds.json, userspace.json et SHA256SUMS. Il ne prépare aucun volume. Le rapport contrôle les paquets explicitement demandés et les fichiers de connexion, sans ouvrir de session. La décision reste BLOCKED. Le chemin de construction persistant conserve le refus en l’absence de plan de stockage. Les index doivent être valides et identiques à ceux des dépôts lors de la construction. Aucun envoi automatique de données.
