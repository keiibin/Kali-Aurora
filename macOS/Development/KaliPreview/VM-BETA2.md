# Kali Aurora Beta 2 sur J813 — préparation isolée

Ce kit de travail ne fournit ni disque amorçable ni autorisation d’installation. Ne pas démarrer le Mac sur ces fichiers. Ne transmettre aucun périphérique physique à la VM. Le script natif build-profiles.sh conserve sa vérification de carte et ne fait pas partie du parcours en VM.

Utiliser une VM jetable QEMU/KVM Debian ARM64 à pages de 16 Kio avec un compte ordinaire, Python 3.11+, gpgv, Bash 5, mmdebstrap, les espaces de noms utilisateur et les deux trousseaux de confiance préinstallés indépendamment sous /usr/share/keyrings. Comparer la somme du kit avec celle obtenue à la source avant extraction. Ne pas installer de clé à partir de cette archive. Dans le dossier extrait, vérifier les sommes puis choisir le profil à tester.

```bash
sha256sum -c SHA256SUMS
bash build-vm.sh minimal
bash build-vm.sh gnome
```

Sans argument, build-vm.sh traite Minimal, XFCE puis GNOME et s’arrête à la première erreur. Cette copie conserve la sélection XFCE de V1. Les trois plans passent la résolution statique, sous réserve de validation réelle par APT. Les index signés expirent ou peuvent être remplacés sur le miroir. Si le contrôle échoue, requalifier le jeu complet. Les sommes locales seules ne prouvent pas l’origine.

Le résultat userspace-only.tar doit rester accompagné de seeds.json, userspace.json et SHA256SUMS. Seul un lot validé et de provenance maîtrisée peut entrer dans une seconde VM jetable dédiée à la construction des images. Le script seal-image.sh y utilise un fichier ordinaire et des périphériques loop. Ne jamais le lancer sur l’hôte. Aucune de ces étapes ne qualifie le matériel.
