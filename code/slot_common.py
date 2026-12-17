"""Slots look. Shared parts (EXPLORATORY, Dataset 6 only, 30 November 2026).

Loads the outputs of code/slot_extract.py and gives:
  sites()        one entry per hand mark with an authors' record: position in nm, presynaptic name,
                 the set of distinct postsynaptic names (the presynaptic name removed)
  Cells          named cells of the segmentation: slab centroids and coarse point clouds in nm
  pairs()        left/right pairs of named cells (worm.mirror rule)
  affine fits, trimmed ICP and a smooth correction field, all with landmarks that can leave cells out
Nothing here compares counts of left and right.
"""
import json
import pathlib
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import worm as W  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXT = ROOT / "results/exploratory/slots/extract"
NM, SEC = 6.144, 50.0
SLAB = 8            # sections per slab for slab centroids (400 nm)
SLAB_MIN = 500      # voxels a cell must have in a slab on both sides


def out_dir(name):
    d = ROOT / "results/exploratory/slots" / name
    if d.exists() and any(d.iterdir()):
        sys.exit(f"{d} already holds outputs. Refusing to overwrite.")
    d.mkdir(parents=True, exist_ok=True)
    return d


def sites():
    marks = json.loads((EXT / "marks.json").read_text())
    out = []
    for m in marks:
        if m["pre"] is None:
            continue
        posts = sorted(set(m["post"]) - {m["pre"]})
        out.append({"vast_id": m["vast_id"], "pre": m["pre"], "posts": posts,
                    "p": np.array([m["x"] * NM, m["y"] * NM, m["z"] * SEC]), "n": m["n"], "seg": m["seg"]})
    return out


class Cells:
    def __init__(self):
        f = np.load(EXT / "cells.npz")
        self.names = [str(s) for s in f["names"]]
        self.labels = [int(s) for s in f["labels"]]
        self.idx = {n: i for i, n in enumerate(self.names)}
        self.count, self.sumx, self.sumy, self.z0 = f["count"], f["sumx"], f["sumy"], int(f["z0"])
        bxy, bz = int(f["bxy"]), int(f["bz"])
        c = f["bin_cell"]
        pts = np.c_[(f["bin_x"] + 0.5) * bxy * NM, (f["bin_y"] + 0.5) * bxy * NM, (f["bin_z"] + 0.5) * bz * SEC + self.z0 * SEC]
        order = np.argsort(c, kind="stable")
        c, pts, w = c[order], pts[order], f["bin_n"][order]
        st = np.searchsorted(c, np.arange(len(self.names) + 1))
        self.cloud = {n: pts[st[i]:st[i + 1]] for i, n in enumerate(self.names)}
        self.cloud_w = {n: w[st[i]:st[i + 1]] for i, n in enumerate(self.names)}
        self._trees = {}
        nzs = self.count.shape[1]
        self.slabs = []
        for s0 in range(0, nzs, SLAB):
            self.slabs.append((s0, min(s0 + SLAB, nzs)))

    def tree(self, name):
        if name not in self._trees:
            self._trees[name] = cKDTree(self.cloud[name])
        return self._trees[name]

    def slab_centroids(self, name):
        """Per slab: centroid in nm and voxel count."""
        i = self.idx[name]
        out = []
        for a, b in self.slabs:
            n = self.count[i, a:b].sum()
            if n == 0:
                out.append((None, 0))
                continue
            zz = (np.arange(a, b) + self.z0) * SEC
            out.append((np.array([self.sumx[i, a:b].sum() / n * NM, self.sumy[i, a:b].sum() / n * NM,
                                  (self.count[i, a:b] * zz).sum() / n]), n))
        return out


def info_all(names):
    return D._info(set(names))


def pairs(cells):
    """(left, right) pairs of named cells."""
    info = info_all(cells.names)
    out = []
    for n in cells.names:
        if n in info and n.endswith("L"):
            m = W.mirror(n, info)
            if m != n and m in cells.idx:
                out.append((n, m))
    return out


def slab_landmarks(cells, prs):
    """Arrays L, R (nm) and the pair index of each landmark: same slab on both sides."""
    L, R, P = [], [], []
    for k, (a, b) in enumerate(prs):
        ca, cb = cells.slab_centroids(a), cells.slab_centroids(b)
        for (pa, na), (pb, nb) in zip(ca, cb):
            if na >= SLAB_MIN and nb >= SLAB_MIN:
                L.append(pa); R.append(pb); P.append(k)
    return np.array(L), np.array(R), np.array(P)


def fit_affine(L, R, w=None):
    X = np.c_[L, np.ones(len(L))]
    if w is not None:
        s = np.sqrt(w)[:, None]
        X, R = X * s, R * s
    A, *_ = np.linalg.lstsq(X, R, rcond=None)
    return A          # 4 x 3


def apply_affine(A, P):
    P = np.atleast_2d(P)
    return np.c_[P, np.ones(len(P))] @ A


def icp(cells, prs, A0, keep_pairs, n_iter=15, trim=0.8, step=3, seed=0):
    """Trimmed ICP: mirrored left cloud points to nearest point of the right partner cell, refit affine."""
    rng = np.random.default_rng(seed)
    src = {}
    for k in keep_pairs:
        a, b = prs[k]
        P = cells.cloud[a]
        src[k] = P[rng.permutation(len(P))[::step]] if len(P) > 0 else P
    A = A0
    for _ in range(n_iter):
        Ls, Rs = [], []
        for k in keep_pairs:
            a, b = prs[k]
            if len(src[k]) == 0 or len(cells.cloud[b]) == 0:
                continue
            M = apply_affine(A, src[k])
            d, j = cells.tree(b).query(M)
            Ls.append(src[k]); Rs.append(cells.cloud[b][j])
        Ls, Rs = np.concatenate(Ls), np.concatenate(Rs)
        d = np.linalg.norm(apply_affine(A, Ls) - Rs, axis=1)
        ok = d <= np.quantile(d, trim)
        A = fit_affine(Ls[ok], Rs[ok])
    return A


def field_points(cells, prs, A, keep_pairs, step=6, trim=0.8, seed=1):
    """Residual vectors of the ICP correspondences under map A: positions (mirrored) and residuals."""
    rng = np.random.default_rng(seed)
    Ps, Vs, Ks = [], [], []
    for k in keep_pairs:
        a, b = prs[k]
        P = cells.cloud[a]
        if len(P) == 0 or len(cells.cloud[b]) == 0:
            continue
        P = P[rng.permutation(len(P))[::step]]
        M = apply_affine(A, P)
        d, j = cells.tree(b).query(M)
        Ps.append(M); Vs.append(cells.cloud[b][j] - M); Ks.append(np.full(len(M), k))
    Ps, Vs, Ks = np.concatenate(Ps), np.concatenate(Vs), np.concatenate(Ks)
    d = np.linalg.norm(Vs, axis=1)
    ok = d <= np.quantile(d, trim)
    return Ps[ok], Vs[ok], Ks[ok]


class Field:
    """Gaussian kernel regression of residual vectors, with a set of pairs left out at query time."""

    def __init__(self, P, V, K, h):
        self.P, self.V, self.K, self.h = P, V, K, h
        self.tree = cKDTree(P)

    def __call__(self, Q, leave=()):
        Q = np.atleast_2d(Q)
        out = np.zeros_like(Q)
        leave = np.array(sorted(leave)) if len(leave) else np.array([], int)
        for i, idx in enumerate(self.tree.query_ball_point(Q, 3 * self.h)):
            if not idx:
                continue
            idx = np.array(idx)
            if len(leave):
                idx = idx[~np.isin(self.K[idx], leave)]
            if len(idx) == 0:
                continue
            w = np.exp(-0.5 * (np.linalg.norm(self.P[idx] - Q[i], axis=1) / self.h) ** 2)
            if w.sum() < 1e-9:
                continue
            out[i] = (w[:, None] * self.V[idx]).sum(0) / w.sum()
        return Q + out
