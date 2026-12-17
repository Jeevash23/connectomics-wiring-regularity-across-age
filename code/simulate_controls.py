"""Simulated controls for C5, run before any test animal is analysed. Synthetic counts only.

  S1  pure chance (Poisson counts)                        the dispersion should be 1, the rules should rarely fire
  S2  regular counts (variance half the mean)             should come back near 0.5
  S3  regular counts with synapses missed at random       should move towards 1 as 1 - r (1 - D)
  S4  regular counts plus false synapses                  should move towards 1
  S5  chance counts whose two copies differ in true rate  should rise above 1
  S6  power of H1 by number of couples and true value
  S7  power of H2 (new looser than core) by sizes and true values, plain and with matched totals
  S8  LIMIT. chance counts with neighbouring synapses scored as one     reads below 1 although the truth is chance
  S9  LIMIT. chance counts with a missing copy filled in from the other reads below 1 although the truth is chance
  S10 a regular core mixed with chance additions          the all-couples value hides the core, the contrast finds it

Clusters hold five couples each, about the size of the real ones.

  python -I code/simulate_controls.py

Writes results/simulated_controls.json.
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import measure as M  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]


def rates(k, rng, mean_log=0.9, sd_log=1.0):
    return np.exp(rng.normal(mean_log, sd_log, k))


def draw(lam, fano, rng):
    if abs(fano - 1) < 1e-9:
        return rng.poisson(lam)
    if fano < 1:
        q = 1 - fano
        m = np.maximum(1, np.round(lam / q)).astype(int)
        return rng.binomial(m, np.clip(lam / m, 0, 1))
    r = lam / (fano - 1)
    return rng.negative_binomial(r, r / (r + lam))


def merge(v, prob, rng):
    """Each synapse after the first is scored as part of the one before with probability prob."""
    extra = np.maximum(v - 1, 0)
    return v - rng.binomial(extra, prob)


def couples(k, fano, rng, recall=1.0, false_rate=0.0, ratio_sd=0.0, merge_prob=0.0, fill_prob=0.0, tag="c"):
    lam = rates(k, rng)
    f = np.exp(rng.normal(0, ratio_sd, k) / 2) if ratio_sd > 0 else np.ones(k)
    x, y = draw(lam * f, fano, rng), draw(lam / f, fano, rng)
    if recall < 1:
        x, y = rng.binomial(x, recall), rng.binomial(y, recall)
    if false_rate > 0:
        x, y = x + rng.poisson(false_rate * lam), y + rng.poisson(false_rate * lam)
    if merge_prob > 0:
        x, y = merge(x, merge_prob, rng), merge(y, merge_prob, rng)
    if fill_prob > 0:
        fx = (x == 0) & (y > 0) & (rng.random(k) < fill_prob)
        fy = (y == 0) & (x > 0) & (rng.random(k) < fill_prob)
        x, y = x + fx, y + fy
    return {"x": x.astype(float), "y": y.astype(float), "cluster": np.array([f"{tag}{i // 5}" for i in range(k)])}


def run(k, reps, rng, **kw):
    d, v, n = [], [], []
    for _ in range(reps):
        c = couples(k, rng=rng, **kw)
        s = M.group_stats(c["x"], c["y"], c["cluster"], rng, n_boot=500, n_sim=300, classes=False)
        d.append(s.get("dispersion", np.nan))
        v.append(s["verdict"])
        n.append(s["n_couples"])
    return {"mean_dispersion": float(np.nanmean(d)), "share_more_regular": float(np.mean([a == "more regular than chance" for a in v])),
            "share_less_regular": float(np.mean([a == "less regular than chance" for a in v])),
            "couples_generated": k, "mean_couples_with_total_at_least_2": float(np.mean(n)), "sets": reps}


def main():
    rng = np.random.default_rng(202611295)
    out = {"label": "Simulated controls on synthetic counts. No real data."}
    out["S1_chance"] = {f"couples_{k}": run(k, 400, rng, fano=1.0) for k in (150, 350, 700)}
    out["S2_regular_0.5"] = run(700, 100, rng, fano=0.5)
    out["S3_regular_0.5_with_misses"] = {f"recall_{r}": {**run(700, 60, rng, fano=0.5, recall=r), "expected": 1 - r * 0.5} for r in (0.9, 0.7, 0.5)}
    out["S4_regular_0.5_with_false_synapses"] = {f"false_rate_{f}": {**run(700, 60, rng, fano=0.5, false_rate=f), "expected": (0.5 + f) / (1 + f)} for f in (0.1, 0.3)}
    out["S5_unequal_copies"] = {f"truth_{fa}_ratio_sd_{s}": run(700, 60, rng, fano=fa, ratio_sd=s) for fa in (1.0, 0.5) for s in (0.2, 0.4)}
    out["S6_power_H1"] = {f"couples_{k}_truth_{f}": run(k, 200, rng, fano=f) for k in (150, 350, 700) for f in (0.6, 0.75, 0.9)}
    out["S7_power_H2"] = {}
    for kc, kn in ((150, 170), (350, 350), (350, 600)):
        for fc, fn in ((0.6, 1.0), (0.75, 1.0), (0.6, 0.6), (1.0, 1.0)):
            plain, matched = [], []
            for _ in range(200):
                a, b = couples(kc, fc, rng, tag="c"), couples(kn, fn, rng, tag="c")     # shared cluster labels, as in the data
                plain.append(M.contrast(a, b, rng, 500)["verdict"] == "b looser than a")
                matched.append(M.contrast(a, b, rng, 500, match_totals=True)["verdict"] == "b looser than a")
            out["S7_power_H2"][f"core_{kc}_at_{fc}_new_{kn}_at_{fn}"] = {"plain": float(np.mean(plain)), "matched_totals": float(np.mean(matched))}
    out["S8_LIMIT_merged_synapses"] = {f"merge_prob_{m}": run(700, 60, rng, fano=1.0, merge_prob=m) for m in (0.3, 0.6)}
    out["S9_LIMIT_copy_filled_from_the_other"] = {f"fill_prob_{m}": run(700, 60, rng, fano=1.0, fill_prob=m) for m in (0.3, 0.6)}
    mix = []
    for _ in range(100):
        a, b = couples(350, 0.5, rng, tag="c"), couples(350, 1.0, rng, tag="c")
        both = {k: np.concatenate([a[k], b[k]]) for k in a}
        s = M.group_stats(both["x"], both["y"], both["cluster"], rng, 500, 300, classes=False)
        c = M.contrast(a, b, rng, 500)
        mix.append((s["dispersion"], c["dispersion_a"], c["dispersion_b"], c["verdict"] == "b looser than a"))
    mix = np.array(mix, float)
    out["S10_regular_core_plus_chance_additions"] = {"all_couples": float(mix[:, 0].mean()), "core": float(mix[:, 1].mean()),
                                                      "additions": float(mix[:, 2].mean()), "share_contrast_found": float(mix[:, 3].mean())}
    (ROOT / "results/simulated_controls.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        if k != "label":
            print(k, json.dumps(v)[:1000])


if __name__ == "__main__":
    main()
