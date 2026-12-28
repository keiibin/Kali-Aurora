"""Package the native userspace builder and verified indexes for transport."""
import hashlib
from pathlib import Path
import shutil
import tarfile
import tempfile

from rootfs import CACHE, DESKTOPS, FEEDS, load_feed, plan
from verify_inputs import ROOT


def export():
    with tempfile.TemporaryDirectory() as work:
        kit = Path(work) / "kali-j813"
        indexes = kit / "indexes"
        indexes.mkdir(parents=True)
        for name in ("build-profiles.sh", "build-vm.sh", "build-rootfs.sh", "check-rootfs.sh", "check_userspace.py",
                     "rootfs.py", "verify_inputs.py", "system_config.py", "VM-BETA2.md"):
            shutil.copyfile(ROOT / name, kit / name)
        for feed, (release, suffix, _, _) in FEEDS.items():
            for name in (release, f"{feed}.{suffix}", f"{feed}.gpg"):
                shutil.copyfile(CACHE / name, indexes / name)
        feeds = {name: load_feed(indexes, name) for name in FEEDS}
        for profile in DESKTOPS:
            plan(feeds, profile)
        sums = []
        for path in sorted(kit.rglob("*")):
            if path.is_file():
                with path.open("rb") as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
                sums.append(f"{digest}  {path.relative_to(kit)}\n")
        (kit / "SHA256SUMS").write_text("".join(sums))
        output = Path(tempfile.mkdtemp(prefix="transfer-", dir=CACHE)) / "kali-j813.tar"
        with tarfile.open(output, "x") as archive:
            archive.add(kit, arcname=kit.name)
        print(output)


if __name__ == "__main__":
    export()
