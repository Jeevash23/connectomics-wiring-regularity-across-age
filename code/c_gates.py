"""Amendment 5. The three gates of each animal, on contact alone.

Counts are used only to decide which couples exist: the couples of the protocol (no shared cell, two or
more synapses), rule 1 (a synapse on both copies) and the newborn flag. No count enters any statistic below,
and no count imbalance is held next to a contact.

  Coverage   share of the newborn's couples passing rules 1 and 2 that also pass rules 3 and 4    >= 0.80
  Precision  Spearman-Brown reliability of c from odd against even sections, newborn primary couples  >= 0.90
             (Pearson correlation over couples with contact on both sides in both halves, unweighted)
  Names      share right in the hidden-name check                                                 >= 0.85

Datasets 2, 3, 4, 5 and 8 are the test animals. Dataset 6 is added as the development animal, for
comparison only. Writes results/contact2/v3/gates.json and refuses to overwrite it (version 3, 30 November,
after the review of draft 2: the hidden-name check now asks for 5 votes, code/cm_names.py. The draft 2
version of this script, which wrote results/contact2/gates.json, is kept as code/c_gates_draft2.py).
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cm_load as L  # noqa: E402
from c5 import datasets as D  # noqa: E402

COVERAGE, PRECISION, NAMES = 0.80, 0.90, 0.85


def gate_stats(t, info):
    """t: couple table (n, core, same_pair, all_named, contact columns) with a boolean column 'rule1'."""
    r = info["primary_reach_voxels"]
    a1, a2 = t[f"a1_r{r}_all"].values, t[f"a2_r{r}_all"].values
    rule3 = t["all_named"].values
    rule4 = (a1 > 0) & (a2 > 0)
    nb = t["core"].values
    base = nb & t["rule1"].values & ~t["same_pair"].values
    prim = base & rule3 & rule4
    o1, o2, e1, e2 = (t[f"{s}_r{r}_{h}"].values for s, h in (("a1", "odd"), ("a2", "odd"), ("a1", "even"), ("a2", "even")))
    both = prim & (o1 > 0) & (o2 > 0) & (e1 > 0) & (e2 > 0)
    co, ce = o1[both] / (o1[both] + o2[both]), e1[both] / (e1[both] + e2[both])
    rr = float(np.corrcoef(co, ce)[0, 1]) if both.sum() >= 3 else float("nan")
    rel = 2 * rr / (1 + rr)
    c = a1[prim] / (a1[prim] + a2[prim])
    out = {"newborn_couples_rules_1_and_2": int(base.sum()), "of_which_pass_rules_3_and_4": int(prim.sum()),
           "of_which_fail_rule_3_unnamed_cell": int((base & ~rule3).sum()), "of_which_fail_rule_4_no_contact_on_a_side": int((base & rule3 & ~rule4).sum()),
           "coverage": float(prim.sum() / base.sum()) if base.sum() else float("nan"),
           "couples_with_both_halves": int(both.sum()), "odd_even_correlation": rr, "reliability": rel,
           "sd_of_c": float(np.std(c)) if len(c) else float("nan"),
           "error_sd_of_c": float(np.std(c) * np.sqrt(max(1 - rel, 0))) if len(c) and np.isfinite(rel) else float("nan"),
           "names_hidden_check_right": info["names"]["check_on_named_cells"]["share_right_under_the_rule"],
           "names_cells_checked": info["names"]["check_on_named_cells"]["cells_checked"]}
    out["pass"] = {"coverage": bool(out["coverage"] >= COVERAGE), "precision": bool(rel >= PRECISION),
                   "names": bool(out["names_hidden_check_right"] >= NAMES)}
    out["passes_all"] = bool(all(out["pass"].values()))
    # descriptive, contact only: the other groups' coverage
    ot = ~nb & t["rule1"].values & ~t["same_pair"].values
    out["other_couples_rules_1_and_2"] = int(ot.sum())
    out["other_coverage"] = float((ot & rule3 & rule4).sum() / ot.sum()) if ot.sum() else float("nan")
    return out


def main():
    dest = L.C2 / "v3" / "gates.json"
    if dest.exists():
        sys.exit(f"{dest} exists. It is not written again")
    t0 = time.time()
    core = D.newborn_core(1)
    res = {"label": "Amendment 5. Gates on contact alone. Counts decide only which couples exist.",
           "thresholds": {"coverage": COVERAGE, "precision": PRECISION, "names": NAMES}, "animals": {}}
    dest.parent.mkdir(parents=True, exist_ok=True)
    for animal in L.TEST + [L.DEV]:
        t, info = L.couples(animal, core, drop_split=False)
        t["rule1"] = (t["x"] >= 1) & (t["y"] >= 1)
        t = t.drop(columns=["x", "y"])          # nothing below sees a split
        g = gate_stats(t, info)
        meta, _ = L.measure(animal)
        g["measure"] = {"voxel_nm": info["voxel_nm"], "section_nm": info["section_nm"], "reach_nm": info["reach_nm"], "reach_voxels": info["reach_voxels"],
                        "sections": len(meta["sections"]), "empty_sections": int(sum(1 for v in meta["sections"].values() if v["nonzero_voxels"] == 0)),
                        "marks": len(meta["marks"]), "seconds_to_measure": meta["seconds"]}
        gh = np.sum([v["gap_hist"] for v in meta["sections"].values() if "gap_hist" in v], axis=0)
        cum = np.cumsum(gh) / gh.sum()
        g["measure"]["gap_median_nm"] = float(np.searchsorted(cum, 0.5) * info["voxel_nm"])
        g["measure"]["share_of_gaps_bridged_by_primary_reach"] = float(cum[min(2 * info["primary_reach_voxels"], len(cum) - 1)])
        g["names"] = info["names"]
        g["role"] = "development animal, for comparison only" if animal == L.DEV else "test animal"
        res["animals"][animal] = g
        print(animal, "coverage", round(g["coverage"], 3), "reliability", round(g["reliability"], 3), "names", g["names_hidden_check_right"], "pass", g["passes_all"], flush=True)
    res["passing_test_animals"] = [a for a in L.TEST if res["animals"][a]["passes_all"]]
    res["pooled_test_possible"] = len(res["passing_test_animals"]) >= 3
    res["seconds"] = round(time.time() - t0, 1)
    res["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(res, indent=1))
    print("wrote", dest)


if __name__ == "__main__":
    main()
