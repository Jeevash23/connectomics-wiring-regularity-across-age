"""Development look 3 for the gene question. Development neuron types only. Exploratory.

Looks 1 and 2 showed that a pair's tightness is a stable property and that a model fitted straight to it
has too little data. This look uses one saved number per pair in place of a fitted model. Fixed before
the script is run:

N1. In the rows of the newborn's connections, the slope of z2 on the gene score of C4 (stable against
    none, true expression), allowing for log total. With its interval from resampled type groups.
N2. The same slope for the baseline score (geometry and cell class, no genes), and for the difference
    of the two scores (what genes add).
N3. The same slope for each of C4's 200 scores with shuffled expression. Genes matter only if the true
    slope is low among the shuffled ones.
N4. The gap in the newborn's rows. Tightness of the half with the lower gene score minus that of the
    half with the higher.
N5. N1 in all rows, allowing for log total and for being in the newborn.

  python -I code/g_dev_scores.py
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from g5 import scores as S  # noqa: E402
from g5 import tight as T  # noqa: E402


def block(r, ps, shuf, with_core, rng):
    k = r["pair_index"].values
    true, base = ps["score_true_S"].values[k], ps["score_base_S"].values[k]
    add = true - base
    sh = np.array([S.beta(r, shuf[i][k], with_core) for i in range(shuf.shape[0])])
    sh_add = np.array([S.beta(r, shuf[i][k] - base, with_core) for i in range(shuf.shape[0])])
    b_true, b_add = S.beta(r, true, with_core), S.beta(r, add, with_core)
    return {"rows": int(len(r)), "pairs": int(r["pair"].nunique()), "tightness": T.tightness(r),
            "slope_gene_score": {"value": b_true, "interval": S.interval(lambda m: S.beta(r, true, with_core, m), r, rng)},
            "slope_baseline_score": {"value": S.beta(r, base, with_core), "interval": S.interval(lambda m: S.beta(r, base, with_core, m), r, rng)},
            "slope_of_what_genes_add": {"value": b_add, "interval": S.interval(lambda m: S.beta(r, add, with_core, m), r, rng)},
            "shuffled_expression_slope": {"middle": float(np.median(sh)), "range": [float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5))],
                                          "share_of_shuffles_at_or_below_true": float((1 + (sh <= b_true).sum()) / (len(sh) + 1))},
            "shuffled_expression_slope_of_what_genes_add": {"middle": float(np.median(sh_add)), "range": [float(np.percentile(sh_add, 2.5)), float(np.percentile(sh_add, 97.5))],
                                                            "share_of_shuffles_at_or_below_true": float((1 + (sh_add <= b_add).sum()) / (len(sh_add) + 1))},
            "gap_low_score_minus_high_score": {"gene_score": S.gap(r, true), "interval": S.interval(lambda m: S.gap(r, true, m), r, rng),
                                               "baseline_score": S.gap(r, base), "what_genes_add": S.gap(r, add)}}


def main():
    dest = T.ROOT / "results/genes/dev_scores.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 12])
    r, counts = T.rows("dev")
    ps, shuf = S.load_scores()
    r, no_score = S.attach(r, ps)
    out = {"label": "Development look 3. Do the saved gene scores of C4 go with tightness? Development neuron types only. Exploratory.",
           "rows": counts, "rows_without_a_score": no_score,
           "newborn_rows": block(r[r["core"]].reset_index(drop=True), ps, shuf, False, rng),
           "all_rows": block(r.reset_index(drop=True), ps, shuf, True, rng),
           "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
