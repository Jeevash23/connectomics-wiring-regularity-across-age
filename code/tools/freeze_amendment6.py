"""Record the freeze of Amendment 6 (the Platynereis larva): digests of the plan in force, both reviews and the
reviewer's scripts, the protocol, the loader, the gate and test code, the measure, every input file the test
reads (the three annotation files, Supplementary File 1, the data manifests, the record manifest and every
per-synapse record), the gates output the test requires, and all gate and rehearsal outputs of drafts 1, 2 and
the final version. Run by the hub after it has copied AMENDMENT-6-final.md to AMENDMENT-6.md, and before
code/p_test.py.

  python3 -I code/tools/freeze_amendment6.py

Exits without writing if the record exists, if AMENDMENT-6.md is not the final text, or if an input the test
needs is missing.
"""
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCOUT = "data/raw/_scout-2026-11-30"
PATTERNS = [
    # the plan, its drafts, the reviews and the reviewer's scripts
    "AMENDMENT-6.md", "AMENDMENT-6-final.md", "AMENDMENT-6-draft2.md", "SCOUT-other-animals.md",
    "REVIEW-amendment-6.md", "REVIEW-amendment-6-second-pass.md", "reviews/amendment-6/*", "reviews/amendment-6/pass2/*",
    "PROTOCOL.md",
    # code the test runs or that made its inputs, and the earlier drafts as the record
    "code/p5/*.py", "code/p_gates.py", "code/p_test.py", "code/p_gates_draft*.py", "code/p_test_draft*.py",
    "code/c5/*.py", "code/tools/freeze_amendment6.py",
    # inputs the loader reads, and the manifests that pin them
    f"{SCOUT}/platynereis-annotations/full_connectome_graph.gexf",
    f"{SCOUT}/platynereis-annotations/with_soma_all_annot.txt",
    f"{SCOUT}/platynereis-annotations/neuronal_celltypes_table.csv",
    "data/raw/platynereis-veraszto2024/Supplementary_File1.csv",
    f"{SCOUT}/MANIFEST.tsv", "data/raw/MANIFEST.tsv",
    f"{SCOUT}/platynereis-catmaid-connectors/MANIFEST-catmaid.tsv",
    f"{SCOUT}/platynereis-catmaid-connectors/skeleton_*.json",
    # gates the test requires, and every gate and rehearsal output of drafts 1, 2 and the final version
    "results/platynereis/v3/*", "results/platynereis/v2/*", "results/platynereis/*.json",
]
MODES = ["coin", "d06", "d075", "typing_presence", "typing_counts", "lopsided_null", "lopsided_d062"]
REQUIRED = (["results/platynereis/v3/gates.json"]
            + [f"results/platynereis/v3/rehearsal_{m}.json" for m in MODES]
            + [f"results/platynereis/v3/rehearsal_{m}_full_output_seed0.json" for m in MODES])


def main():
    dest = ROOT / "frozen_amendment6.json"
    if dest.exists():
        sys.exit("already frozen")
    if (ROOT / "results/platynereis/test.json").exists():
        sys.exit("results/platynereis/test.json exists. The test has run")
    a, f = ROOT / "AMENDMENT-6.md", ROOT / "AMENDMENT-6-final.md"
    if not a.exists() or not f.exists() or a.read_bytes() != f.read_bytes():
        sys.exit("AMENDMENT-6.md must be a copy of AMENDMENT-6-final.md before the freeze")
    missing = [p for p in REQUIRED if not (ROOT / p).is_file()]
    if missing:
        sys.exit("missing: " + ", ".join(missing))
    man = (ROOT / SCOUT / "platynereis-catmaid-connectors/MANIFEST-catmaid.tsv").read_text().splitlines()
    recs = sorted((ROOT / SCOUT / "platynereis-catmaid-connectors").glob("skeleton_*.json"))
    if len(man) != len(recs):
        sys.exit(f"{len(recs)} record files against {len(man)} manifest lines")
    files = {}
    for pat in PATTERNS:
        for p in sorted(ROOT.glob(pat)):
            if p.is_file():
                files[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps({"frozen_at": stamp, "files": files}, indent=1))
    print("Amendment 6 frozen at", stamp, "|", len(files), "files,", len(recs), "of them per-synapse records")


if __name__ == "__main__":
    main()
