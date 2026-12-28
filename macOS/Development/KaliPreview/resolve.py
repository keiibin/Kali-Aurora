"""Offline Debian relationship audit, never a substitute for configuring packages."""
from collections import defaultdict, deque
from functools import lru_cache
import re

import rootfs


def compare_part(a, b):
    def order(c):
        if c == "~":
            return -1
        if not c or c.isdigit():
            return 0
        return ord(c) + (0 if c.isalpha() else 256)

    while a or b:
        while (a and not a[0].isdigit()) or (b and not b[0].isdigit()):
            delta = order(a[:1]) - order(b[:1])
            if delta:
                return delta
            a, b = a[1:], b[1:]
        x, y = re.match("[0-9]*", a)[0], re.match("[0-9]*", b)[0]
        delta = int(x or 0) - int(y or 0)
        if delta:
            return delta
        a, b = a[len(x):], b[len(y):]
    return 0


def compare(a, b):
    def parts(v):
        epoch, _, rest = v.partition(":")
        upstream, _, rev = (rest or v).rpartition("-")
        return int(epoch if rest else 0), upstream or rev, rev if upstream else "0"

    x, y = parts(a), parts(b)
    return x[0] - y[0] or compare_part(x[1], y[1]) or compare_part(x[2], y[2])


@lru_cache(None)
def atom(text):
    m = re.fullmatch(r"([a-z0-9+.-]+)(?::(arm64|any|native|armhf))?\s*(?:\((<<|<=|=|>=|>>)\s*([^ )]+)\))?", text.strip())
    if not m:
        raise ValueError("Unsupported relation: " + text)
    name, arch, op, version = m.groups()
    # Foreign alternatives cannot be satisfied by native packages.
    return (name + ":armhf" if arch == "armhf" else name), op, version


def matches(version, op, target):
    if not op:
        return True
    if not version:
        return False
    d = compare(version, target)
    return {"<<": d < 0, "<=": d <= 0, "=": d == 0, ">=": d >= 0, ">>": d > 0}[op]


def relations(p, field):
    return [x.strip() for x in p.get(field, "").split(",") if x.strip()]


def offers(pkg):
    yield pkg["Package"], pkg["Version"]
    for item in relations(pkg, "Provides"):
        name, _, version = atom(item)
        yield name, version


def providers(pool, text):
    name, op, target = atom(text)
    return [p for p, v in pool.get(name, ()) if matches(v, op, target)]


def audit(selected):
    active = defaultdict(list)
    for p in selected.values():
        for name, v in offers(p):
            active[name].append((p, v))
    errors, replacements = [], []
    for n, p in selected.items():
        for field in ("Pre-Depends", "Depends"):
            for group in relations(p, field):
                if not any(providers(active, a) for a in group.split("|")):
                    errors.append(f"{n} {field}: {group}")
        for field in ("Conflicts", "Breaks", "Replaces"):
            for rule in relations(p, field):
                for other in providers(active, rule):
                    if other is not p:
                        dest = replacements if field == "Replaces" else errors
                        dest.append(f"{n} {field}: {rule} [{other['Package']}]")
    return sorted(set(errors)), sorted(set(replacements))


class Index:
    def __init__(self, feeds):
        self.feeds = feeds
        self.pool = defaultdict(list)
        self.essential = set()
        for origin in ("aurora", "kali"):
            for name, rows in feeds[origin].items():
                for p in rows:
                    p["origin"] = origin
                    if origin == "kali" and p.get("Essential") == "yes":
                        self.essential.add(name)
                    for offered, version in offers(p):
                        self.pool[offered].append((p, version))

    def resolve(self, desktop):
        seeds = rootfs.plan(self.feeds, desktop)["seeds"]
        selected, active = {}, defaultdict(list)
        queue = deque()

        def add(p):
            n = p["Package"]
            if n in selected:
                return
            selected[n] = p
            for offered, version in offers(p):
                active[offered].append((p, version))
            for field in ("Pre-Depends", "Depends"):
                queue.extend(relations(p, field))

        for n, seed in seeds.items():
            add(self.feeds[seed["origin"]][n][0])
        for n in sorted(self.essential):
            add(self.feeds["kali"][n][0])
        while queue:
            alternatives = queue.popleft().split("|")
            if any(providers(active, a) for a in alternatives):
                continue
            choices = [p for a in alternatives for p in sorted(
                providers(self.pool, a), key=lambda p: p["Package"] != atom(a)[0])
                if p["Package"] not in selected]
            if choices:
                add(choices[0])
        errors, replacements = audit(selected)
        fields = ("Package", "Version", "Architecture", "origin", "Filename", "Size",
                  "SHA256", "Essential", "Depends", "Pre-Depends", "Provides", "Conflicts",
                  "Breaks", "Replaces")
        return {"profile": "kali-" + desktop, "architecture": "arm64", "board": "apple,j813",
                "installable": False, "configured": False, "issues": errors,
                "essential": sorted(self.essential), "replacements": replacements,
                "packages": [{f: selected[n][f] for f in fields if f in selected[n]}
                             for n in sorted(selected)]}


def locked_profiles():
    index = Index({n: rootfs.load_feed(rootfs.CACHE, n) for n in rootfs.FEEDS})
    return {d: index.resolve(d) for d in rootfs.DESKTOPS}


if __name__ == "__main__":
    profiles = locked_profiles()
    for desktop, result in profiles.items():
        print(desktop, len(result["packages"]), len(result["essential"]), len(result["issues"]))
        print(*result["issues"][:12], sep="\n")
    if any(result["issues"] for result in profiles.values()):
        raise SystemExit(2)
