"""Machine synapses with joined pieces: settings for one animal. No couples, no dispersion, nothing about left and right.

Chooses the threshold, the joining rule (d, g) and the minimum size of a joined synapse on the first
half of the animal's sections by one number: the harmonic mean of the share of hand marks touched by
exactly one machine synapse and the share of machine synapses in named cells that touch exactly one
hand mark. Then chooses the partner rule as Amendment 1 does, and measures the errors on the second half.

  python -I code/x_calibrate_units.py dataset3      writes results/machine2/units_dataset3.json
"""
import json
import pathlib
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5x import animals as AN  # noqa: E402
from c5x import units as U  # noqa: E402
from c5x import vol as V  # noqa: E402

ROOT = V.ROOT
GATES = {"mean_purity_of_a_cell_name": 0.95, "share_of_hand_marks_found": 0.30, "share_of_machine_synapses_on_a_mark": 0.50,
         "share_of_machine_partners_in_the_table": 0.80}


def calibration(name):
    f = ROOT / ("results/machine/calibration.json" if name == "dataset6" else f"results/machine2/calibration_{name}.json")
    return json.loads(f.read_text())


def main():
    name = sys.argv[1]
    dest = ROOT / f"results/machine2/units_{name}.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    an = V.Animal(name)
    a = an.a
    HALF, SIZES = a["half"], a["sizes"]
    JOINS = [(0, 0)] + [(d, g) for d in a["ks"] for g in (1, 2)]
    cal0 = calibration(name)                                   # names come from the first calibration (hand marks only)
    names = {int(s): n for s, n in cal0["names"].items()}
    neurons = set(D._info(set(names.values())).keys())
    records = an.records()

    hx, hy, hz, hv, hseg = an.sparse_voxels("lab", lambda q: q > 0)
    oh, sh_, eh = V.group_slices(hv)
    hand = {int(hv[oh[s]]): {"n": int(e - s), "z_mid": float(hz[oh[s:e]].mean())} for s, e in zip(sh_, eh)}
    look = V.HandLookup(hx, hy, hz, hv, a["bin"])
    halves = (("first_half", lambda zz: zz < HALF), ("second_half", lambda zz: zz >= HALF))

    grid, keep = {}, {}
    for thr in AN.THRESHOLDS:
        p = U.pieces(an, thr)
        for d, g in JOINS:
            unit = U.join(an, p, d, g)
            us = U.units(p, unit, min(SIZES))
            rows = []
            for sel in us:
                rows.append({"n": len(sel), "cell": V.mode_nonzero(p["seg"][sel]), "z_mid": float(p["z"][sel].mean()),
                             "marks": look.touched(p["x"][sel], p["y"][sel], p["z"][sel])})
            for size in SIZES:
                gsel = [o for o in rows if o["n"] >= size]
                res = {}
                for part, test in halves:
                    per_mark = Counter()
                    for o in gsel:
                        if test(o["z_mid"]):
                            per_mark.update(o["marks"])
                    hp = [k for k, v in hand.items() if test(v["z_mid"]) and v["n"] >= a["floor"]]
                    gp = [o for o in gsel if test(o["z_mid"]) and o["cell"] in names]
                    r_any = sum(1 for k in hp if per_mark.get(k, 0) >= 1) / max(len(hp), 1)
                    r_one = sum(1 for k in hp if per_mark.get(k, 0) == 1) / max(len(hp), 1)
                    p_any = sum(1 for o in gp if len(o["marks"]) >= 1) / max(len(gp), 1)
                    p_one = sum(1 for o in gp if len(o["marks"]) == 1) / max(len(gp), 1)
                    found = [per_mark[k] for k in hp if per_mark.get(k, 0) >= 1]
                    res[part] = {"hand_marks": len(hp), "machine_synapses_in_named_cells": len(gp),
                                 "share_of_hand_marks_found": r_any, "share_of_hand_marks_touched_by_exactly_one": r_one,
                                 "share_of_machine_synapses_on_a_mark": p_any, "share_of_machine_synapses_on_exactly_one_mark": p_one,
                                 "machine_synapses_per_found_hand_mark": float(np.mean(found)) if found else None,
                                 "one_to_one_agreement": 2 * r_one * p_one / max(r_one + p_one, 1e-9)}
                grid[f"threshold_{thr}_d_{d}_g_{g}_size_{size}"] = res
            keep[(thr, d, g)] = None
    best = max(grid, key=lambda q: grid[q]["first_half"]["one_to_one_agreement"])
    bits = best.split("_")
    thr, d, g, size = float(bits[1]), int(bits[3]), int(bits[5]), int(bits[7])
    out = {"label": "Machine synapses with joined pieces. Settings chosen by one-to-one agreement with hand marks. No couples, no dispersion",
           "animal": name, "settings_tried": grid,
           "settings_chosen": {"threshold": thr, "d": d, "g": g, "minimum_size": size, "on_first_half": grid[best]["first_half"], "on_second_half": grid[best]["second_half"]},
           "amendment_1_units_at_their_chosen_setting": grid.get(f"threshold_{cal0['detector_settings_chosen']['threshold']}_d_0_g_0_size_{cal0['detector_settings_chosen']['minimum_size']}")}

    # partner rule, as in Amendment 1, on machine synapses that touch exactly one hand mark of the table
    p = U.pieces(an, thr)
    us = U.units(p, U.join(an, p, d, g), size)
    cal = []
    for sel in us:
        cell = V.mode_nonzero(p["seg"][sel])
        marks = look.touched(p["x"][sel], p["y"][sel], p["z"][sel])
        if cell in names and len(marks) == 1 and next(iter(marks)) in records:
            cal.append({"sel": sel, "pre": cell, "mark": next(iter(marks)), "z_mid": float(p["z"][sel].mean())})
    shares = {k: [an.shell_shares(p["x"][o["sel"]], p["y"][o["sel"]], p["z"][o["sel"]], o["pre"], k) for o in cal] for k in a["ks"]}
    pr = {}
    for k in a["ks"]:
        for f in AN.FS:
            res = {}
            for part, test in halves:
                tp = fp = fn = 0
                for o, sh in zip(cal, shares[k]):
                    if not test(o["z_mid"]):
                        continue
                    truth = {q for q in records[o["mark"]]["post"] if q in neurons}
                    got = {names[s] for s, v in sh.items() if v >= f and s in names and names[s] in neurons}
                    got.discard(names[o["pre"]])
                    tp += len(got & truth); fp += len(got - truth); fn += len(truth - got)
                p_, r_ = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
                res[part] = {"share_of_machine_partners_in_the_table": p_, "share_of_table_partners_found": r_, "agreement": 2 * p_ * r_ / max(p_ + r_, 1e-9), "partners_given": tp + fp}
            pr[f"k_{k}_f_{f}"] = res
    bestp = max(pr, key=lambda q: pr[q]["first_half"]["agreement"])
    out["partner_rules_tried"] = pr
    out["partner_rule_chosen"] = {"k": int(bestp.split("_")[1]), "f": float(bestp.split("_")[3]), "on_first_half": pr[bestp]["first_half"],
                                  "on_second_half": pr[bestp]["second_half"], "machine_synapses_used_to_choose": len(cal)}
    sec = grid[best]["second_half"]
    out["detector_errors_for_the_benchmark"] = {"share_found": sec["share_of_hand_marks_found"],
                                                "false_per_true_found": (1 - sec["share_of_machine_synapses_on_a_mark"]) / max(sec["share_of_machine_synapses_on_a_mark"], 1e-9),
                                                "measured_on": "second half of the sections, which played no part in choosing the settings"}
    seen = {"mean_purity_of_a_cell_name": cal0["hand_marks"]["mean_purity_of_a_cell_name"],
            "share_of_hand_marks_found": sec["share_of_hand_marks_found"],
            "share_of_machine_synapses_on_a_mark": sec["share_of_machine_synapses_on_a_mark"],
            "share_of_machine_partners_in_the_table": pr[bestp]["second_half"]["share_of_machine_partners_in_the_table"]}
    out["gates"] = {q: {"needs_at_least": GATES[q], "value": seen[q], "passes": bool(seen[q] >= GATES[q])} for q in GATES}
    out["usable"] = bool(all(v["passes"] for v in out["gates"].values()))
    out["seconds"] = round(time.time() - t0, 1)
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps({q: out[q] for q in ("animal", "settings_chosen", "amendment_1_units_at_their_chosen_setting", "partner_rule_chosen", "detector_errors_for_the_benchmark", "gates", "usable", "seconds")}, indent=1))
    print({q: round(v["first_half"]["one_to_one_agreement"], 3) for q, v in grid.items()})


if __name__ == "__main__":
    main()
