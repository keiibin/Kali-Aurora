"""Acquire public OS packages into a local cache. No package is executed."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import tempfile

from resolve import locked_profiles
from rootfs import CACHE
from verify_inputs import SOURCES, verify


def fetch(p):
    relative = p["Filename"]
    if not re.fullmatch(r"pool/[a-zA-Z0-9_+.~/-]+\.deb", relative) or ".." in Path(relative).parts:
        raise ValueError(relative)
    target = CACHE / "inputs" / Path(relative).name
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
            candidate = Path(tmp) / target.name
            result = subprocess.run([
                "curl", "-q", "--proto", "=https", "--proto-redir", "=https", "-fsSL",
                "--max-time", "60", "--retry", "1", "--output", str(candidate),
                SOURCES[p["origin"]] + relative,
            ])
            if result.returncode:
                return p["Package"]
            verify(candidate, p)
            candidate.rename(target)
    verify(target, p)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("desktop", choices=["minimal", "xfce", "gnome"])
    parser.add_argument("--probe", action="store_true")
    args = parser.parse_args()
    packages = locked_profiles()[args.desktop]["packages"]
    if args.probe:
        packages = [p for p in packages if p["Package"] == "libc6"]
    with ThreadPoolExecutor(max_workers=5) as workers:
        missing = [n for n in workers.map(fetch, packages) if n]
    print(len(packages) - len(missing), "verified. Missing:", missing)
    if missing:
        raise SystemExit(1)
