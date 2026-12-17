"""The fixed measure of C5: how alike two copies of one connection are, against chance.

A "couple" is two copies of the same connection (left and right in one animal, or the same connection
in two animals). The copies hold x and y synapses, n = x + y. If every synapse fell on a copy by
chance at a shared rate, x would be Binomial(n, p), where p is the first copies' share of the
synapses of the couples analysed.

  dispersion D = sum (x - n p)^2 / sum n p (1 - p)        over couples with n of at least 2

1 is pure chance. Below 1 the copies are more alike than chance (regular). Above 1 they differ more
than chance. With p near one half, D estimates the variance-to-mean ratio of the counts.

Synapses missed or added independently of each other and of the other copy move D towards 1.
Errors that depend on a neighbouring synapse (two synapses scored as one) or on the other copy
(one side used as a guide for the other, or a known wiring diagram used as a guide for both) can
move D below 1. The protocol lists what is done about each.
"""
import numpy as np

CLASSES = [(2, 2), (3, 4), (5, 8), (9, 16), (17, 64), (65, 10 ** 9)]


def class_name(lo, hi):
    return f"{lo}-{hi}" if hi < 10 ** 9 else f"{lo}-up"


def size_class(n):
    out = np.full(len(n), -1)
    for k, (lo, hi) in enumerate(CLASSES):
        out[(n >= lo) & (n <= hi)] = k
    return out


def share(x, n):
    return float(np.sum(x) / np.sum(n))


def shares(x, n, strata=None):
    """The first copies' share for every couple: one value per stratum (animal), or one for all."""
    if strata is None:
        return np.full(len(n), share(x, n))
    out = np.empty(len(n))
    for s in np.unique(strata):
        k = strata == s
        out[k] = share(x[k], n[k])
    return out


def dispersion(x, n, p, w=None):
    w = 1.0 if w is None else w
    return float((w * (x - n * p) ** 2).sum() / (w * n * p * (1 - p)).sum())


def _prep(x, y, cluster, lo=2, hi=10 ** 9, strata=None):
    x, y, cluster = np.asarray(x, float), np.asarray(y, float), np.asarray(cluster)
    n = x + y
    s = (n >= lo) & (n <= hi)
    st = None if strata is None else np.asarray(strata)[s]
    return x[s], n[s], cluster[s], st


def _boot_index(cluster, n_boot, rng):
    ids, inv = np.unique(cluster, return_inverse=True)
    return inv, len(ids), rng.integers(0, len(ids), size=(n_boot, len(ids)))


def chance_p(x, n, p, n_sim, rng, strata=None):
    """One-sided chance tests by simulation of binomial splits at the observed totals.

    The share is estimated again inside every simulated draw, as it was in the data.
    """
    obs = dispersion(x, n, p)
    ni = n.astype(int)
    sims = np.empty(n_sim)
    for i in range(n_sim):
        xs = rng.binomial(ni, p).astype(float)
        sims[i] = dispersion(xs, n, shares(xs, n, strata))
    return float((1 + (sims <= obs).sum()) / (n_sim + 1)), float((1 + (sims >= obs).sum()) / (n_sim + 1))


def group_stats(x, y, cluster, rng, n_boot=2000, n_sim=2000, lo=2, hi=10 ** 9, classes=True, strata=None):
    """Dispersion of one group of couples, with its interval, chance test and verdict.

    With strata (one label per couple, the animal), every animal keeps its own share.
    """
    x, n, c, st = _prep(x, y, cluster, lo, hi, strata)
    out = {"n_couples": int(len(x))}
    if len(x) < 20:
        out["verdict"] = "too few couples"
        return out
    p = shares(x, n, st)
    inv, k, pick = _boot_index(c, n_boot, rng)
    num, den = np.bincount(inv, (x - n * p) ** 2, k), np.bincount(inv, n * p * (1 - p), k)
    b = num[pick].sum(axis=1) / den[pick].sum(axis=1)
    p_low, p_high = chance_p(x, n, p, n_sim, rng, st)
    out.update({"share": share(x, n), "n_clusters": int(k), "dispersion": dispersion(x, n, p),
                "interval": [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))],
                "p_more_regular_than_chance": p_low, "p_less_regular_than_chance": p_high,
                "mean_total": float(n.mean()), "synapses": float(n.sum()),
                "one_copy_empty_observed": float(((x == 0) | (x == n)).mean()),
                "one_copy_empty_expected": float((p ** n + (1 - p) ** n).mean())})
    if st is not None:
        out["share_by_animal"] = {str(a): share(x[st == a], n[st == a]) for a in np.unique(st)}
    out["verdict"] = verdict(out)
    if classes:
        sc = size_class(n)
        out["by_total"] = {}
        for i, (a, bb) in enumerate(CLASSES):
            sel = sc == i
            if sel.sum() >= 20:
                out["by_total"][class_name(a, bb)] = {"n_couples": int(sel.sum()), "dispersion": dispersion(x[sel], n[sel], p[sel])}
    return out


def verdict(r):
    """Frozen rule. Both the cluster interval and the binomial chance test must agree."""
    if "interval" not in r:
        return "too few couples"
    if r["interval"][1] < 1 and r["p_more_regular_than_chance"] <= 0.025:
        return "more regular than chance"
    if r["interval"][0] > 1 and r["p_less_regular_than_chance"] <= 0.025:
        return "less regular than chance"
    return "not told apart from chance"


def two_sided_evenness(x, y, cluster, rng, n_sim=2000):
    """Evenness among couples with a synapse on both copies, against chance splits that also leave both copies occupied.

    Returns the observed sum of squared deviations over its mean under that conditional chance model.
    This sets aside whether a copy is present at all and asks only how even the counts are. The share
    is estimated again inside every simulated draw.
    """
    x, n, c, _ = _prep(x, y, cluster)
    s = (x > 0) & (x < n)
    x, n = x[s], n[s]
    if len(x) < 20:
        return {"n_couples": int(len(x))}
    p = share(x, n)
    ni = n.astype(int)
    obs = ((x - n * p) ** 2).sum()
    sims = np.empty(n_sim)
    for i in range(n_sim):
        d = rng.binomial(ni, p)
        bad = (d == 0) | (d == ni)
        while bad.any():
            d[bad] = rng.binomial(ni[bad], p)
            bad = (d == 0) | (d == ni)
        sims[i] = ((d - n * share(d, n)) ** 2).sum()
    return {"n_couples": int(len(x)), "share": p, "ratio_to_chance": float(obs / sims.mean()),
            "p_more_even_than_chance": float((1 + (sims <= obs).sum()) / (n_sim + 1))}


def contrast(a, b, rng, n_boot=2000, match_totals=False):
    """Dispersion of group b minus group a, resampling clusters jointly when they are shared.

    a and b are dicts with x, y, cluster and, when animals are pooled, strata (the animal of each
    couple, which then keeps its own share). Clusters with the same label in a and b are resampled
    together, so one presynaptic class is one unit across both groups and across pooled animals. With match_totals, the couples of b are weighted so that their totals have the same
    spread over the size classes as a's.
    """
    xa, na, ca, sa_ = _prep(a["x"], a["y"], a["cluster"], strata=a.get("strata"))
    xb, nb, cb, sb_ = _prep(b["x"], b["y"], b["cluster"], strata=b.get("strata"))
    pa, pb = shares(xa, na, sa_), shares(xb, nb, sb_)
    wb = np.ones(len(nb))
    if match_totals:
        sa, sb = size_class(na), size_class(nb)
        for i in range(len(CLASSES)):
            fb = (sb == i).sum()
            wb[sb == i] = ((sa == i).sum() / fb) if fb else 0.0
    ids = np.unique(np.concatenate([ca, cb]))
    look = {v: i for i, v in enumerate(ids)}
    ia, ib = np.array([look[v] for v in ca]), np.array([look[v] for v in cb])
    k = len(ids)
    an, ad = np.bincount(ia, (xa - na * pa) ** 2, k), np.bincount(ia, na * pa * (1 - pa), k)
    bn, bd = np.bincount(ib, wb * (xb - nb * pb) ** 2, k), np.bincount(ib, wb * nb * pb * (1 - pb), k)
    pick = rng.integers(0, k, size=(n_boot, k))
    with np.errstate(invalid="ignore", divide="ignore"):
        d = bn[pick].sum(axis=1) / bd[pick].sum(axis=1) - an[pick].sum(axis=1) / ad[pick].sum(axis=1)
    da, db = float(an.sum() / ad.sum()), float(bn.sum() / bd.sum())
    iv = [float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))]
    return {"dispersion_a": da, "dispersion_b": db, "difference": db - da, "interval": iv,
            "n_couples_a": int(len(na)), "n_couples_b": int(len(nb)), "matched_totals": bool(match_totals),
            "verdict": "b looser than a" if iv[0] > 0 else "b tighter than a" if iv[1] < 0 else "not told apart"}
