"""Offline checks for staging files. This is not a release catalog."""
import hashlib
import json
from pathlib import Path
import sys
import tarfile

from build_ram import KERNEL, pe_offset
from diagnostic import sections
from local_build import validate
from resolve import audit
from rootfs import CACHE, FEEDS, load_feed
from verify_inputs import ROOT, verify


def check_package(p, feeds):
    rows = feeds[p["origin"]][p["Package"]]
    keys = ("Architecture", "Version", "Filename", "Size", "SHA256")
    if not any(all(p[k] == row[k] for k in keys) for row in rows):
        raise ValueError("Not in signed indexes: " + p["Package"])


def check_lock(lock, profile, feeds):
    if (lock["profile"], lock["architecture"], lock["board"]) != (profile, "arm64", "apple,j813"):
        raise ValueError("Invalid profile binding")
    selected = {}
    for p in lock["packages"]:
        check_package(p, feeds)
        verify(CACHE / "inputs" / Path(p["Filename"]).name, p)
        selected[p["Package"]] = next(row for row in feeds[p["origin"]][p["Package"]]
                                      if row["SHA256"] == p["SHA256"])
    if len(selected) != len(lock["packages"]) or audit(selected)[0]:
        raise ValueError("Duplicate package or unsatisfied relation")
    for name, rows in feeds["kali"].items():
        if any(r.get("Essential") == "yes" for r in rows) and name not in selected:
            raise ValueError("Missing essential " + name)


def inspect(out):
    validate(out)
    feeds = {n: load_feed(CACHE, n) for n in FEEDS}
    for p in json.loads((ROOT / "beta1-inputs.json").read_text())["packages"]:
        check_package(p, feeds)
        verify(CACHE / "inputs" / Path(p["Filename"]).name, p)
    for d in ("minimal", "xfce", "gnome"):
        check_lock(json.loads((out / (d + "-lock.json")).read_text()), "kali-" + d, feeds)
    if (out / "minimal-lock.json").read_bytes() != (out / "package-manifest.json").read_bytes():
        raise ValueError("Manifest mismatch")
    efi = sections((out / "diagnostic-aa64.efi").read_bytes())
    if efi[b".linux"] != (out / "vmlinuz").read_bytes() or efi[b".initrd"] != (out / "initramfs.img").read_bytes():
        raise ValueError("Diagnostic sections differ")
    paths = {}
    with tarfile.open(out / "rootfs-preparation.tar") as archive:
        for name in ("usr/share/aura/stage1/aura-boot.macho", "usr/lib/aurora-boot/aura.bin",
                     "usr/lib/aurora-boot/u-boot-nodtb.bin", "usr/bin/update-aura",
                     "usr/lib/grub/arm64-efi/monolithic/grubaa64.efi",
                     "usr/lib/grub/arm64-efi/btrfs.mod", "usr/lib/grub/arm64-efi/linux.mod",
                     "usr/lib/dracut/modules.d/97aurora-root/module-setup.sh",
                     "boot/vmlinuz-" + KERNEL, "usr/lib/modules/" + KERNEL + "/dtb/apple/t8142-j813.dtb"):
            data = archive.extractfile(name).read()
            if not data or (name.endswith(".macho") and data[:8] != bytes.fromhex("cffaedfe0c000001")):
                raise ValueError(name)
            if name.endswith(".efi"):
                pe_offset(data)
            if name.endswith(".dtb") and data != (out / "t8142-j813.dtb").read_bytes():
                raise ValueError(name)
            if name.startswith("boot/") and data != efi[b".linux"]:
                raise ValueError(name)
            paths[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    return {"installable": False, "stage2Assembled": False, "files": paths,
            "model": "Mac17,3", "board": "apple,j813", "hardwareTested": False}


if __name__ == "__main__":
    print(json.dumps(inspect(CACHE / sys.argv[1]), indent=2))
