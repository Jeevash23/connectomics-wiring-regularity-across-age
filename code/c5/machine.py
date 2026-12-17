"""Machine scoring of a hand-scored worm: shared parts (Amendment 1).

Everything here works on the files written by code/machine_detect.py: the detector's output, the
authors' cell segmentation and the authors' hand-marked synapse volumes, all on the 6.144 nm grid.
Nothing here makes a couple or compares left with right.
"""
import json
import pathlib
from collections import Counter, OrderedDict

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse import csgraph

ROOT = pathlib.Path(__file__).resolve().parents[2]
DIR = ROOT / "data/machine/dataset6"
NX = NY = 2560
ZS = list(range(0, 320, 16))
NZ = 320


class Volumes:
    """Windowed access to prob, seg and lab with a small cache of the 16-section files."""

    def __init__(self, keep=3):
        self.cache, self.keep = OrderedDict(), keep

    def _file(self, z0):
        if z0 not in self.cache:
            with np.load(DIR / f"z{z0:03d}.npz") as f:
                self.cache[z0] = {k: f[k] for k in ("prob", "seg", "lab")}
            while len(self.cache) > self.keep:
                self.cache.popitem(last=False)
        self.cache.move_to_end(z0)
        return self.cache[z0]

    def window(self, name, x0, x1, y0, y1, z0, z1):
        x0, y0, z0 = max(x0, 0), max(y0, 0), max(z0, 0)
        x1, y1, z1 = min(x1, NX), min(y1, NY), min(z1, NZ)
        out = np.zeros((x1 - x0, y1 - y0, z1 - z0), dtype=np.uint8 if name == "prob" else np.uint32)
        for zc in range((z0 // 16) * 16, z1, 16):
            a, b = max(z0, zc), min(z1, zc + 16)
            out[:, :, a - z0:b - z0] = self._file(zc)[name][x0:x1, y0:y1, a - zc:b - zc]
        return out, (x0, y0, z0)


def sparse_voxels(name, test):
    """Coordinates of all voxels of one volume that pass a test, with their values. Returns (x, y, z, value)."""
    xs, ys, zs, vs = [], [], [], []
    for zc in ZS:
        with np.load(DIR / f"z{zc:03d}.npz") as f:
            a = f[name]
        idx = np.nonzero(test(a))
        xs.append(idx[0].astype(np.int32)); ys.append(idx[1].astype(np.int32)); zs.append((idx[2] + zc).astype(np.int32)); vs.append(a[idx])
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(zs), np.concatenate(vs)


def components(x, y, z):
    """Connected groups of voxels (touching by a face, an edge or a corner). Returns a group number per voxel."""
    key = x.astype(np.int64) + NX * (y.astype(np.int64) + NY * z.astype(np.int64))
    order = np.argsort(key)
    ks = key[order]
    rows, cols = [], []
    for dz in (0, 1):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dz, dy, dx) <= (0, 0, 0):
                    continue
                ok = (x + dx >= 0) & (x + dx < NX) & (y + dy >= 0) & (y + dy < NY)
                nk = key + dx + NX * (dy + NY * dz)
                pos = np.searchsorted(ks, nk)
                pos[pos >= len(ks)] = 0
                hit = ok & (ks[pos] == nk)
                rows.append(np.nonzero(hit)[0]); cols.append(order[pos[hit]])
    r, c = np.concatenate(rows), np.concatenate(cols)
    g = sparse.coo_matrix((np.ones(len(r), np.int8), (r, c)), shape=(len(key), len(key)))
    return csgraph.connected_components(g, directed=False)[1]


def group_table(x, y, z, comp):
    """Per group: its voxels' index range after sorting by group, so that a group's voxels can be sliced."""
    order = np.argsort(comp, kind="stable")
    cs = comp[order]
    starts = np.r_[0, np.nonzero(np.diff(cs))[0] + 1]
    ends = np.r_[starts[1:], len(cs)]
    return order, cs[starts], starts, ends


def cell_names(vols_seg_at, lab_objects, records):
    """Number of the cell under each hand mark votes for the name of that mark's presynaptic cell."""
    votes = {}
    for vid, seg_mode in lab_objects.items():
        rec = records.get(vid)
        if rec is None or seg_mode == 0:
            continue
        votes.setdefault(seg_mode, Counter())[rec["pre"]] += 1
    names, purity = {}, {}
    for seg, c in votes.items():
        nm, k = c.most_common(1)[0]
        names[seg], purity[seg] = nm, k / sum(c.values())
    return names, purity


def mode_nonzero(a):
    a = a[a > 0]
    if len(a) == 0:
        return 0
    v, c = np.unique(a, return_counts=True)
    return int(v[np.argmax(c)])


def shell_shares(vol, xs, ys, zs, pre_seg, k):
    """Share of cell voxels, by cell number, within k voxels in the plane of a group of voxels, in its sections and one either side."""
    x0, x1, y0, y1 = xs.min() - k, xs.max() + k + 1, ys.min() - k, ys.max() + k + 1
    z0, z1 = zs.min() - 1, zs.max() + 2
    seg, (ox, oy, oz) = vol.window("seg", x0, x1, y0, y1, z0, z1)
    mask = np.zeros(seg.shape, bool)
    mask[xs - ox, ys - oy, zs - oz] = True
    flat = mask.any(axis=2)
    yy, xx = np.ogrid[-k:k + 1, -k:k + 1]
    near2d = ndimage.binary_dilation(flat, structure=(xx * xx + yy * yy) <= k * k)
    zsec = np.zeros(seg.shape[2], bool)
    for zz in np.unique(zs - oz):
        zsec[max(zz - 1, 0):zz + 2] = True
    near = near2d[:, :, None] & zsec[None, None, :] & ~mask
    vals = seg[near]
    vals = vals[(vals > 0) & (vals != pre_seg)]
    if len(vals) == 0:
        return {}
    v, c = np.unique(vals, return_counts=True)
    return {int(a): float(b) / len(vals) for a, b in zip(v, c)}


def load_records():
    recs = json.loads((ROOT / "data/raw/witvliet2021-github/Dataset6_synapses.json").read_text())
    return {int(r["vast_id"]): r for r in recs}


class HandLookup:
    """Which hand marks does a group of voxels touch (within about two voxels in the plane, same section)?"""

    def __init__(self, hx, hy, hz, hv):
        self.by_cell = {}
        key = hx.astype(np.int64) // 3 + 1000 * (hy.astype(np.int64) // 3 + 1000 * hz.astype(np.int64))
        for k, v in zip(key.tolist(), hv.tolist()):
            self.by_cell.setdefault(k, set()).add(int(v))

    def touched(self, xs, ys, zs):
        got = set()
        base = xs.astype(np.int64) // 3 + 1000 * (ys.astype(np.int64) // 3 + 1000 * zs.astype(np.int64))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for k in np.unique(base + dx + 1000 * dy).tolist():
                    got |= self.by_cell.get(k, set())
        return got


def seg_at(vol, x, y, z):
    s = np.zeros(len(x), np.uint32)
    for zc in ZS:
        m = (z >= zc) & (z < zc + 16)
        if m.any():
            s[m] = vol._file(zc)["seg"][x[m], y[m], z[m] - zc]
    return s
