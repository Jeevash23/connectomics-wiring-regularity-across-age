"""Machine scoring repeated on further animals: shared parts.

The same steps as code/c5/machine.py (Amendment 1), with the animal's grid passed in and with the
cell segmentation read block by block in the order of the sections, which is much faster. Nothing
here makes a couple or compares left with right.
"""
import json
import pathlib
from collections import Counter, OrderedDict

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse import csgraph

from . import animals as AN

ROOT = pathlib.Path(__file__).resolve().parents[2]


class Animal:
    def __init__(self, name, keep=3):
        self.a = AN.ANIMALS[name]
        self.dir = AN.folder(ROOT, self.a)
        self.nx, self.ny, self.z0, self.z1, self.zs = self.a["nx"], self.a["ny"], self.a["z0"], self.a["z1"], self.a["zs"]
        self.cache, self.keep = OrderedDict(), keep

    # ---- files
    def _seg(self, zc):
        if zc not in self.cache:
            with np.load(self.dir / f"z{zc:03d}.npz") as f:
                self.cache[zc] = f["seg"]
            while len(self.cache) > self.keep:
                self.cache.popitem(last=False)
        self.cache.move_to_end(zc)
        return self.cache[zc]

    def seg_window(self, x0, x1, y0, y1, z0, z1):
        x0, y0, z0 = max(x0, 0), max(y0, 0), max(z0, self.z0)
        x1, y1, z1 = min(x1, self.nx), min(y1, self.ny), min(z1, self.z1)
        out = np.zeros((x1 - x0, y1 - y0, z1 - z0), dtype=np.uint32)
        for zc in range(self.z0 + ((z0 - self.z0) // 16) * 16, z1, 16):
            a, b = max(z0, zc), min(z1, zc + 16)
            out[:, :, a - z0:b - z0] = self._seg(zc)[x0:x1, y0:y1, a - zc:b - zc]
        return out, (x0, y0, z0)

    def sparse_voxels(self, name, test):
        """Coordinates of all voxels of one volume that pass a test, with their values, and the cell number under each."""
        xs, ys, zs, vs, sg = [], [], [], [], []
        for zc in self.zs:
            with np.load(self.dir / f"z{zc:03d}.npz") as f:
                a, seg = f[name], f["seg"]
            idx = np.nonzero(test(a))
            xs.append(idx[0].astype(np.int32)); ys.append(idx[1].astype(np.int32)); zs.append((idx[2] + zc).astype(np.int32))
            vs.append(a[idx]); sg.append(seg[idx])
        return np.concatenate(xs), np.concatenate(ys), np.concatenate(zs), np.concatenate(vs), np.concatenate(sg)

    # ---- voxel groups
    def components(self, x, y, z):
        """Connected groups of voxels (touching by a face, an edge or a corner). Returns a group number per voxel."""
        NX, NY = self.nx, self.ny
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

    def shell_shares(self, xs, ys, zs, pre_seg, k):
        """Share of cell voxels, by cell number, within k voxels in the plane of a group of voxels, in its sections and one either side."""
        x0, x1, y0, y1 = xs.min() - k, xs.max() + k + 1, ys.min() - k, ys.max() + k + 1
        z0, z1 = zs.min() - 1, zs.max() + 2
        seg, (ox, oy, oz) = self.seg_window(x0, x1, y0, y1, z0, z1)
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

    def records(self):
        recs = json.loads(AN.records_file(ROOT, self.a).read_text())
        return {int(r["vast_id"]): r for r in recs}


def group_slices(comp):
    """Per group: its voxels' index range after sorting by group."""
    order = np.argsort(comp, kind="stable")
    cs = comp[order]
    starts = np.r_[0, np.nonzero(np.diff(cs))[0] + 1]
    ends = np.r_[starts[1:], len(cs)]
    return order, starts, ends


def cell_names(seg_of_mark, records):
    """The number of the cell under each hand mark votes for the name of that mark's presynaptic cell."""
    votes = {}
    for vid, seg_mode in seg_of_mark.items():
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


class HandLookup:
    """Which hand marks does a group of voxels touch (within about two reference voxels in the plane, same section)?"""

    def __init__(self, hx, hy, hz, hv, bin_):
        self.by_cell, self.bin = {}, bin_
        key = hx.astype(np.int64) // bin_ + 10000 * (hy.astype(np.int64) // bin_ + 10000 * hz.astype(np.int64))
        for k, v in zip(key.tolist(), hv.tolist()):
            self.by_cell.setdefault(k, set()).add(int(v))

    def touched(self, xs, ys, zs):
        got = set()
        base = xs.astype(np.int64) // self.bin + 10000 * (ys.astype(np.int64) // self.bin + 10000 * zs.astype(np.int64))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for k in np.unique(base + dx + 10000 * dy).tolist():
                    got |= self.by_cell.get(k, set())
        return got
