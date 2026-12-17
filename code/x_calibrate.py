"""Machine scoring repeated on further animals, part 2: settings and names.

The same rules as code/machine_calibrate.py (Amendment 1, steps 4 to 7), for one animal at a time.
Chooses the detector threshold, the minimum size and the partner rule by agreement with the hand
marks on the first half of the sections, names the cells, and measures the detector's errors on the
second half. It makes no couples and computes no dispersion. Nothing here compares left with right.

  python -I code/x_calibrate.py dataset3            writes results/machine2/calibration_dataset3.json
  python -I code/x_calibrate.py dataset6 <file>     a check of this code against Amendment 1's output
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5x import animals as AN  # noqa: E402
from c5x import vol as V  # noqa: E402

ROOT = V.ROOT
GATES = {"mean_purity_of_a_cell_name": 0.95, "share_of_hand_marks_found": 0.30, "share_of_machine_synapses_on_a_mark": 0.50,
         "share_of_machine_partners_in_the_table": 0.80}


def main():
    name = sys.argv[1]
    dest = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / f"results/machine2/calibration_{name}.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    an = V.Animal(name)
    a = an.a
    HALF, SIZES, KS, FS, THRESHOLDS = a["half"], a["sizes"], a["ks"], AN.FS, AN.THRESHOLDS
    records = an.records()
    out = {"label": "Settings and names for the machine scoring. Agreement with hand marks only. No couples, no dispersion", "animal": name,
           "grid": {kk: a[kk] for kk in ("lab_nm", "sec_nm", "sizes", "ks", "floor", "bin", "half", "nx", "ny", "z0", "z1")}}

    hx, hy, hz, hv, hseg = an.sparse_voxels("lab", lambda q: q > 0)
    order_h, st_h, en_h = V.group_slices(hv)
    hand = {}
    for s, e in zip(st_h, en_h):
        m = order_h[s:e]
        hand[int(hv[m[0]])] = {"n": len(m), "seg": V.mode_nonzero(hseg[m]), "z_mid": float(hz[m].mean())}
    names, purity = V.cell_names({k: v["seg"] for k, v in hand.items()}, records)
    in_table = [k for k in hand if k in records]
    named_pre = [k for k in in_table if names.get(hand[k]["seg"]) == records[k]["pre"]]
    out["hand_marks"] = {"groups": len(hand), "in_the_authors_table": len(in_table), "records_in_the_table": len(records),
                         "share_whose_cell_gets_the_right_name": len(named_pre) / max(len(in_table), 1),
                         "cells_named": len(names), "distinct_names": len(set(names.values())),
                         "mean_purity_of_a_cell_name": float(np.mean(list(purity.values()))) if purity else 0.0}
    look = V.HandLookup(hx, hy, hz, hv, a["bin"])

    px, py, pz, pv, pseg = an.sparse_voxels("prob", lambda q: q >= 128)
    out["machine_voxels_at_0.5"] = int(len(pv))
    grid, store = {}, {}
    for thr in THRESHOLDS:
        m = pv >= int(round(thr * 255))
        x, y, z, sg = px[m], py[m], pz[m], pseg[m]
        comp = an.components(x, y, z)
        order, starts, ends = V.group_slices(comp)
        groups = []
        for s, e in zip(starts, ends):
            sel = order[s:e]
            if len(sel) < min(SIZES):
                continue
            groups.append({"sel": sel, "n": len(sel), "pre": V.mode_nonzero(sg[sel]), "z_mid": float(z[sel].mean()),
                           "marks": look.touched(x[sel], y[sel], z[sel])})
        store[thr] = (x, y, z, groups)
        for size in SIZES:
            g = [o for o in groups if o["n"] >= size]
            res = {}
            for part, test in (("first_half", lambda zz: zz < HALF), ("second_half", lambda zz: zz >= HALF)):
                gp = [o for o in g if test(o["z_mid"]) and o["pre"] in names]
                touched = set().union(*[o["marks"] for o in g if test(o["z_mid"])]) if g else set()
                hp = [k for k, v in hand.items() if test(v["z_mid"]) and v["n"] >= a["floor"]]
                rec = sum(1 for k in hp if k in touched) / max(len(hp), 1)
                prec = sum(1 for o in gp if o["marks"]) / max(len(gp), 1)
                res[part] = {"hand_marks": len(hp), "share_of_hand_marks_found": rec, "machine_synapses_in_named_cells": len(gp),
                             "share_of_machine_synapses_on_a_mark": prec, "agreement": 2 * rec * prec / max(rec + prec, 1e-9)}
            grid[f"threshold_{thr}_size_{size}"] = res
    best = max(grid, key=lambda q: grid[q]["first_half"]["agreement"])
    thr = float(best.split("_")[1]); size = int(best.split("_")[3])
    out["detector_settings_tried"] = grid
    out["detector_settings_chosen"] = {"threshold": thr, "minimum_size": size, "on_first_half": grid[best]["first_half"], "on_second_half": grid[best]["second_half"]}
    x, y, z, groups = store[thr]
    groups = [o for o in groups if o["n"] >= size]

    neuron_names = set(D._info(set(names.values())).keys())
    cal = [o for o in groups if len(o["marks"]) == 1 and next(iter(o["marks"])) in records and o["pre"] in names]
    cal.sort(key=lambda o: o["z_mid"])                      # in the order of the sections, so that each file is read once
    shares = {k: [an.shell_shares(x[o["sel"]], y[o["sel"]], z[o["sel"]], o["pre"], k) for o in cal] for k in KS}
    pr = {}
    for k in KS:
        for f in FS:
            res = {}
            for part, test in (("first_half", lambda zz: zz < HALF), ("second_half", lambda zz: zz >= HALF)):
                tp = fp = fn = 0
                for o, sh in zip(cal, shares[k]):
                    if not test(o["z_mid"]):
                        continue
                    truth = {p for p in records[next(iter(o["marks"]))]["post"] if p in neuron_names}
                    got = {names[s] for s, v in sh.items() if v >= f and s in names and names[s] in neuron_names}
                    got.discard(names[o["pre"]])
                    tp += len(got & truth); fp += len(got - truth); fn += len(truth - got)
                p_, r_ = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
                res[part] = {"share_of_machine_partners_in_the_table": p_, "share_of_table_partners_found": r_, "agreement": 2 * p_ * r_ / max(p_ + r_, 1e-9), "partners_given": tp + fp}
            pr[f"k_{k}_f_{f}"] = res
    bestp = max(pr, key=lambda q: pr[q]["first_half"]["agreement"])
    k = int(bestp.split("_")[1]); f = float(bestp.split("_")[3])
    out["partner_rules_tried"] = pr
    out["partner_rule_chosen"] = {"k": k, "f": f, "on_first_half": pr[bestp]["first_half"], "on_second_half": pr[bestp]["second_half"],
                                  "machine_synapses_used_to_choose": len(cal)}
    sec = grid[best]["second_half"]
    out["detector_errors_for_the_benchmark"] = {"share_found": sec["share_of_hand_marks_found"],
                                                "false_per_true_found": (1 - sec["share_of_machine_synapses_on_a_mark"]) / max(sec["share_of_machine_synapses_on_a_mark"], 1e-9),
                                                "measured_on": "second half of the sections, which played no part in choosing the settings"}
    seen = {"mean_purity_of_a_cell_name": out["hand_marks"]["mean_purity_of_a_cell_name"],
            "share_of_hand_marks_found": sec["share_of_hand_marks_found"],
            "share_of_machine_synapses_on_a_mark": sec["share_of_machine_synapses_on_a_mark"],
            "share_of_machine_partners_in_the_table": pr[bestp]["second_half"]["share_of_machine_partners_in_the_table"]}
    out["gates"] = {q: {"needs_at_least": GATES[q], "value": seen[q], "passes": bool(seen[q] >= GATES[q])} for q in GATES}
    out["usable"] = bool(all(v["passes"] for v in out["gates"].values()))
    out["names"] = {str(s): n for s, n in names.items()}
    out["seconds"] = round(time.time() - t0, 1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps({kk: out[kk] for kk in ("animal", "hand_marks", "machine_voxels_at_0.5", "detector_settings_chosen", "partner_rule_chosen", "detector_errors_for_the_benchmark", "gates", "usable", "seconds")}, indent=1))


if __name__ == "__main__":
    main()
