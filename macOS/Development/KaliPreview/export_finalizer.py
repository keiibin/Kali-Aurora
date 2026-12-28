"""Export the pinned Debian Aurora finalizer with a separate Kali layout ID."""
import argparse
import hashlib
import io
from pathlib import Path
import tarfile
import tempfile

from prepare_boot import CACHE, CTXR_SHA, PLATFORM, PLATFORM_SHA, ROOT, pinned


def adapt(script):
    for old, new, count in (
        ("  debian-kde|", "  kali-xfce|kali-gnome|kali-minimal) distribution=kali backend=dracut;;\n  debian-kde|", 1),
        ("$distribution == debian ||", '$distribution == "kali" || $distribution == debian ||', 2),
        ("'debian':'debian',", "'kali':'kali','debian':'debian',", 1),
    ):
        if script.count(old) != count:
            raise ValueError("Unexpected Aurora finalizer revision")
        script = script.replace(old, new)
    return script


def export(ctxr):
    platform = pinned(CACHE / "platform-230e393.tar.gz", PLATFORM_SHA)
    files = {"prepare-ctxr-stage2.py": pinned(ctxr, CTXR_SHA)}
    with tarfile.open(fileobj=io.BytesIO(platform)) as archive:
        for name in ("finalize-image", "prepare-stage2.py", "harden-grub.py"):
            files[name] = archive.extractfile(f"aurora-platform-{PLATFORM}/images/{name}").read()
        files["LICENSE"] = archive.extractfile(f"aurora-platform-{PLATFORM}/LICENSE").read()
    files["finalize-image"] = adapt(files["finalize-image"].decode()).encode()
    for name in ("seal-image.sh", "check_userspace.py", "rootfs.py", "system_config.py", "verify_inputs.py"):
        files[name] = (ROOT / name).read_bytes()
    files["SHA256SUMS"] = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n"
                                 for name, data in sorted(files.items())).encode()
    folder = Path(tempfile.mkdtemp(prefix="seal-", dir=CACHE))
    with tarfile.open(folder / "kali-seal.tar", "x") as archive:
        for name, data in files.items():
            info = tarfile.TarInfo("kali-seal/" + name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    print(folder / "kali-seal.tar")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ctxr", type=Path)
    export(parser.parse_args().ctxr)
