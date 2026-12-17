"""Reviewer simulations of the Amendment 3 procedure, using the frozen-to-be functions of code/k_test.py.

The five test animals supply only their couple structure (totals n, summed contact area, newborn flag, presynaptic
class, animal), exactly as the author's dry runs do. Their real split x and real contact share c are discarded
before anything is computed: load() is called in 'equal' dry mode (x replaced by a coin flip) and then both x and c
are overwritten with synthetic values. No real count-versus-contact statistic is computed.

  .venv/bin/python -I -B sim_k2.py SCENARIO REPS
"""
import sys, pathlib, json, time
sys.dont_write_bytecode = True
STUDY = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDY / "code"))
SCEN, REPS = sys.argv[1], int(sys.argv[2])
sys.argv = [sys.argv[0]]
import numpy as np, pandas as pd
import k_test as K
from c5 import datasets as D

K.N_BOOT = 1000          # halves run time; intervals barely move
rng0 = np.random.default_rng(7)
core = D.newborn_core(1)
K.DRY = "equal"
frames = []
for a in K.TEST:
    t, _ = K.load(a, core, rng0)
    frames.append(t[["animal", "cluster", "core", "n", "area"]].copy())
base = pd.concat(frames, ignore_index=True)
K.DRY = None

# scenario: (beta_newborn, beta_other, true_sd_newborn, true_sd_other, err_sd_newborn, err_sd_other, offset_newborn, offset_other, formation)
S = {
    # same rule b=1, equal error in c, newborn true imbalance narrower (DS6-like observed spreads 0.10 and 0.15)
    "A_diff_atten_b1":   (1.0, 1.0, 0.05, 0.13, 0.085, 0.085, 0, 0, False),
    # same rule b=0.5, no error at all, different true spreads: pure distribution differences
    "B_noerr_b05":       (0.5, 0.5, 0.08, 0.15, 0.0, 0.0, 0, 0, False),
    # same rule b=1, equal reliability (true and error spreads equal) -> K2 false-positive rate
    "C_equal_rel_b1":    (1.0, 1.0, 0.10, 0.10, 0.05, 0.05, 0, 0, False),
    # same rule b=1, no error, contact share offset from 1/2 by 0.04 in the newborn only
    "D_offset_b1":       (1.0, 1.0, 0.10, 0.15, 0.0, 0.0, 0.04, 0.0, False),
    # set number in BOTH groups (b=0), but in the other connections a side forms at all with probability rising
    # with its contact (Witvliet's formation finding); number given formation is the same on both sides
    "E_formation_b0":    (0.0, 0.0, 0.08, 0.15, 0.0, 0.0, 0, 0, True),
}
bn, bo, sn, so, en, eo, on, oo, form = S[SCEN]
res = []
t0 = time.time()
for r in range(REPS):
    rng = np.random.default_rng([11, r])
    t = base.copy()
    g = t["core"].values
    true = 0.5 + np.where(g, on, oo) + rng.normal(0, 1, len(t)) * np.where(g, sn, so)
    true = np.clip(true, 0.03, 0.97)
    obs = np.clip(true + rng.normal(0, 1, len(t)) * np.where(g, en, eo), 0.03, 0.97)
    beta = np.where(g, bn, bo)
    p = 0.5 + beta * (true - 0.5)
    n = t["n"].values.astype(int)
    x = rng.binomial(n, p)
    if form:
        # other couples: with prob 0.25 the connection exists on one side only, that side chosen with prob = true share
        one = (~g) & (rng.random(len(t)) < 0.25)
        left = rng.random(len(t)) < true
        x = np.where(one, np.where(left, n, 0), x)
    t["x"], t["y"] = x, n - x
    t["c"] = obs
    t["a1"], t["a2"] = obs * t["area"], (1 - obs) * t["area"]
    t["u"] = np.abs(t["c"] - 0.5) + 0.5
    o = {"newborn_connections": K.stats(t[g], rng), "other_connections": K.stats(t[~g], rng)}
    ma, mb = K.match(t, rng)
    o["matched"] = K.contrast(ma, mb, rng)
    rd = K.reading(o)
    both = t[(t["x"] >= 1) & (t["y"] >= 1)]
    res.append({"b_newborn": o["newborn_connections"]["slope_b"], "b_newborn_hi": o["newborn_connections"]["slope_interval"][1],
                "b_other": o["other_connections"]["slope_b"], "b_other_lo": o["other_connections"]["slope_interval"][0],
                "diff": o["matched"]["difference_other_minus_newborn"], "diff_lo": o["matched"]["interval"][0], "diff_hi": o["matched"]["interval"][1],
                "pairs": o["matched"]["pairs"],
                "b_newborn_both_sides": K.stats(both[both["core"].values], rng)["slope_b"],
                "b_other_both_sides": K.stats(both[~both["core"].values], rng)["slope_b"],
                "control": rd["control_passes"], "K1": rd["K1_newborn_slope_below_one_half"], "K2": rd["K2_matched_others_follow_contact_more"],
                "reading": rd["reading"][:40]})
df = pd.DataFrame(res)
summary = {"scenario": SCEN, "params": dict(zip(["beta_newborn", "beta_other", "true_sd_newborn", "true_sd_other", "err_sd_newborn", "err_sd_other", "offset_newborn", "offset_other", "formation"], S[SCEN])),
           "reps": REPS, "means": {k: round(float(df[k].mean()), 3) for k in ["b_newborn", "b_newborn_hi", "b_other", "b_other_lo", "diff", "diff_lo", "diff_hi", "pairs", "b_newborn_both_sides", "b_other_both_sides"]},
           "rate_control": float(df["control"].mean()), "rate_K1": float(df["K1"].mean()), "rate_K2": float(df["K2"].mean()),
           "readings": df["reading"].value_counts().to_dict(), "seconds": round(time.time() - t0, 1)}
print(json.dumps(summary, indent=1))
(pathlib.Path(__file__).parent / f"sim_{SCEN}.json").write_text(json.dumps(summary, indent=1))
