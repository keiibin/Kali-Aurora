# Compatibilité de la Beta 1

| Domaine | Résultat local | Limite |
|---|---|---|
| ABI | ARM64, glibc 2.43-9, systemd et udev 262.2-1 | Aucun exécutable Linux testé sous Darwin |
| Index | 21 paquets Essential de Kali retenus dans chaque profil | Résolution statique monoarchitecture, sans transaction dpkg |
| Minimal | 359 paquets dont 45 Aurora | 100 postinst en attente |
| XFCE | 775 paquets dont 54 Aurora, LightDM, Xorg, libinput, NetworkManager, UPower | 159 postinst, mise à l'échelle Retina et session non testées |
| GNOME | 1 085 paquets dont 69 Aurora, GDM3, Shell, Xwayland | 198 postinst, Wayland et accélération non testés |
| Graphismes | Mesa Aurora 27.0.0~devel.202612232225.6e98bc6c876-1 | Mesa Kali 26.3.2-2 sous le seuil Breaks du noyau pour DRI et Vulkan |
| Audio | aurora-audio, PipeWire, speakerguardd-v2 | DSP, calibration et protection physique non qualifiés |
| Noyau | 7.3.0-11-aurora, 16 Kio, DTB T8142 J813 | Le DTB dynamique exige les corrections du démarrage Aurora |
| Initramfs | Apple Mailbox, DART, ext4 et xHCI intégrés, 24 modules avec dépendances | Présence seulement, sans chargement matériel ni racine persistante |
| Boot | ext4 1 Gio, noyau et initramfs de diagnostic | Ni ESP, ni configuration GRUB finalisée |
| Root | ext4 2 Gio de préparation | Contrat Debian Btrfs avec sous-volumes root et home non satisfait |
| Livraison | Contrat local, aucune admission | Aucun catalogue Kali signé ou profil de production |

## Analyse des dépendances

resolve.py suit Pre-Depends et Depends, les alternatives et Provides versionnés, puis vérifie Conflicts et Breaks sur la sélection entière. Replaces est signalé séparément. L'ordre privilégie les paquets du producteur matériel pour les dépendances partagées, avec choix explicite des racines Kali. Le moteur est glouton, sans recherche exhaustive, prise en charge multiarchitecture complète, simulation des mises à niveau ou ordre de configuration. Les manifestes conservent versions, sources, chemins, tailles et SHA-256. Les 21 Essential ne correspondent pas à la sélection historique de 21 fichiers de beta1-inputs.json.

Les scripts du noyau appellent depmod, dracut et update-grub. update-aura intervient dans Stage 2. systemd, udev, les comptes, les caches dynamiques, les capacités et les déclencheurs dpkg dépendent d'un système Linux. Les chemins vers les outils sont détectés statiquement. L'archive ne contient ni /etc/passwd initialisé ni /var/lib/dpkg/status. Darwin ne fournit pas l'ABI des appels système Linux, procfs Linux, sysfs ni les services de configuration. Une compilation croisée peut produire des binaires ELF mais ne permet pas de vérifier leur exécution. Aucun outil natif Btrfs utilisable n'a été identifié ici. Écrire un ext4 dans un fichier ne valide pas le contrat Btrfs.

## Références consultées

- [Debian Aurora, constructeur](https://github.com/aurora-silicon/debian-aurora/blob/main/scripts/build-image) et [disposition](https://github.com/aurora-silicon/debian-aurora/blob/main/docs/images.md). La référence utilise mmdebstrap et des outils Linux, GPT à secteurs de 4096 octets, ESP de 512 Mio et boot ext4.
- [Distribution Aurora](https://github.com/aurora-silicon/aurora-distributions/blob/main/.github/workflows/build-payload.yml). L'identité du producteur, le profil, le matériel et les condensats doivent être admis indépendamment.
- [Noyau J813](https://github.com/aurora-silicon/linux/blob/main/arch/arm64/boot/dts/apple/t8142-j813.dts) et [qualification](https://github.com/aurora-silicon/hardware-validation/blob/main/Boards/j813.md).
- [Relations Debian](https://www.debian.org/doc/debian-policy/ch-relationships.html), [mke2fs](https://man7.org/linux/man-pages/man8/mke2fs.8.html), [mkfs.btrfs](https://btrfs.readthedocs.io/en/latest/mkfs.btrfs.html).
