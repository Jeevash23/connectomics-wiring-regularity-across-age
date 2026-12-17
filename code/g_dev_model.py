"""Development look 2 for the gene question. Development neuron types only. Exploratory.

Fixed before the script is run:
M1. Choice of settings. The ridge penalty (0.03, 0.1, 0.3, 1, 3) for the baseline model, and the penalty
    and gamma (0.3, 1, 3) for the gene model, are chosen by the weighted squared error of held-out
    predictions (5 folds over type groups, 5 repeats). The choice is by error and not by the gap.
M2. With the chosen settings and 20 repeats: the gap (tightness of the half predicted loose minus that
    of the half predicted tight) for the baseline model and for the gene model, and the gain (gene minus
    baseline).
M3. The same gain when the expression profiles are shuffled among types of the same cell class, 100
    times. Genes matter only if the true gain is high among the shuffled ones.

  python -I code/g_dev_model.py
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from g5 import model as M  # noqa: E402
from g5 import tight as T  # noqa: E402

LAMS, GAMMAS = [0.03, 0.1, 0.3, 1.0, 3.0], [0.3, 1.0, 3.0]


def main():
    dest = T.ROOT / "results/genes/dev_model.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 11])
    r, counts = T.rows("dev")
    p, dropped = M.pair_table(r)
    z, types = M.expression()
    kb, kg = M.kernels(p, z)
    y, w, q = p["T"].values, p["W"].values, p["Q"].values
    tune_seeds = list(range(100, 105))
    base_err = {lam: M.wmse(M.cv_predict(kb, p, lam, tune_seeds), y, w) for lam in LAMS}
    lam_b = min(base_err, key=base_err.get)
    gene_err = {(lam, g): M.wmse(M.cv_predict(kb + g * kg, p, lam, tune_seeds), y, w) for lam in LAMS for g in GAMMAS}
    lam_g, gam = min(gene_err, key=gene_err.get)
    seeds = list(range(M.N_REPEATS))
    pb = M.cv_predict(kb, p, lam_b, seeds)
    pg = M.cv_predict(kb + gam * kg, p, lam_g, seeds)
    const = float((w * y).sum() / w.sum())
    gb, gg = M.gap(pb, q, w), M.gap(pg, q, w)
    shuf = []
    cls = types["cell_class"].values
    for _ in range(100):
        perm = M.GM.shuffle_within_class(cls, rng)
        _, kg_s = M.kernels(p, z[perm])
        shuf.append(M.gap(M.cv_predict(kb + gam * kg_s, p, lam_g, seeds[:5]), q, w) - gb)
    shuf = np.array(shuf)
    out = {"label": "Development look 2. Do genes predict a pair's tightness? Development neuron types only. Exploratory.",
           "rows": counts, "pairs": int(len(p)), "pairs_dropped_for_no_baseline_features": dropped,
           "tightness_of_these_pairs": const,
           "M1_baseline_error_by_penalty": {str(k): v for k, v in base_err.items()}, "M1_baseline_penalty_chosen": lam_b,
           "M1_gene_error_by_penalty_and_gamma": {f"{a}|{b}": v for (a, b), v in gene_err.items()}, "M1_gene_penalty_and_gamma_chosen": [lam_g, gam],
           "M1_error_of_a_constant": M.wmse(np.full(len(y), const), y, w),
           "M2_error": {"baseline": M.wmse(pb, y, w), "gene": M.wmse(pg, y, w)},
           "M2_gap": {"baseline": gb, "gene": gg, "gain": gg - gb,
                      "gain_interval": M.boot_groups(lambda m: M.gap(pg, q, w, m) - M.gap(pb, q, w, m), p, 2000, rng),
                      "baseline_interval": M.boot_groups(lambda m: M.gap(pb, q, w, m), p, 2000, rng),
                      "gene_interval": M.boot_groups(lambda m: M.gap(pg, q, w, m), p, 2000, rng)},
           "M3_gain_with_shuffled_expression": {"middle": float(np.median(shuf)), "range": [float(np.percentile(shuf, 2.5)), float(np.percentile(shuf, 97.5))],
                                                "share_of_shuffles_at_or_above_true": float((1 + (shuf >= gg - gb).sum()) / (len(shuf) + 1))},
           "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
