#!/usr/bin/env python3
"""Download the third-party inputs listed in data/MANIFEST-sources.tsv and check each digest.

  python code/fetch_data.py                   fetch every file that is missing (about 135 MB)
  python code/fetch_data.py --only witvliet   only rows whose source or path contains the word
  python code/fetch_data.py --check           fetch nothing, report which files are present and correct
  python code/fetch_data.py --from-dir DIR    copy from a local folder laid out like this repository instead
                                              of downloading (digests are still checked)

Files go to the path given in the manifest, relative to the top of the repository. A file that is already
present with the right digest is left alone. A download whose digest differs is not kept, and the script
ends with an error listing it. The requests carry a generic user agent and nothing else.

Two kinds of source are not versioned. The per-synapse records of the Platynereis larva come from the
authors' live CATMAID server, and the dauer's tables from an object store. If such a file has changed since
29 and 30 November 2026, its digest will not match, and the tests that read it cannot be checked against the
published outputs.
"""
import csv
import hashlib
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/MANIFEST-sources.tsv"
UA = {"User-Agent": "research-data-script/1.0"}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


def main():
    only, src_dir, check = arg("--only"), arg("--from-dir"), "--check" in sys.argv
    with open(MANIFEST) as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if only:
        rows = [r for r in rows if only in r["source"] or only in r["path"]]
    ok = got = 0
    bad, missing = [], []
    for r in rows:
        dest = ROOT / r["path"]
        if dest.exists() and sha(dest.read_bytes()) == r["sha256"]:
            ok += 1
            continue
        if check:
            missing.append(r["path"])
            continue
        if src_dir:
            p = Path(src_dir) / r["path"]
            data = p.read_bytes() if p.exists() else None
        else:
            try:
                with urllib.request.urlopen(urllib.request.Request(r["url"], headers=UA), timeout=300) as resp:
                    data = resp.read()
            except OSError as e:
                print("failed", r["path"], e)
                data = None
            time.sleep(0.3)
        if data is None:
            missing.append(r["path"])
            continue
        if sha(data) != r["sha256"]:
            bad.append(r["path"])
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        got += 1
    print(f"{len(rows)} files in the manifest: {ok} already present, {got} {'copied' if src_dir else 'downloaded'}, "
          f"{len(missing)} missing, {len(bad)} with a different digest")
    for p in missing:
        print("missing", p)
    for p in bad:
        print("DIGEST DIFFERS, not kept:", p)
    sys.exit(1 if bad or (missing and not check) else 0)


if __name__ == "__main__":
    main()
