"""Do genes predict how tightly a connection's number is held? Model and measures.

The unit is an ordered pair of neuron types with its tightness T = Q / W (code/g5/tight.py). A weighted
kernel ridge regression predicts T, with weight W, so that the prediction estimates the dispersion of the
protocol for pairs of that kind. Kernels, the fold scheme and the shuffle of expression are those of
study C4 (its code is imported unchanged).

  baseline kernel   C4's geometry, cell class and type identity kernel, plus a Gaussian kernel on the
                    pair's log mean total and its share of rows in the newborn's connections
  gene kernel       C4's kernel on the expression of the two types
  gene model        baseline kernel + gamma * gene kernel
"""
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.linalg import cho_factor, cho_solve

from . import tight as T

sys.path.insert(0, str(T.C4 / "code"))
from c4 import data as G  # noqa: E402
from c4 import model as GM  # noqa: E402

N_FOLDS, N_REPEATS = 5, 20


def pair_table(r):
    """Pairs of two different types that are in C4's pair universe, with C4's baseline features and the tightness columns."""
    pf = pd.read_csv(T.C4 / "data/derived/pairs_features.tsv", sep="\t")
    pf["pair"] = pf["pre"] + ">" + pf["post"]
    bp = T.by_pair(r).reset_index()
    out = pf.merge(bp[["pair", "Q", "W", "m", "mean_n", "core_share", "T", "pre_group", "post_group"]], on="pair", how="inner")
    dropped = int(len(bp) - len(out))
    return out.reset_index(drop=True), dropped


def expression():
    paths = G.Paths(T.C4)
    types = T.types()
    z, _ = G.load_expression(paths, types)
    return np.asarray(z, float), types


def strength_kernel(p):
    x = np.c_[np.log(p["mean_n"].values), p["core_share"].values]
    x = (x - x.mean(axis=0)) / np.where(x.std(axis=0) > 0, x.std(axis=0), 1.0)
    sq = (x ** 2).sum(axis=1)
    d2 = np.maximum(sq[:, None] + sq[None, :] - 2.0 * x @ x.T, 0.0)
    med = np.median(np.sqrt(d2[np.triu_indices(len(x), k=1)]))
    k = np.exp(-d2 / (2.0 * med ** 2))
    return k / np.mean(np.diag(k))


def kernels(p, z):
    kb = np.asarray(GM.baseline_kernel(p), float) + strength_kernel(p)
    kg = np.asarray(GM.gene_kernel(p, GM.type_similarity(z)), float)
    return kb, kg


def wkrr(k_tr, y, w, k_te, lam):
    """Weighted kernel ridge. Minimises sum of w (y - f)^2 + lam n |f|^2."""
    n = len(y)
    wn = w / w.mean()
    mu = float((wn * y).sum() / wn.sum())
    a = k_tr + lam * n * np.diag(1.0 / wn)
    alpha = cho_solve(cho_factor(a, lower=True, check_finite=False), y - mu, check_finite=False)
    return k_te @ alpha + mu


def groups_of(p):
    names = sorted(set(p["pre_group"]) | set(p["post_group"]))
    idx = {g: k for k, g in enumerate(names)}
    return names, np.array([idx[g] for g in p["pre_group"]]), np.array([idx[g] for g in p["post_group"]])


def cv_predict(k, p, lam, seeds):
    """Held-out prediction of T for every pair: a model sees only pairs whose two types are both in the training
    folds and scores every pair that has a type in the held-out fold. Mean over folds inside a repeat, then over repeats."""
    names, gi, gj = groups_of(p)
    y, w = p["T"].values.astype(float), p["W"].values.astype(float)
    total, count = np.zeros(len(p)), np.zeros(len(p))
    for seed in seeds:
        fold = GM._folds(len(names), N_FOLDS, np.random.default_rng(seed))
        s, c = np.zeros(len(p)), np.zeros(len(p))
        for f in range(N_FOLDS):
            te = (fold[gi] == f) | (fold[gj] == f)
            tr = ~te
            if tr.sum() < 10 or te.sum() == 0:
                continue
            s[te] += wkrr(k[np.ix_(tr, tr)], y[tr], w[tr], k[np.ix_(te, tr)], lam)
            c[te] += 1
        ok = c > 0
        total[ok] += s[ok] / c[ok]
        count[ok] += 1
    out = np.full(len(p), np.nan)
    ok = count > 0
    out[ok] = total[ok] / count[ok]
    return out


def gap(pred, q, w, mult=None):
    """Tightness of the half predicted loose minus that of the half predicted tight. Halves by weight."""
    ok = np.isfinite(pred)
    pred, q, w = pred[ok], q[ok], w[ok]
    if mult is not None:
        mult = mult[ok]
        q, w = q * mult, w * mult
    if (w > 0).sum() < 10:
        return float("nan")
    order = np.argsort(pred, kind="stable")
    cw = np.cumsum(w[order]) / w.sum()
    tight = np.zeros(len(pred), bool)
    tight[order[cw <= 0.5]] = True
    if w[tight].sum() == 0 or w[~tight].sum() == 0:
        return float("nan")
    return float(q[~tight].sum() / w[~tight].sum() - q[tight].sum() / w[tight].sum())


def wmse(pred, y, w):
    ok = np.isfinite(pred)
    return float((w[ok] * (y[ok] - pred[ok]) ** 2).sum() / w[ok].sum())


def boot_groups(fn, p, n_boot, rng):
    """Resample sibling groups of types. A pair's multiplicity is the product of the times its two groups were drawn."""
    names, gi, gj = groups_of(p)
    out = []
    for _ in range(n_boot):
        cnt = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)).astype(float)
        out.append(fn(cnt[gi] * cnt[gj]))
    out = np.array(out, float)
    out = out[np.isfinite(out)]
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]
