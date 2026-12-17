"""Contact-only descriptives for the five test animals and Dataset 6 (no split of any test animal is loaded).
Newborn couples passing rules 2 to 4 (rule 1 needs the split and is not applied)."""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
import cm_load as L
from c5 import datasets as D
core = D.newborn_core(1)
B1 = 0.8181617224389367
out = {}
for a in L.TEST + [L.DEV]:
    t, info = L.couples(a, core, drop_split=True)
    names, ninfo = L.names_of(a, L.measure(a)[0])
    rule_named = set(ninfo["added"].keys())
    r = info["primary_reach_voxels"]
    a1, a2 = t[f"a1_r{r}_all"].values, t[f"a2_r{r}_all"].values
    m = t["core"].values & ~t["same_pair"].values & t["all_named"].values & (a1 > 0) & (a2 > 0)
    c = a1[m] / (a1[m] + a2[m]); n = t["n"].values[m].astype(float)
    mu = np.average(c, weights=n); sdw = np.sqrt(np.average((c - mu) ** 2, weights=n))
    lev = n * (c - mu) ** 2; lev_s = np.sort(lev)[::-1]
    uses_rule = np.array([any(x in rule_named for x in row) for row in zip(t["pre"][m], t["post"][m], t["m_pre"][m], t["m_post"][m])])
    k5 = max(1, int(round(0.05 * len(lev))))
    out[a] = {"couples_rules2to4_newborn": int(m.sum()), "sd_c_nweighted": float(sdw), "sd_c_unweighted": float(np.std(c)),
              "mean_c_1mc": float(np.mean(c * (1 - c))),
              "share_of_slope_denominator_top5pct_couples": float(lev_s[:k5].sum() / lev.sum()),
              "share_of_slope_denominator_top10_couples": float(lev_s[:10].sum() / lev.sum()),
              "n_weighted_mean_n": float((n * n).sum() / n.sum()), "median_n": float(np.median(n)), "share_n_le_4": float(np.mean(n <= 4)),
              "share_couples_with_a_rule_named_cell": float(uses_rule.mean()),
              "share_of_n_with_a_rule_named_cell": float(n[uses_rule].sum() / n.sum())}
    # shared-error breakpoints for full following (slope B1 on true c)
    for target, lab in ((0.22, "to_D6_value_0.22"), (0.31, "to_C1_edge_b_0.31")):
        lam = target / B1
        out[a][f"sigma_c_needed_{lab}"] = float(sdw * np.sqrt(1 - lam))
        out[a][f"per_side_rel_err_{lab}"] = float(sdw * np.sqrt(1 - lam) / (np.sqrt(2) * np.mean(c * (1 - c))))
    out[a]["error_sd_c_odd_even_from_gates"] = json.loads((L.C2 / "gates.json").read_text())["animals"][a]["error_sd_of_c"]
print(json.dumps(out, indent=1))
