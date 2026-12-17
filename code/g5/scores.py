"""The saved gene scores of study C4 as predictors of tightness. One number per pair of types, no new fitting.

C4 trained, on held-back neuron types, a model that scores how much a pair of types looks like a stable
connection. It saved the score with true expression (genes plus geometry and cell class), the score of the
baseline model (geometry and cell class only), and 200 scores with expression shuffled among types of the
same cell class. The question here is whether rows of pairs with a higher gene score are tighter.

  beta   the weighted least squares slope of z2 = q / w on the standardised score, with weight w, after
         allowing for log total and (when both groups are in) for being in the newborn. Negative means
         that a higher score goes with tighter counts.
  gap    tightness of the half of rows with the lower score minus that of the half with the higher score
"""
import numpy as np
import pandas as pd

from . import tight as T


def load_scores():
    ps = pd.read_csv(T.C4 / "results/test/pair_scores.tsv", sep="\t")
    ps["pair"] = ps["pre"] + ">" + ps["post"]
    z = np.load(T.C4 / "results/test/shuffle_scores.npz")
    assert len(ps) == z["S"].shape[1] and np.allclose(ps["score_true_S"].values, z["true_S"], atol=1e-6)
    return ps, z["S"]


def attach(r, ps):
    idx = {p: k for k, p in enumerate(ps["pair"])}
    k = np.array([idx.get(p, -1) for p in r["pair"]])
    out = r[k >= 0].copy()
    out["pair_index"] = k[k >= 0]
    return out, int((k < 0).sum())


def design(r, with_core):
    cols = [np.ones(len(r)), np.log(r["n"].values)]
    if with_core:
        cols.append(r["core"].values.astype(float))
    return np.c_[tuple(cols)]


def beta(r, score, with_core, mult=None):
    """Slope of z2 on the standardised score, weight w, with the covariates of `design`."""
    w = r["w"].values * (1.0 if mult is None else mult)
    ok = w > 0
    s = score[ok]
    sw = w[ok]
    s = (s - np.average(s, weights=sw)) / np.sqrt(np.average((s - np.average(s, weights=sw)) ** 2, weights=sw))
    X = np.c_[design(r[ok], with_core), s]
    y = (r["q"].values / r["w"].values)[ok]
    A = X.T @ (X * sw[:, None])
    b = np.linalg.solve(A, X.T @ (sw * y))
    return float(b[-1])


def gap(r, score, mult=None):
    w = r["w"].values * (1.0 if mult is None else mult)
    q = r["q"].values * (1.0 if mult is None else mult)
    order = np.argsort(score, kind="stable")
    cw = np.cumsum(w[order]) / w.sum()
    low = np.zeros(len(r), bool)
    low[order[cw <= 0.5]] = True
    if w[low].sum() == 0 or w[~low].sum() == 0:
        return float("nan")
    return float(q[low].sum() / w[low].sum() - q[~low].sum() / w[~low].sum())


def group_mult(r, rng):
    """One resample of sibling groups of types. A row's multiplicity is the product of the times its two groups were drawn."""
    names = sorted(set(r["pre_group"]) | set(r["post_group"]))
    idx = {g: k for k, g in enumerate(names)}
    cnt = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)).astype(float)
    return cnt[[idx[g] for g in r["pre_group"]]] * cnt[[idx[g] for g in r["post_group"]]]


def interval(fn, r, rng, n_boot=2000):
    out = []
    for _ in range(n_boot):
        m = group_mult(r, rng)
        if (m > 0).sum() < 30:
            continue
        try:
            out.append(fn(m))
        except np.linalg.LinAlgError:
            continue
    out = np.array(out, float)
    out = out[np.isfinite(out)]
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]
