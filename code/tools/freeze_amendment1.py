"""Record the freeze of Amendment 1: digests of the amendment, the machine-scoring code, the detector's
output and the calibration output. Run after code/machine_calibrate.py and before code/machine_test.py.

  python3 -I code/tools/freeze_amendment1.py
"""
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATTERNS = ["AMENDMENTS.md", "PROTOCOL.md", "code/c5/*.py", "code/machine_detect.py", "code/modal_detect.py", "code/pilot_detector.py",
            "code/machine_calibrate.py", "code/machine_test.py", "data/machine/dataset6/z*.npz", "results/machine/calibration.json",
            "data/raw/witvliet2021-github/*", "data/raw/witvliet2021/*", "third_party/Cnapse/Cnapse/models/model206000.chkpt",
            "results/posthoc/pilot_detector.json", "results/machine/dry_run.json"]


def main():
    dest = ROOT / "frozen_amendment1.json"
    if dest.exists():
        sys.exit("already frozen")
    files = {}
    for pat in PATTERNS:
        for p in sorted(ROOT.glob(pat)):
            if p.is_file():
                files[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps({"frozen_at": stamp, "files": files}, indent=1))
    print("Amendment 1 frozen at", stamp, "|", len(files), "files")


if __name__ == "__main__":
    main()
