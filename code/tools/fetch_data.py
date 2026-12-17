"""Fetch one public data file into its own folder and record size and digest.

  python3 -I code/tools/fetch_data.py data/raw/<source> <url> [<url> ...]

Appends to data/raw/MANIFEST.tsv. Never overwrites a file that is already there.
"""
import hashlib
import pathlib
import sys
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "research-data-script/1.0"}


def main():
    folder = pathlib.Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    manifest = folder.parent / "MANIFEST.tsv"
    for url in sys.argv[2:]:
        name = urllib.parse.unquote(url.rstrip("/").rsplit("/", 1)[-1])
        if name == "content":
            name = urllib.parse.unquote(url.rstrip("/").rsplit("/", 2)[-2])
        dest = folder / name
        if dest.exists():
            print("exists", dest)
            continue
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=300) as r:
            data = r.read()
        dest.write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        with manifest.open("a") as f:
            f.write("\t".join([time.strftime("%Y-%m-%d %H:%M"), str(dest), str(len(data)), digest, url]) + "\n")
        print(len(data), digest[:12], dest)
        time.sleep(0.5)


if __name__ == "__main__":
    main()
