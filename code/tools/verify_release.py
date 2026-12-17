#!/usr/bin/env python3
"""Check every file of this repository against the study's freeze records.

  python code/tools/verify_release.py            check everything, print a summary
  python code/tools/verify_release.py --list     also print the status of every pinned file
  python code/tools/verify_release.py --data     also require the third-party data and the detector outputs
                                                 (after code/fetch_data.py and unpacking detector-outputs.tar.zst)

The freeze records are the files frozen_*.json at the top of the repository, with the output digests in
FROZEN.md. A pinned file is reported as one of these.
  match                 the file is byte-identical to the frozen file
  redacted (listed)     a path or identifier was replaced, as listed in REDACTIONS.md, and the released copy
                        has the digest given there
  changed in study      the file no longer matches a digest recorded in the study, for a reason stated
                        in REDACTIONS.md
  fetch                 third-party data, not in the repository; code/fetch_data.py downloads it
  attachment            a detector output, in the release attachment detector-outputs.tar.zst
  not released          a run transcript (logs/), left out of the release
  CHANGED / MISSING     anything else. These are errors.
It also checks SHA256SUMS. The exit status is 1 if there is any error.
"""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|.*\|\s*`([0-9a-f]{64})`\s*\|\s*`([0-9a-f]{64})`\s*\|\s*$")
FULL = re.compile(r"^\|\s*`([^`]+)`[^|]*\|(?:[^|]*\|)*?\s*`([0-9a-f]{64})`\s*\|\s*$")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pins():
    """path -> set of pinned digests, from every freeze record and the full-length digests in FROZEN.md."""
    out = {}
    for rec in sorted(ROOT.glob("frozen_*.json")):
        for p, h in json.loads(rec.read_text())["files"].items():
            out.setdefault(p, set()).add(h)
    for line in (ROOT / "FROZEN.md").read_text().splitlines():
        m = FULL.match(line)
        if m and "…" not in line:
            path = m.group(1).split()[0]
            if "/" in path or "." in path:
                out.setdefault(path, set()).add(m.group(2))
    return out


def redactions():
    """path -> (original digest, released digest) for pinned files released as redacted copies, and the
    paths stated to have changed in the study after their freeze."""
    red, changed, section = {}, set(), None
    for line in (ROOT / "REDACTIONS.md").read_text().splitlines():
        if line.startswith("## "):
            section = line[3:].lower()
            continue
        if section and section.startswith("files pinned"):
            m = ROW.match(line)
            if m:
                red[m.group(1)] = (m.group(2), m.group(3))
        elif section and section.startswith(("a pinned file that changed", "a recorded digest")):
            changed.update(re.findall(r"^- `([^`]+)`", line))
    return red, changed


def manifest():
    with open(ROOT / "data/MANIFEST-sources.tsv") as f:
        return {r["path"]: r["sha256"] for r in csv.DictReader(f, delimiter="\t")}


def status(path, wanted, red, changed, man, need_data=False):
    p = ROOT / path
    if p.exists():
        d = sha(p)
        if d in wanted:
            return "match"
        if path in red and red[path][0] in wanted and red[path][1] == d:
            return "redacted (listed)"
        if path in changed:
            return "changed in study"
        if path in man and man[path] == d:
            return "CHANGED (third-party file differs from its pin)"
        return "CHANGED"
    if path.startswith("logs/"):
        return "not released"
    if path in man:
        return "MISSING" if need_data else "fetch"
    if path.startswith(("data/machine/", "data/machine2/")):
        return "MISSING" if need_data else "attachment"
    return "MISSING"


def check_files(paths, need_data=False):
    """Status of each path, for the replay tool: {path: status}."""
    P = pins()
    red, changed = redactions()
    man = manifest()
    return {p: status(p, P.get(p, set()), red, changed, man, need_data) for p in paths}


def main():
    need_data = "--data" in sys.argv
    P = pins()
    red, changed = redactions()
    man = manifest()
    counts, errors = {}, []
    rows = []
    for path in sorted(P):
        s = status(path, P[path], red, changed, man, need_data)
        counts[s] = counts.get(s, 0) + 1
        rows.append((s, path))
        if s.startswith(("CHANGED", "MISSING")):
            errors.append((s, path))
    # SHA256SUMS of the repository itself
    sums_bad = []
    n_sums = 0
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        d, rel = line.split("  ", 1)
        n_sums += 1
        if not (ROOT / rel).exists() or sha(ROOT / rel) != d:
            sums_bad.append(rel)
    if "--list" in sys.argv:
        for s, path in rows:
            print(f"{s:28s} {path}")
    print(f"pinned files: {len(P)}")
    for s in sorted(counts):
        print(f"  {s:28s} {counts[s]}")
    print(f"SHA256SUMS: {n_sums - len(sums_bad)} of {n_sums} files match")
    for s, path in errors:
        print(f"ERROR {s}: {path}")
    for rel in sums_bad:
        print(f"ERROR SHA256SUMS: {rel}")
    sys.exit(1 if errors or sums_bad else 0)


if __name__ == "__main__":
    main()
