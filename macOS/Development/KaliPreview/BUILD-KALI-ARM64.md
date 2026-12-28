# Construction locale ARM64

Exécuter depuis `macOS/Development/KaliPreview` avec Python 3.11 ou ultérieur, cryptography pour les tests, Bash 5, gpgv, bsdtar macOS, e2fsprogs dans `/opt/homebrew/opt/e2fsprogs/sbin` et Xcode. Prévoir plus de 10 Gio libres pour un nouveau lot. Les opérations ci-dessous n'utilisent ni hôte distant ni environnement virtualisé.

## Entrées authentifiées

Le cache `../../.build/kali-beta1` contient les fichiers InRelease, aurora.InRelease, kali.gpg, aurora.gpg, kali.gz et aurora.xz, puis les paquets dans inputs. Les empreintes de clés attendues figurent dans rootfs.py. Les index datent du 24 décembre 2026. La limite locale est sept jours et la première échéance signée prévaut. Après expiration, obtenir séparément de nouveaux index signés et examiner les changements de versions. La vérification de SHA256SUMS reste possible hors ligne. Elle ne prolonge aucune validité.

```bash
export PYTHONPYCACHEPREFIX="$PWD/../../.build/kali-beta1/pycache"
python3 -m py_compile *.py
python3 -m unittest discover -v
python3 verify_inputs.py
python3 resolve.py
```

Si les archives manquent, `python3 cache_packages.py minimal` puis les variantes xfce et gnome demandent les paquets publics en HTTPS. L'acquisition est distincte de la construction hors ligne. Le choix se limite à Kali main et au dépôt de plateforme Aurora. Les paquets sont vérifiés avant réutilisation.

## Assemblage hors ligne

```bash
python3 local_build.py
```

Recopier le nom de lot imprimé dans la variable build ci-dessous pour une reconstruction. L'exemple désigne le lot existant. Les étapes check_profiles et staging_config créent des répertoires voisins et refusent d'écraser les résultats précédents.

```bash
build=beta1-3xqyshm0
python3 contract.py "$build"
(cd "../../.build/kali-beta1/$build" && shasum -a 256 -c SHA256SUMS)
# Uniquement pour un nouveau lot
python3 check_profiles.py "$build"
python3 staging_config.py "$build"
bash build.sh "$build"
```

Le constructeur lit data.tar sans extraire ses chemins sur macOS. Chaque fichier régulier destiné à debugfs reçoit un nom numérique temporaire. Les propriétaires, permissions, liens et en-têtes PAX sont transportés dans le tar. Les dates des entrées sont normalisées. Les deux renommages anticipés suivent les scripts preinst de kali-defaults et aurora-boot. Aucune diversion dpkg n'est enregistrée. L'inventaire configuration.json donne les empreintes des scripts et des indices sur leurs actions. Le contenu des scripts reste dans les .deb.

La version locale de mke2fs refuse l'import tar direct, faute de prise en charge de libarchive. Le constructeur crée uniquement de nouveaux fichiers ordinaires et utilise debugfs pour remplir ext4 hors montage. Le tar est la référence pour les métadonnées. Les UUID et dates internes ext4 peuvent différer. Ne pas assimiler la reproductibilité du tar à celle d'un système de fichiers complet.

Les anciens scripts build-rootfs.sh et check-rootfs.sh visent Linux et ne font pas partie de cette procédure. Aucun script de maintenance Linux ne doit être exécuté sur macOS.
