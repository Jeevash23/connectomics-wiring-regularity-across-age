"""Exploratory, Dataset 6 only. The re-run of the lead under the error bounds of our measure.

For couples with a synapse on both copies, our primary measure (reach 5 voxels):
  sigma_star   the equal error sd of c at which the attenuation-corrected slopes of the two groups become equal
               (the review's statistic of fault 1, for our measure), with a class-resampled interval
  corrected b  b / (1 - sigma^2 / var_n(c)) per group, for three error sds taken from analysis.json:
               the odd/even estimate (lower bound), the bound from agreement with the authors' table if the
               two methods' errors were independent, and the review's 0.076
var_n is the n-weighted variance of c about its n-weighted mean, as the slope uses.

  .venv/bin/python -I code/contact_measure_bounds.py     writes results/exploratory/contact_measure/bounds.json
"""
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import contact_measure_analysis as A  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "results/exploratory/contact_measure"


def wvar(c, n, w):
    wn = w * n
    m = (wn * c).sum(1, keepdims=True) / wn.sum(1, keepdims=True)
    return (wn * (c - m) ** 2).sum(1) / wn.sum(1)


def main():
    dest = OUT / "bounds.json"
    if dest.exists():
        sys.exit(f"{dest} exists. It is not written again")
    rng = np.random.default_rng([2026, 11, 30, 8])
    an = json.loads((OUT / "analysis.json").read_text())
    t = pd.read_csv(OUT / "couples_dataset6.csv")
    s = t[(t["x"] >= 1) & (t["y"] >= 1)].reset_index(drop=True)
    core = s["core"].values.astype(bool)
    x, n, c = s["x"].values.astype(float), s["n"].values.astype(float), s["c"].values
    W_, k = A.boot_weights(s["cluster"].values, rng)
    one = np.ones((1, len(s)))
    res = {"label": "Exploratory, Dataset 6 only. The lead under the error bounds of our measure.", "couples_newborn": int(core.sum()), "couples_other": int((~core).sum())}

    def parts(w):
        bN, bO = A.slope_b(x[core], n[core], c[core], w[:, core]), A.slope_b(x[~core], n[~core], c[~core], w[:, ~core])
        vN, vO = wvar(c[core], n[core], w[:, core]), wvar(c[~core], n[~core], w[:, ~core])
        return bN, bO, vN, vO

    bN, bO, vN, vO = (q[0] for q in parts(one))
    BN, BO, VN, VO = parts(W_)
    s2 = (bN - bO) / (bN / vO - bO / vN)
    S2 = (BN - BO) / (BN / VO - BO / VN)
    res["sd_n_weighted_of_c"] = {"newborn": float(np.sqrt(vN)), "other": float(np.sqrt(vO))}
    res["sigma_star"] = {"value": float(np.sqrt(s2)) if s2 > 0 else None,
                         "interval": [float(np.percentile(np.sqrt(np.clip(S2, 0, None)), q)) for q in (2.5, 97.5)],
                         "share_of_resamples_with_no_positive_solution": float(np.mean(~(S2 > 0))),
                         "note": "equal error sd of c at which b/(1 - sigma^2/var) is the same in both groups"}
    pe = an["precision_primary"]
    ub = an["upper_bound_evidence"]
    sig = {"odd_even_lower_bound": {"newborn": pe["newborn"]["couples_with_a_synapse_on_both_copies"]["odd_even"]["error_sd_of_c_full_from_reliability"],
                                    "other": pe["other"]["couples_with_a_synapse_on_both_copies"]["odd_even"]["error_sd_of_c_full_from_reliability"]},
           "authors_table_bound_if_independent": {"newborn": ub["newborn"]["authors_table"]["upper_bound_error_sd_ours_if_authors_error_independent"],
                                                  "other": ub["other"]["authors_table"]["upper_bound_error_sd_ours_if_authors_error_independent"]},
           "review_0.076": {"newborn": 0.076, "other": 0.076}}
    cor = {}
    for name, sg in sig.items():
        lN, lO = 1 - sg["newborn"] ** 2 / vN, 1 - sg["other"] ** 2 / vO
        LN, LO = 1 - sg["newborn"] ** 2 / VN, 1 - sg["other"] ** 2 / VO
        cor[name] = {"error_sd_used": sg, "reliability": {"newborn": float(lN), "other": float(lO)},
                     "b_corrected": {"newborn": float(bN / lN) if lN > 0 else None, "other": float(bO / lO) if lO > 0 else None},
                     "b_corrected_interval": {"newborn": A.iv(np.where(LN > 0, BN / LN, np.nan)), "other": A.iv(np.where(LO > 0, BO / LO, np.nan))},
                     "difference_other_minus_newborn": float(bO / lO - bN / lN) if lN > 0 and lO > 0 else None,
                     "difference_interval": A.iv(np.where((LN > 0) & (LO > 0), BO / LO - BN / LN, np.nan))}
    res["b_as_measured"] = {"newborn": float(bN), "other": float(bO)}
    res["b_corrected_under_each_error"] = cor
    res["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(res, indent=1))
    print("wrote", dest)


if __name__ == "__main__":
    main()
