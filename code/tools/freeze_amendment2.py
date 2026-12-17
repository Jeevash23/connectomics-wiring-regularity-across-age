"""Record the freeze of Amendment 2: digests of the amendment, the code, the detector's outputs for every
animal, every calibration output and the scrambled dry run. Run before code/x_test.py.

  python3 -I code/tools/freeze_amendment2.py
"""
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
# The second freeze (29 November, after the first run stopped with an error) adds the dated note, the record of
# the first freeze and the log of the stopped run. See AMENDMENT-2-NOTE-1.md.
PATTERNS = ["AMENDMENT-2-NOTE-1.md", "frozen_amendment2_run1.json", "logs/x_test_run1_stopped.log", "code/tools/check_note1_correction.py", "logs/check_note1_correction.log", "AMENDMENT-2.md", "AMENDMENTS.md", "PROTOCOL.md", "frozen_amendment1.json", "code/c5/*.py", "code/c5x/*.py",
            "code/x_detect_modal.py", "code/x_calibrate.py", "code/x_calibrate_units.py", "code/x_test.py", "code/x_pilot_check.py", "code/x_level_check.py", "results/machine2/level_check.json",
            "code/posthoc_found_marks.py", "code/dev_units_dataset6.py", "results/posthoc/found_marks_dataset6.json",
            "results/posthoc/dev_units_dataset6.json", "results/posthoc/joined_units_dataset6.json", "results/machine2/units_*.json",
            "data/machine2/dataset*/z*.npz", "data/machine/dataset6/z*.npz",
            "results/machine2/calibration_*.json", "results/machine/calibration.json", "results/machine2/dry_run.json",
            "results/machine2/pilot_blocks.json", "results/machine/test.json",
            "data/raw/witvliet2021-github/*", "data/raw/witvliet2021-github-others/*", "data/raw/witvliet2021/*",
            "third_party/Cnapse/Cnapse/models/model206000.chkpt"]


def main():
    dest = ROOT / "frozen_amendment2.json"
    if dest.exists():
        sys.exit("already frozen")
    files = {}
    for pat in PATTERNS:
        for p in sorted(ROOT.glob(pat)):
            if p.is_file():
                files[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps({"frozen_at": stamp, "files": files}, indent=1))
    print("Amendment 2 frozen at", stamp, "|", len(files), "files")


if __name__ == "__main__":
    main()
