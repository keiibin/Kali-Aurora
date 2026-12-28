"""Plan a Kali ARM64 userspace from the two local, signed package indexes."""
import argparse
import datetime
import email.utils
import gzip
import hashlib
import json
import lzma
from pathlib import Path
import re
import subprocess

from verify_inputs import ROOT

CACHE = ROOT.parents[1] / ".build/kali-beta2"
FEEDS = {
    "kali": ("InRelease", "gz", "kali-rolling", "827C8569F2518CC677FECA1AED65462EC8D5E4C5"),
    "aurora": ("aurora.InRelease", "xz", "aurora", "EC1D8379B48ADD58D5C8A74E52BF31CC0019FCFE"),
}
KALI_CORE = "2026.4.6"
KERNEL_PACKAGE = "7.4.0-aurora24-1"
BASE = """kali-system-core login login.defs bash passwd adduser libpam-runtime keyutils apt systemd-resolved libnss-resolve libpam-systemd iproute2 tzdata keyboard-configuration xkb-data systemd-timesyncd
base-files kali-archive-keyring kali-defaults systemd-sysv systemd-cryptsetup
dracut grub-efi-arm64-bin grub2-common cryptsetup-bin btrfs-progs network-manager
wpasupplicant bluez ca-certificates sudo locales console-setup curl vim-tiny""".split()
PLATFORM = """aurora-archive-keyring linux-image-aurora aurora-userpages aurora-boot
aurora-firstboot aurora-firmware aurora-m5-platform-config aura uboot-aurora update-aura
aurora-audio aurora-wifi-firmware aurora-system-fixes aurora-bless""".split()
MESA = "libgbm1 libegl-mesa0 libgl1-mesa-dri mesa-libgallium mesa-vulkan-drivers".split()
DESKTOPS = {
    "minimal": [],
    "xfce": "xfce4 lightdm lightdm-gtk-greeter xserver-xorg dbus-x11 network-manager-applet nm-connection-editor".split(),
    "gnome": "gnome-core gdm3 gnome-initial-setup".split(),
}


def check_release(text, suite, suffix, now):
    if f"Suite: {suite}" not in text.splitlines():
        raise ValueError("Unexpected suite")
    fields = dict(line.split(": ", 1) for line in text.splitlines() if ": " in line)
    issued = email.utils.parsedate_to_datetime(fields["Date"])
    expires = issued + datetime.timedelta(days=7)
    if "Valid-Until" in fields:
        expires = min(expires, email.utils.parsedate_to_datetime(fields["Valid-Until"]))
    if not issued <= now < expires:
        raise ValueError("Stale or future package index")
    path = f"main/binary-arm64/Packages.{suffix}"
    matches = [line.split() for line in text.splitlines()
               if line.endswith(" " + path) and len(line.split()) == 3
               and re.fullmatch("[0-9a-f]{64}", line.split()[0])]
    if len(matches) != 1:
        raise ValueError("Missing or ambiguous ARM64 index")
    digest, size, _ = matches[0]
    return {"SHA256": digest, "Size": size}


def load_feed(cache, name):
    filename, suffix, suite, fingerprint = FEEDS[name]
    release = (cache / filename).read_bytes()
    status = subprocess.run(
        ["gpgv", "--keyring", str(cache / f"{name}.gpg"), "--status-fd", "2", "--output", "-", "-"],
        input=release, capture_output=True, check=True,
    )
    signers = [line.split()[-1] for line in status.stderr.decode().splitlines()
               if line.startswith("[GNUPG:] VALIDSIG ")]
    if signers != [fingerprint]:
        raise ValueError("Unexpected archive signing key")
    record = check_release(status.stdout.decode(), suite, suffix, datetime.datetime.now(datetime.UTC))
    data = (cache / f"{name}.{suffix}").read_bytes()
    if len(data) != int(record["Size"]) or hashlib.sha256(data).hexdigest() != record["SHA256"]:
        raise ValueError("Index differs from signed release")
    unpack = gzip.decompress if suffix == "gz" else lzma.decompress
    packages = {}
    for stanza in unpack(data).decode().split("\n\n"):
        fields = dict(line.split(": ", 1) for line in stanza.splitlines()
                      if line and not line.startswith(" ") and ": " in line)
        if fields.get("Architecture") in ("arm64", "all"):
            packages.setdefault(fields["Package"], []).append(fields)
    return packages


def plan(feeds, desktop):
    selected = {}
    for origin, names in [
        ("kali", BASE + DESKTOPS[desktop]),
        ("aurora", PLATFORM + (MESA if DESKTOPS[desktop] else [])),
    ]:
        for name in names:
            candidates = feeds[origin].get(name, [])
            if len(candidates) != 1:
                raise ValueError(f"{origin}: expected one candidate for {name}, got {len(candidates)}")
            pkg = candidates[0]
            if not re.fullmatch(r"[a-zA-Z0-9.+:~-]+", pkg["Version"]):
                raise ValueError("Invalid package version")
            selected[name] = {"origin": origin, "version": pkg["Version"], "sha256": pkg["SHA256"]}
    if selected["kali-system-core"]["version"] != KALI_CORE:
        raise ValueError("Unexpected Kali core version")
    if selected["linux-image-aurora"]["version"] != KERNEL_PACKAGE:
        raise ValueError("Unexpected Aurora kernel metapackage")
    if DESKTOPS[desktop] and len({selected[name]["version"] for name in MESA}) != 1:
        raise ValueError("Inconsistent Aurora Mesa versions")
    return {"profile": "kali-" + desktop, "board": "apple,j813", "bootable": False,
            "dependencyResolution": "pending APT", "seeds": selected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("desktop", choices=DESKTOPS)
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--include", action="store_true")
    args = parser.parse_args()
    cache = args.cache.resolve()
    feeds = {name: load_feed(cache, name) for name in FEEDS}
    result = plan(feeds, args.desktop)
    if args.include:
        print(",".join(f"{key}={value['version']}" for key, value in result["seeds"].items()))
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
