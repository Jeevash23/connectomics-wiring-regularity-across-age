# Type-level metadata of the paired cells. Never touches a split: uses info (types) and couple totals only.
import sys, collections, pathlib
STUDY = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(STUDY / "code"))
from p5 import platy as P
mate, info, left_out, meta, edges, types, sf1 = P.partners()
rows = P._couple_rows(mate, info, edges, types, sf1)
paired_types = collections.Counter(info[c]["type"] for c in mate if info[c]["side"] == "L")
cls = collections.Counter()
refs = collections.Counter()
print("type_ann name ncells_total pairs class reference")
for a, k in sorted(paired_types.items(), key=lambda kv: types[kv[0]][0]):
    nm, ncell, sk = types[a]
    if a in sf1.index:
        r = sf1.loc[a]; c = r["Sensory/inter/motor neuron"]; ref = r["reference"]
    else:
        c, ref = "NOT IN SF1", ""
    cls[c] += k
    refs["earlier" if isinstance(ref, str) and ref.strip() and ref.strip() != "this study" else "this study/empty"] += k
    print(a, nm, ncell, k, c, "|", ref)
print("pairs by class", dict(cls))
print("pairs by reference", dict(refs))
# couples n>=2 by sender class and receiver class (totals only)
cc = collections.Counter()
for r in rows:
    if r["autapse"] or r["n"] < 2: continue
    def c_of(a):
        return sf1.loc[a]["Sensory/inter/motor neuron"] if a in sf1.index else "non-neuronal/NA"
    cc[(c_of(info[r["pre"]]["type"]), c_of(info[r["post"]]["type"]))] += 1
print("couples n>=2 by (sender class, receiver class)")
for k, v in cc.most_common(): print(" ", k, v)
# how many clusters, couples per cluster distribution
cl = collections.Counter(r["cluster"] for r in rows if not r["autapse"] and r["n"] >= 2)
print("couples per cluster:", sorted(cl.values(), reverse=True))
# receivers: couples per receiving pair
rc = collections.Counter(info[r["post"]]["type"] for r in rows if not r["autapse"] and r["n"] >= 2)
print("couples per receiving type:", sorted(rc.values(), reverse=True)[:30], "n receiving types", len(rc))
# reference unique values
print("SF1 reference values (counts):")
for v, k in sf1["reference"].fillna("<empty>").value_counts().items(): print("  ", repr(v), k)
