"""Dry run of the test code before the freeze. It never computes a result on a real split of a test animal.

The whole of stage A is run with every split of every test table replaced by a coin-flip split of
the couple's total. Totals are structure. The scrambled splits carry no information about the real
ones. Every dispersion should be near 1, and no hypothesis should come out supported.

  python -I code/dry_run.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run_stage as R  # noqa: E402


def main():
    out = R.stage_a(dry=True)
    (R.ROOT / "results/dry_run.json").write_text(json.dumps(out, indent=1))
    for name, r in out["animals"].items():
        print(name, "core", r["core"]["n_couples"], round(r["core"].get("dispersion", float("nan")), 2), r["core"]["verdict"], "| new", r["new"]["n_couples"],
              round(r["new"].get("dispersion", float("nan")), 2), "| sides even", r["sides_evenly_complete"])
    for s, r in out["sources"].items():
        print(s, "core", r["core"]["n_couples"], round(r["core"]["dispersion"], 2), r["core"]["interval"], "H1", r["H1"], "H2", r["H2"])
    print("H1", out["H1"]["overall"], "| H2", out["H2"]["overall"])
    print("between:", {k: (v["core"]["n_couples"], round(v["core"].get("dispersion", float("nan")), 2)) for k, v in out["between_animals"].items()})


if __name__ == "__main__":
    main()
