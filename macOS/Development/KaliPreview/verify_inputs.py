"""Cache and inspect a fixed subset of beta 1 inputs. Never install packages."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent
SOURCES = {
    "kali": "https://archive.kali.org/kali/",
    "aurora": "https://aurorasilicon.org/debian-aurora/testing/",
}


def verify(path, record):
    if path.stat().st_size != int(record["Size"]):
        raise ValueError(f"Unexpected length for {path.name}")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != record["SHA256"]:
            raise ValueError(f"Invalid digest for {path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "beta1-inputs.json").read_text())
    cache = ROOT.parents[1] / ".build/kali-beta1/inputs"
    cache.mkdir(parents=True, exist_ok=True)
    missing = []
    for record in manifest["packages"]:
        relative = record["Filename"]
        path = cache / Path(relative).name
        if not path.exists() and args.fetch:
            with tempfile.TemporaryDirectory(dir=cache) as scratch:
                candidate = Path(scratch) / path.name
                url = SOURCES[record["origin"]] + relative
                status = subprocess.run([
                    "curl", "--proto", "=https", "-fsSL", "--max-time", "90",
                    "--output", str(candidate), url,
                ])
                if status.returncode:
                    missing.append(path.name)
                    continue
                verify(candidate, record)
                candidate.rename(path)
        if not path.exists():
            missing.append(path.name)
            continue
        verify(path, record)
        print("Verified", path.name)
    if missing:
        raise SystemExit("Missing inputs: " + ", ".join(missing))
    print("Input hashes verified. Dependency closure and bootability remain untested.")


if __name__ == "__main__":
    main()
