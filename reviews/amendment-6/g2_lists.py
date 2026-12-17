# What do the SF1 partner lists mean? Type-level totals pooled over BOTH sides (no left-right comparison).
import sys, pathlib, collections
import numpy as np
STUDY = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(STUDY / "code"))
from p5 import platy as P
mate, info, _, _, edges, types, sf1 = P.partners()
ty = {}
for a, (nm, _, sk) in types.items():
    for s in sk: ty.setdefault(s, set()).add(a)
name = {a: sf1.loc[a]["name of cell type"] for a in types if a in sf1.index}
pool = collections.Counter()
for (i, j), w in edges.items():
    for a in ty.get(i, ()):
        for b in ty.get(j, ()):
            pool[(a, b)] += w
inlist, notlist = [], []
rank_listed = []
for a in name:
    lst = set(str(sf1.loc[a]["postsynaptic partners (<10 synapses)"]).split()) if isinstance(sf1.loc[a]["postsynaptic partners (<10 synapses)"], str) else set()
    outs = sorted(((w, b) for (x, b), w in pool.items() if x == a), reverse=True)
    for r, (w, b) in enumerate(outs):
        (inlist if name.get(b) in lst else notlist).append(w)
        if name.get(b) in lst: rank_listed.append(r)
inlist, notlist = np.array(inlist), np.array(notlist)
print("type->type pooled synapses, partner listed: n=%d min=%d median=%d" % (len(inlist), inlist.min(), np.median(inlist)))
print("not listed: n=%d max=%d median=%d; not listed with >=10: %d" % (len(notlist), notlist.max(), np.median(notlist), (notlist >= 10).sum()))
print("listed partners with pooled <10:", (inlist < 10).sum())
print("rank of listed partners among a type's outputs (0=strongest):", collections.Counter(min(r, 10) for r in rank_listed))
