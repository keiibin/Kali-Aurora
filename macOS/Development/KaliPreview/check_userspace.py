"""Inspect a configured Linux userspace tar without unpacking or running it."""
import argparse
import json
from pathlib import Path
import tarfile

from rootfs import BASE, DESKTOPS, KALI_CORE, KERNEL_PACKAGE, MESA, PLATFORM
from system_config import MANAGERS


def validate_plan(plan):
    desktop = plan["profile"].removeprefix("kali-")
    if desktop not in DESKTOPS or plan["profile"] != "kali-" + desktop:
        raise ValueError("Unknown Kali profile")
    if plan["board"] != "apple,j813" or plan["bootable"] is not False:
        raise ValueError("Expected the J813 userspace plan")
    platform = PLATFORM + (MESA if DESKTOPS[desktop] else [])
    expected = dict.fromkeys(BASE + DESKTOPS[desktop], "kali")
    expected.update(dict.fromkeys(platform, "aurora"))
    if {key: value["origin"] for key, value in plan["seeds"].items()} != expected:
        raise ValueError("Unexpected packages or origins in plan")
    if (plan["seeds"]["kali-system-core"]["version"] != KALI_CORE
            or plan["seeds"]["linux-image-aurora"]["version"] != KERNEL_PACKAGE):
        raise ValueError("Unexpected Beta 2 package versions")
    return desktop


def inspect(archive, plan):
    desktop = validate_plan(plan)
    manager = MANAGERS[desktop]
    links = {"etc/systemd/system/default.target": "graphical.target" if manager else "multi-user.target"}
    if manager:
        links["etc/systemd/system/display-manager.service"] = manager
    required = {"var/lib/dpkg/status", "etc/passwd", "etc/group", "etc/shadow",
                "etc/pam.d/login", "etc/pam.d/common-auth", "etc/pam.d/common-session",
                "etc/pam.d/common-account", "etc/pam.d/common-password",
                "etc/apt/preferences.d/aurora.pref", "usr/lib/aurora/aurora-firstboot",
                "var/lib/aurora/firstboot/pending"}
    status = ""
    for item in archive:
        name = item.name.removeprefix("./")
        if name in links:
            if not item.issym() or item.linkname not in (
                "/usr/lib/systemd/system/" + links[name], "/lib/systemd/system/" + links[name]
            ):
                raise ValueError("Unexpected unit " + name)
            del links[name]
        if name not in required:
            continue
        if not item.isfile() or (not item.size and not name.endswith("/pending")):
            raise ValueError("Invalid file " + name)
        if name == "var/lib/dpkg/status":
            status = archive.extractfile(item).read().decode()
        required.remove(name)
    required.update(links)
    if required:
        raise ValueError("Missing files: " + ", ".join(sorted(required)))
    return {"profile": plan["profile"], **verify_status(status, plan["seeds"])}


def verify_status(status, seeds):
    installed = {}
    for record in status.split("\n\n"):
        fields = dict(line.split(": ", 1) for line in record.splitlines()
                      if not line.startswith((" ", "\t")) and ": " in line)
        if not fields:
            continue
        state = fields["Status"]
        if state in ("deinstall ok config-files", "purge ok not-installed"):
            continue
        name = fields["Package"]
        if state != "install ok installed" or fields["Architecture"] not in ("arm64", "all") or name in installed:
            raise ValueError("Unexpected dpkg state for " + name)
        installed[name] = fields["Version"]
    for name, spec in seeds.items():
        if installed.get(name) != spec["version"]:
            raise ValueError("Missing or unexpected version for " + name)
    return {"installedPackages": len(installed), "installable": False, "bootTested": False,
            "decision": "BLOCKED", "scope": "userspace-only"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    with tarfile.open(args.archive, "r|*") as stream:
        print(json.dumps(inspect(stream, json.loads(args.plan.read_text())), indent=2))
