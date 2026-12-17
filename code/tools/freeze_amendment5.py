"""Record the freeze of Amendment 5: digests of the plan in force, its drafts and reviews, the note, the measuring,
naming, gate and test code (with every kept draft), the measured contact of the five test animals and Dataset 6,
the gates, every rehearsal output (versions 1, 2 and 3), the logs of those runs, and every raw file the test reads
(the authors' count and record tables, their contact tables, the neuron list, the calibration names).
Run once, by the hub, before code/c_test.py.

It refuses to run if
  - frozen_amendment5.json or results/contact2/test.json already exists,
  - AMENDMENT-5.md is not byte-identical to AMENDMENT-5-final.md (the hub copies the final text to that name first),
  - any pattern below matches no file, or any input that code/c_test.py needs in the record is missing.

  python3 -I code/tools/freeze_amendment5.py
"""
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
RECORD = ROOT / "frozen_amendment5.json"
TEST_OUT = ROOT / "results/contact2/test.json"
PATTERNS = [
    # the plan, its drafts, its reviews, the note and the protocol
    "AMENDMENT-5.md", "AMENDMENT-5-final.md", "AMENDMENT-5-draft2.md", "REVIEW-amendment-5.md", "REVIEW-amendment-3.md",
    "NOTE-own-contact-measure.md", "PROTOCOL.md", "requirements.txt",
    # code: measuring, names, loading, gates, test, kept drafts, the freeze check rehearsal, shared packages
    "code/cm_*.py", "code/c_gates.py", "code/c_gates_draft*.py", "code/c_test.py", "code/c_test_draft*.py",
    "code/c_check_freeze_logic.py", "code/c5/*.py", "code/c5x/*.py", "code/tools/freeze_amendment5.py",
    # the note's exploratory scripts and outputs
    "code/contact_measure_*.py", "results/exploratory/contact_measure/*",
    # measured contact, gates and rehearsals (versions 1, 2 and 3), Dataset 6 through the code
    "results/contact2/measure_dataset*.npz", "results/contact2/measure_dataset*.json", "results/contact2/gates.json",
    "results/contact2/rehearsal_*.json", "results/contact2/dataset6_through_c_test.json",
    "results/contact2/v2/*.json", "results/contact2/v3/*.json",
    # logs of those runs
    "logs/contact_measure.log", "logs/cm_measure_*.log", "logs/c_gates*.log", "logs/c_test_*.log", "logs/c_check_freeze_logic*.log",
    # raw inputs the test reads: counts and records, neuron list, contact tables, calibration names
    "data/raw/witvliet2021/synapse_list.csv", "data/raw/witvliet2021/_neurons.csv",
    "data/raw/witvliet2021-github/Dataset6_synapses.json", "data/raw/witvliet2021-github-others/Dataset*_synapses.json",
    "data/raw/witvliet2021-contact/Dataset*_adjacency.csv",
    "results/machine/calibration.json", "results/machine2/calibration_dataset*.json",
]
# Inputs that code/c_test.py opens in the real run, or checks are in the record.
MUST = ["results/contact2/v3/gates.json", "results/contact2/v3/rehearsal_proportional.json", "code/c_test.py", "code/cm_load.py",
        "code/cm_names.py", "code/c_gates.py", "code/c5/datasets.py", "code/c5/worm.py", "code/c5x/animals.py",
        "data/raw/witvliet2021/synapse_list.csv", "data/raw/witvliet2021/_neurons.csv"] + \
    [f"results/contact2/measure_dataset{k}.{e}" for k in (2, 3, 4, 5, 8) for e in ("npz", "json")] + \
    [f"data/raw/witvliet2021-github-others/Dataset{k}_synapses.json" for k in (2, 3, 4, 5, 8)] + \
    [f"data/raw/witvliet2021-contact/Dataset{k}_adjacency.csv" for k in (2, 3, 4, 5, 8)] + \
    [f"results/machine2/calibration_dataset{k}.json" for k in (2, 3, 4, 5, 8)]


def collect():
    files, empty = {}, []
    for pat in PATTERNS:
        hits = [p for p in sorted(ROOT.glob(pat)) if p.is_file()]
        if not hits:
            empty.append(pat)
        for p in hits:
            files[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return files, empty


def problems(files, empty):
    out = []
    if RECORD.exists():
        out.append(f"{RECORD.name} already exists")
    if TEST_OUT.exists():
        out.append("results/contact2/test.json already exists")
    a, f = ROOT / "AMENDMENT-5.md", ROOT / "AMENDMENT-5-final.md"
    if not a.exists() or not f.exists() or a.read_bytes() != f.read_bytes():
        out.append("AMENDMENT-5.md is not byte-identical to AMENDMENT-5-final.md")
    if empty:
        out.append("patterns with no file: " + ", ".join(empty))
    miss = [m for m in MUST if m not in files]
    if miss:
        out.append("inputs of the test missing from the record: " + ", ".join(miss))
    return out


def main():
    files, empty = collect()
    bad = problems(files, empty)
    if bad:
        sys.exit("not frozen: " + " | ".join(bad))
    stamp = time.strftime("%Y-%m-%d %H:%M:%S %z")
    RECORD.write_text(json.dumps({"frozen_at": stamp, "files": files}, indent=1))
    print("Amendment 5 frozen at", stamp, "|", len(files), "files")


if __name__ == "__main__":
    main()
