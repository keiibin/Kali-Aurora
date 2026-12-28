"""Separate reviewed-input candidates. Do not activate these sources on any host."""
import json
import subprocess
import tempfile
import sys
import tarfile

from local_build import sha, validate
from rootfs import CACHE, FEEDS
from verify_inputs import SOURCES


def verify_ring(archive, name):
    release, _, _, key = FEEDS[name]
    path = f"usr/share/keyrings/{name}-archive-keyring.gpg"
    entry = archive.getmember(path)
    if entry.issym() and name == "kali" and entry.linkname == "kali-archive-keyring.pgp":
        entry = archive.getmember("usr/share/keyrings/kali-archive-keyring.pgp")
    if not entry.isreg():
        raise ValueError(path)
    with tempfile.NamedTemporaryFile(dir=CACHE, suffix=".gpg") as ring:
        ring.write(archive.extractfile(entry).read())
        ring.flush()
        status = subprocess.check_output(["gpgv", "--keyring", ring.name, "--status-fd",
                                          "1", CACHE / release], text=True)
        if not any(line.startswith("[GNUPG:] VALIDSIG ") and line.endswith(key)
                   for line in status.splitlines()):
            raise ValueError("Unexpected key in packaged archive keyring")


def produce(build):
    validate(build)
    directory = CACHE / (build.name + "-config")
    directory.mkdir(exist_ok=True)
    if any(directory.iterdir()):
        raise FileExistsError(directory)
    with tarfile.open(build / "rootfs-preparation.tar") as archive:
        for name, (release, _, suite, key) in FEEDS.items():
            path = f"usr/share/keyrings/{name}-archive-keyring.gpg"
            verify_ring(archive, name)
            (directory / (name + ".sources")).write_text(
                f"Types: deb\nURIs: {SOURCES[name]}\nSuites: {suite}\nComponents: main\n"
                f"Architectures: arm64\nSigned-By: /{path} {key}\nEnabled: no\n")
    for desktop in ("minimal", "xfce", "gnome"):
        lock = json.loads((build / (desktop + "-lock.json")).read_text())
        names = " ".join(p["Package"] for p in lock["packages"] if p["origin"] == "aurora")
        (directory / (desktop + ".pref")).write_text(
            f"Package: {names}\nPin: release o=Aurora Silicon,n=aurora\nPin-Priority: 990\n\n"
            "Package: *\nPin: release o=Aurora Silicon,n=aurora\nPin-Priority: -1\n")
    (directory / "SHA256SUMS").write_text("".join(
        sha(p) + "  " + p.name + "\n" for p in sorted(directory.iterdir())))


if __name__ == "__main__":
    produce(CACHE / sys.argv[1])
