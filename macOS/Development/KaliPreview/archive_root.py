"""Stream data.tar into a Linux tar without creating any of its paths on macOS."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile

from rootfs import CACHE
from system_config import configure
from verify_inputs import verify


def source(p):
    return CACHE / "inputs" / Path(p["Filename"]).name


def member(path, kind):
    files = subprocess.check_output(["/usr/bin/tar", "-tf", path], text=True).splitlines()
    name, = [s for s in files if s.startswith(kind + ".tar")]
    return subprocess.check_output(["/usr/bin/tar", "-xOf", path, name])


def clean(name):
    if name.startswith("/") or ".." in name.split("/") or "\0" in name:
        raise ValueError("Unsafe archive name " + name)
    return "/".join(x for x in name.split("/") if x not in ("", "."))


def check_path(name, seen):
    parts = name.split("/")
    for end in range(1, len(parts)):
        parent = "/".join(parts[:end])
        if parent in seen and not seen[parent][0].isdir():
            raise ValueError("Archive traversal via " + parent)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def prepare(packages, out, desktop):
    seen, controls, pending, collisions = {}, {}, [], []
    diversions = {
        ("grub2-common", "usr/sbin/update-grub"): ".debian",
        ("libpython3.14-stdlib", "usr/lib/python3.14/EXTERNALLY-MANAGED"): ".original",
    }
    applied = []
    with tarfile.open(out / "rootfs-preparation.tar", "x", format=tarfile.PAX_FORMAT) as dest:
        for p in packages:
            key = p["Package"]
            path = source(p)
            verify(path, p)
            controls[key] = {}
            with tarfile.open(fileobj=io.BytesIO(member(path, "control"))) as control:
                for entry in control:
                    label = clean(entry.name)
                    if label in ("preinst", "postinst", "prerm", "postrm", "triggers", "conffiles"):
                        raw = control.extractfile(entry).read()
                        controls[key][label] = {
                            "sha256": hashlib.sha256(raw).hexdigest(),
                            "actions": [s for s in ("ldconfig", "systemctl", "update-initramfs",
                                "dracut", "update-grub", "update-aura", "setcap", "adduser",
                                "useradd", "dpkg-divert", "update-alternatives", "depmod")
                                if s.encode() in raw],
                        }
            with tarfile.open(fileobj=io.BytesIO(member(path, "data"))) as data:
                for entry in data:
                    name = clean(entry.name)
                    if not name:
                        continue
                    if (key, name) in diversions:
                        applied.append([key, name, name + diversions[key, name]])
                        name += diversions[key, name]
                    check_path(name, seen)
                    if not (entry.isreg() or entry.isdir() or entry.issym() or entry.islnk()):
                        raise ValueError("Special node: " + name)
                    entry.name = name
                    entry.mtime = 0
                    entry.pax_headers = {k: v for k, v in entry.pax_headers.items()
                                         if k not in ("mtime", "ctime", "atime", "path", "linkpath")}
                    if entry.islnk():
                        entry.linkname = clean(entry.linkname)
                        pending.append(entry.linkname)
                    if name in seen:
                        previous, owner = seen[name]
                        if previous.isdir() and entry.isdir():
                            continue
                        collisions.append([name, owner, key])
                        continue
                    seen[name] = entry, key
                    dest.addfile(entry, data.extractfile(entry) if entry.isreg() else None)
        system = configure(dest, seen, packages, desktop)
    write_json(out / "configuration.json", controls)
    return {"system": system, "entries": len(seen), "collisions": collisions, "diversions": applied,
            "missingLinks": sorted(set(pending) - seen.keys()),
            "postinst": sum("postinst" in v for v in controls.values()),
            "configured": False}
