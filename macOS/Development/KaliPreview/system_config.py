"""Target-only configuration. Never follow a guest path on the build host."""
import io
from pathlib import PurePosixPath
import tarfile

from rootfs import CACHE, FEEDS, load_feed
from verify_inputs import SOURCES

UNIT = "usr/lib/systemd/system/"
MANAGERS = {"minimal": None, "xfce": "lightdm.service", "gnome": "gdm.service"}
SERVICES = ("NetworkManager", "bluetooth", "aurora-peripherals", "aurora-firstboot",
            "systemd-timesyncd", "systemd-resolved")


def apt_files(packages):
    files = {}
    for name, (_, _, suite, key) in FEEDS.items():
        files[f"etc/apt/sources.list.d/{name}.sources"] = (
            f"Types: deb\nURIs: {SOURCES[name]}\nSuites: {suite}\nComponents: main\n"
            f"Architectures: arm64\nSigned-By: /usr/share/keyrings/{name}-archive-keyring.gpg {key}\n"
        )
    names = sorted(p["Package"] for p in packages if p["origin"] == "aurora")
    if not names:
        raise ValueError("No approved platform packages")
    # The signed archive-keyring package already ships aurora.pref, including
    # a generic 995 preference and speaker protection. Never overwrite it.
    excluded = sorted(set(load_feed(CACHE, "aurora")) - set(names))
    files["etc/apt/preferences.d/00-kali-platform.pref"] = (
        "Package: " + " ".join(names) + "\nPin: release o=Aurora Silicon,n=aurora\nPin-Priority: 995\n\n"
        "Package: " + " ".join(excluded) + "\nPin: release o=Aurora Silicon\nPin-Priority: -1\n\n"
        "Package: asahi-audio alsa-ucm-conf-asahi speakersafetyd\nPin: release o=Kali\nPin-Priority: -1\n"
    )
    return files


def configure(dest, seen, packages, desktop):
    manager = MANAGERS[desktop]
    required = {"usr/bin/apt", "usr/bin/dpkg", "usr/lib/aurora/aurora-firstboot",
                "usr/lib/systemd/systemd", "usr/share/keyrings/kali-archive-keyring.gpg",
                "usr/share/keyrings/aurora-archive-keyring.gpg", "usr/lib/locale/C.utf8"}
    if desktop == "gnome":
        required.add("usr/share/gnome-session/sessions/gnome-initial-setup.session")
    if desktop == "xfce":
        required.update(("usr/bin/xfce4-session", "usr/bin/Xorg"))
    files = apt_files(packages)
    files.update({
        "etc/default/locale": "LANG=C.UTF-8\n",
        "etc/locale.conf": "LANG=C.UTF-8\n",
        "etc/default/keyboard": 'XKBMODEL="pc105"\nXKBLAYOUT="us"\nXKBVARIANT=""\nXKBOPTIONS=""\n',
        "etc/vconsole.conf": "KEYMAP=us\n",
        "etc/NetworkManager/conf.d/10-aurora.conf": "[main]\ndns=systemd-resolved\n",
        "var/lib/aurora/firstboot/pending": "",
    })
    links = {"etc/resolv.conf": "/run/systemd/resolve/stub-resolv.conf"}
    units = {"default.target": "graphical.target" if manager else "multi-user.target"}
    if manager:
        units["display-manager.service"] = manager
    for service in SERVICES:
        group = "sysinit" if service in ("systemd-timesyncd", "systemd-resolved") else "multi-user"
        units[f"{group}.target.wants/{service}.service"] = service + ".service"
    for name, target in units.items():
        required.add(UNIT + target)
        links["etc/systemd/system/" + name] = "/" + UNIT + target
    missing = required - seen.keys()
    if missing:
        raise ValueError(f"Missing system components: {sorted(missing)}")
    for name in sorted(files.keys() | links.keys()):
        for parent in reversed(PurePosixPath(name).parents):
            path = str(parent)
            if path == ".":
                continue
            if path in seen:
                if not seen[path][0].isdir():
                    raise ValueError("Non-directory parent: " + path)
                continue
            entry = tarfile.TarInfo(path)
            entry.type, entry.mode = tarfile.DIRTYPE, 0o755
            dest.addfile(entry)
            seen[path] = entry, "configuration"
        if name in seen:
            raise ValueError("Refusing to replace packaged file " + name)
        entry = tarfile.TarInfo(name)
        if name in links:
            entry.type, entry.mode, entry.linkname = tarfile.SYMTYPE, 0o777, links[name]
            dest.addfile(entry)
        else:
            data = files[name].encode()
            entry.size = len(data)
            dest.addfile(entry, io.BytesIO(data))
        seen[name] = entry, "configuration"
    return {"files": sorted(files), "links": links, "owner": "deferred to aurora-firstboot",
            "desktop": desktop, "packageScriptsExecuted": False}
