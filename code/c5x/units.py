"""Machine synapses with joined pieces.

The detector's output in one section is often not connected to its output for the same synapse in the
next section, so a synapse that runs through several sections is cut into pieces. Here pieces that lie
in the same cell are joined when they have voxels in the same or neighbouring squares of side d voxels,
in sections at most g apart. With d = 0 nothing is joined and the units are those of Amendment 1.
Nothing here knows cell names or left and right.
"""
import numpy as np
from scipy import sparse
from scipy.sparse import csgraph

from . import vol as V


def pieces(an, thr):
    """Voxels at or above the threshold, their connected pieces and the cell under most of each piece."""
    x, y, z, v, seg = an.sparse_voxels("prob", lambda q: q >= int(round(thr * 255)))
    comp = an.components(x, y, z)
    order, starts, ends = V.group_slices(comp)
    cell = np.zeros(len(starts), np.int64)
    for i, (s, e) in enumerate(zip(starts, ends)):
        cell[comp[order[s]]] = V.mode_nonzero(seg[order[s:e]])
    return {"x": x, "y": y, "z": z, "seg": seg, "comp": comp, "cell": cell}


def join(an, p, d, g):
    """A unit number for every voxel. Pieces of one cell are joined across neighbouring squares and sections."""
    comp, cell = p["comp"], p["cell"]
    if d == 0:
        return comp
    BX, BY = an.nx // d + 4, an.ny // d + 4
    key = (p["x"] // d + 1).astype(np.int64) + BX * ((p["y"] // d + 1).astype(np.int64) + BY * p["z"].astype(np.int64))
    pair = np.unique(key * (len(cell) + 1) + comp)                 # one entry per (square, piece)
    keys, objs = pair // (len(cell) + 1), pair % (len(cell) + 1)
    rows, cols = [], []
    for dz in range(0, g + 1):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dz == 0 and (dy, dx) < (0, 0):
                    continue
                nk = keys + dx + BX * (dy + BY * dz)
                lo, hi = np.searchsorted(keys, nk, "left"), np.searchsorted(keys, nk, "right")
                cnt = hi - lo
                if cnt.sum() == 0:
                    continue
                ii = np.repeat(np.arange(len(keys)), cnt)
                jj = np.repeat(lo, cnt) + (np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt))
                a, b = objs[ii], objs[jj]
                ok = (a != b) & (cell[a] == cell[b]) & (cell[a] != 0)
                rows.append(a[ok]); cols.append(b[ok])
    r, c = (np.concatenate(rows), np.concatenate(cols)) if rows else (np.zeros(0, np.int64), np.zeros(0, np.int64))
    gph = sparse.coo_matrix((np.ones(len(r), np.int8), (r, c)), shape=(len(cell), len(cell)))
    return csgraph.connected_components(gph, directed=False)[1][comp]


def units(p, unit, size):
    """Index arrays of the voxels of every unit of at least `size` voxels, in the order of the sections."""
    order, starts, ends = V.group_slices(unit)
    out = [order[s:e] for s, e in zip(starts, ends) if e - s >= size]
    out.sort(key=lambda sel: int(p["z"][sel].min()))
    return out
