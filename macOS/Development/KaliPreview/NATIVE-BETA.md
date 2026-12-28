# Kali Beta 1 sur J813

## Construction Debian

Suivre [M5-NATIF.md](M5-NATIF.md) pour construire les trois systèmes en compte ordinaire sur Debian Aurora. Le fichier userspace-only.tar doit provenir de cette construction vérifiée. Les anciennes archives rootfs-preparation.tar sans postinst et le noyau du Debian installé ne conviennent pas. Vérifier les sommes de transport depuis la machine source. Un fichier SHA256SUMS joint à une archive ne prouve pas sa provenance.

## Finalisation en VM sur Debian

Le finaliseur de Debian Aurora exige un constructeur ARM64 privilégié et jetable. Depuis Debian natif, utiliser une VM Debian ARM64 QEMU/KVM sans disque physique transmis, sans partage hôte accessible en écriture ni données personnelles. La VM est uniquement le constructeur des fichiers images. Le système installé reste natif. Utiliser un noyau avec loop, Btrfs et partitions GPT, Bash 5, Python 3.11+, util-linux récent avec sfdisk --sector-size, udev, dosfstools, e2fsprogs, btrfs-progs et GNU tar. Prévoir de la place pour les fichiers temporaires, une image de 16 Gio et sa copie par profil. Traiter un profil à la fois. Ne pas exécuter le finaliseur directement sur le Debian du Mac.

Copier kali-seal.tar et le répertoire complet produit pour le profil dans la VM, vérifier leurs empreintes avant extraction. Exemple pour Minimal, depuis un dossier de travail neuf dans le disque virtuel, avec les quatre fichiers du profil sous entree-minimal.

```bash
tar -xf kali-seal.tar
sudo unshare --mount --propagation private bash kali-seal/seal-image.sh minimal entree-minimal
```

Pour XFCE et GNOME, remplacer les deux occurrences de minimal par xfce ou gnome respectivement. Ne transférer le dossier kali-minimal, kali-xfce ou kali-gnome affiché sur la ligne finale Review only que si la commande réussit. Ne jamais utiliser aurora.raw pour démarrer. En cas d’échec, conserver le journal et arrêter. Aucune validation Linux de ce script n’a encore été effectuée.

## Assemblage local macOS

Copier les trois dossiers de sortie vérifiés sous macOS/.build/kali-finalized. Depuis macOS, en conservant le modèle Recovery généré par Packaging/build-app.sh, exécuter dans Bash.

```bash
set -euo pipefail
for desktop in minimal xfce gnome; do
  python3 scripts/assemble-distribution-payload.py --kali-beta \
    --filesystems ".build/kali-finalized/kali-$desktop" \
    --recovery-app ".build/Kali-Beta-1/recovery-template/Aurora Installer.app" \
    --output ".build/kali-review/kali-$desktop"
done
```

Le ZIP et installer-data sont expérimentaux. Le rapport kali-review.json ne déclenche aucune adoption de publication. Le catalogue authentifié, la revue de la compatibilité du format kali-btrfs-v1 et du registre Swift, la signature et le déploiement du helper restent à réaliser. Ne pas donner aux fichiers Kali les identifiants Debian. Obtenir une autorisation explicite et vérifier la récupération avant tout essai physique.

## Reproduction des contrôles hors ligne

Depuis macOS/Development/KaliPreview, placer l’archive codeload aurora-silicon/aurora-platform du commit 230e393eb5855a1ab0a426e3ebe236a9d977087c sous ../../.build/kali-beta1/platform-230e393.tar.gz. Les deux outils contrôlent les empreintes du code source avant utilisation.

```bash
ctxr="$HOME/Desktop/Project Kali OS DualBoot/debian-aurora-main/scripts/prepare-ctxr-stage2.py"
python3 prepare_boot.py "$ctxr"
python3 export_finalizer.py "$ctxr"
```

prepare_boot.py recompose les fichiers de démarrage depuis les paquets Aurora vérifiés et contrôle le résultat avec boot_chain. Ce contrôle structurel ne remplace ni update-aura exécuté dans la cible, ni une validation du démarrage sur J813.
