#!/usr/bin/env python3
"""Run one of the study's prospective tests again, in a copy of this repository, and compare the new output
with the published one.

  python code/tools/replay_test.py TEST [--workdir DIR]

  TEST          script                 freeze record                output                       inputs
  stageA        code/run_stage.py A    frozen_digests.json          results/stage_A.json         third-party tables (fetch)
  amendment5    code/c_test.py         frozen_amendment5.json       results/contact2/test.json   tables (fetch) and measured contact (included)
  amendment6    code/p_test.py         frozen_amendment6.json       results/platynereis/test.json  tables and per-synapse records (fetch)
  amendment1    code/machine_test.py   frozen_amendment1.json       results/machine/test.json    detector outputs (attachment), about an hour
  amendment2    code/x_test.py         frozen_amendment2.json       results/machine2/test.json   detector outputs (attachment), about 80 minutes

Each test script refuses to run unless every file in its freeze record has its frozen digest. In this
repository a few of those files are redacted copies (REDACTIONS.md) and the run transcripts under logs/ are
not released, so the scripts cannot pass that check as they stand. This tool copies the repository to a new
folder, replaces the script's own check by code/tools/verify_release.py (which accepts a file only if it
matches its pin, is a listed redaction, is a transcript left out, or is stated in REDACTIONS.md to
differ from a recorded digest), runs the unchanged test code there, and
compares the new output with the published one, leaving out the run time and the time stamp.
Nothing in this repository is written. The copy is kept for inspection.
"""
import importlib.util
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TESTS = {
    "stageA": ("code/run_stage.py", ["A"], "frozen_digests.json", "results/stage_A.json"),
    "amendment5": ("code/c_test.py", [], "frozen_amendment5.json", "results/contact2/test.json"),
    "amendment6": ("code/p_test.py", [], "frozen_amendment6.json", "results/platynereis/test.json"),
    "amendment1": ("code/machine_test.py", [], "frozen_amendment1.json", "results/machine/test.json"),
    "amendment2": ("code/x_test.py", [], "frozen_amendment2.json", "results/machine2/test.json"),
}
IGNORE = {"seconds", "run_at"}
ACCEPT = ("match", "redacted (listed)", "not released", "changed in study")


def diff(a, b, where=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if where == "" and k in IGNORE:
                continue
            if k not in a or k not in b:
                out.append(f"{where}/{k}: present on one side only")
            else:
                out += diff(a[k], b[k], f"{where}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{where}: lengths {len(a)} and {len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                out += diff(x, y, f"{where}[{i}]")
    elif a != b:
        out.append(f"{where}: {a!r} against {b!r}")
    return out


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in TESTS:
        sys.exit(__doc__)
    name = sys.argv[1]
    script, argv, record, output = TESTS[name]
    work = Path(sys.argv[sys.argv.index("--workdir") + 1]) if "--workdir" in sys.argv else Path(tempfile.mkdtemp(prefix=f"replay-{name}-"))
    copy = work / "repo"
    if copy.exists():
        sys.exit(f"{copy} exists. Give a new --workdir")
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__", ".git", "cache"))
    published = json.loads((copy / output).read_text())
    (copy / output).rename(copy / (output + ".published"))

    sys.path.insert(0, str(copy / "code" / "tools"))
    import verify_release as V  # the copy's own verifier, reading the copy

    want = json.loads((copy / record).read_text())["files"]

    def check_freeze(*args, **kwargs):
        st = V.check_files(list(want), need_data=True)
        bad = {p: s for p, s in st.items() if s not in ACCEPT}
        n = {s: sum(1 for v in st.values() if v == s) for s in set(st.values())}
        print(f"freeze record {record}: {len(want)} files, " + ", ".join(f"{k} {v}" for k, v in sorted(n.items())), flush=True)
        for p, s in sorted(st.items()):
            if s in ("redacted (listed)", "changed in study"):
                print(f"  accepted, {s}: {p} (see REDACTIONS.md)", flush=True)
        if bad:
            sys.exit("files that do not verify: " + ", ".join(f"{p} ({s})" for p, s in sorted(bad.items())))
        return want

    spec = importlib.util.spec_from_file_location(f"replay_{name}", copy / script)
    mod = importlib.util.module_from_spec(spec)
    sys.argv = [str(copy / script)] + argv
    spec.loader.exec_module(mod)
    mod.check_freeze = check_freeze
    mod.main()

    new = json.loads((copy / output).read_text())
    d = diff(published, new)
    print(f"published {output} against the new run in {copy}")
    if d:
        print(f"{len(d)} differences (run time and time stamp left out):")
        for line in d[:50]:
            print("  " + line)
        sys.exit(1)
    print("identical apart from the run time and the time stamp")


if __name__ == "__main__":
    main()
