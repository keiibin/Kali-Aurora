"""Rebuild Minimal and assemble desktop staging archives without installation."""
from pathlib import Path
import sys
import tempfile

from archive_root import prepare, write_json
from local_build import sha, validate
from resolve import locked_profiles
from rootfs import CACHE


def check(build):
    validate(build)
    profiles = locked_profiles()
    for name, lock in profiles.items():
        if lock["issues"]:
            raise ValueError(lock["issues"])
        with tempfile.TemporaryDirectory(dir=CACHE) as work:
            out = Path(work)
            report = prepare(lock["packages"], out, name)
            print(name, report, flush=True)
            if report["collisions"] or report["missingLinks"]:
                raise ValueError("Unresolved archive entries")
            write_json(out / "archive.json", report)
            write_json(out / "package-manifest.json", lock)
            if sha(out / "package-manifest.json") != sha(build / (name + "-lock.json")):
                raise ValueError("Lock changed")
            if name == "minimal":
                for p in out.iterdir():
                    if sha(p) != sha(build / p.name):
                        raise ValueError("Rebuild differs: " + p.name)
                print("Minimal archive and metadata reproduced", flush=True)
            else:
                sums = "".join(sha(p) + "  " + p.name + "\n" for p in sorted(out.iterdir()))
                (out / "SHA256SUMS").write_text(sums)
                target = CACHE / (build.name + "-" + name)
                if target.exists():
                    raise FileExistsError(target)
                out.rename(target)


if __name__ == "__main__":
    check(CACHE / sys.argv[1])
