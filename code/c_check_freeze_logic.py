"""Amendment 5, rehearsal of the parts of c_test.py that only the real run uses, without running the test.

1. check_freeze() on a scratch copy: a record of two scratch files passes, a changed file and a missing
   file are both refused, a missing record is refused. The real record frozen_amendment5.json is not made.
2. c_test.py with no flag, as it stands now: it must stop at once because the plan is not frozen.

  .venv/bin/python -I code/c_check_freeze_logic.py SCRATCH_DIR
"""
import hashlib
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import c_test as T  # noqa: E402


def expect_exit(fn, *a):
    try:
        fn(*a)
    except SystemExit as e:
        return str(e)
    return None


def main():
    d = pathlib.Path(sys.argv[1])
    d.mkdir(parents=True, exist_ok=True)
    (d / "a.txt").write_text("one")
    (d / "b.txt").write_text("two")
    rec = d / "frozen_test.json"
    rec.write_text(json.dumps({"files": {p: hashlib.sha256((d / p).read_bytes()).hexdigest() for p in ("a.txt", "b.txt")}}))
    res = {"passes_when_unchanged": expect_exit(T.check_freeze, rec, d) is None}
    (d / "b.txt").write_text("changed")
    res["refuses_a_changed_file"] = "changed" in (expect_exit(T.check_freeze, rec, d) or "")
    (d / "b.txt").unlink()
    res["refuses_a_missing_file"] = "changed" in (expect_exit(T.check_freeze, rec, d) or "")
    res["refuses_a_missing_record"] = "not frozen" in (expect_exit(T.check_freeze, d / "nothing.json", d) or "")
    root = pathlib.Path(__file__).resolve().parents[1]
    assert not (root / "frozen_amendment5.json").exists(), "the real freeze record exists; this check must not run"
    p = subprocess.run([sys.executable, "-I", "-B", str(root / "code/c_test.py")], cwd=root, capture_output=True, text=True, timeout=120)
    res["real_mode_refuses_without_freeze"] = (p.returncode != 0) and ("not frozen" in p.stderr)
    res["real_mode_message"] = p.stderr.strip()[-200:]
    res["test_json_absent"] = not (root / "results/contact2/test.json").exists()
    print(json.dumps(res, indent=1))
    if not all(v for k, v in res.items() if k != "real_mode_message"):
        sys.exit("a check failed")


if __name__ == "__main__":
    main()
