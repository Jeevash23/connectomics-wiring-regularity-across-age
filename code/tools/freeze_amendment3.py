"""Record the freeze of Amendment 3: digests of the amendment, its review, the test code, the contact tables,
the exploratory scripts and outputs, and the scrambled runs. Run before code/k_test.py.

  python3 -I code/tools/freeze_amendment3.py
"""
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATTERNS = ["AMENDMENT-3.md", "REVIEW-amendment-3.md", "REVIEW-amendment-3-answers.md", "PROTOCOL.md", "AMENDMENTS.md", "AMENDMENT-2.md", "AMENDMENT-2-NOTE-1.md",
            "frozen_amendment1.json", "frozen_amendment2_run1.json", "frozen_amendment2.json",
            "code/k_test.py", "code/k_sim.py", "code/c5/*.py", "code/explore_contact_dataset6*.py", "results/exploratory/*.json",
            "results/contact/dry_run_*.json", "results/contact/sim*.json", "data/raw/witvliet2021-contact/*", "data/raw/witvliet2021/*",
            "results/stage_A.json", "results/machine/test.json", "results/machine2/test.json"]


def main():
    sys.exit("Amendment 3 was withdrawn after its review on 29 November 2026. Nothing is to be frozen. See DECISIONS.md items 82 to 84.")
    dest = ROOT / "frozen_amendment3.json"
    if dest.exists():
        sys.exit("already frozen")
    files = {}
    for pat in PATTERNS:
        for p in sorted(ROOT.glob(pat)):
            if p.is_file():
                files[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps({"frozen_at": stamp, "files": files}, indent=1))
    print("Amendment 3 frozen at", stamp, "|", len(files), "files")


if __name__ == "__main__":
    main()
