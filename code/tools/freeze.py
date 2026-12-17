"""Record the freeze: SHA-256 digests of the protocol, the code, the raw data and the outputs made before it.

  python3 -I code/tools/freeze.py

Writes frozen_digests.json (read by code/run_stage.py) and prints a table for FROZEN.md.
Refuses to run if frozen_digests.json exists.
"""
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATTERNS = ["PROTOCOL.md", "requirements.txt", "code/c5/*.py", "code/run_stage.py", "code/gates.py", "code/structure_gate.py",
            "code/dry_run.py", "code/simulate_controls.py", "code/discovery_core.py", "code/explore_core.py", "data/raw/*/*", "data/raw/*/*/*",
            "results/simulated_controls.json", "results/gates.json", "results/structure_gate.json", "results/dry_run.json",
            "results/discovery_core.json", "results/explore_core.json", "REVIEW-before-freeze.md", "REVIEW-answers.md", "NOVELTY.md"]


def main():
    dest = ROOT / "frozen_digests.json"
    if dest.exists():
        sys.exit("already frozen")
    files = {}
    for pat in PATTERNS:
        for p in sorted(ROOT.glob(pat)):
            if p.is_file():
                files[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps({"frozen_at": stamp, "files": files}, indent=1))
    print("frozen at", stamp, "|", len(files), "files")
    for p, d in files.items():
        print(f"| `{p}` | `{d[:16]}…{d[-4:]}` |")


if __name__ == "__main__":
    main()
