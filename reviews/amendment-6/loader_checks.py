# Structural checks of the loader. No split is computed or printed.
import sys, collections, pathlib, re
STUDY = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(STUDY / "code"))
from p5 import platy as P
mate, info, left_out, meta, edges, types, sf1 = P.partners()
ann = P.read_annotations()
# 1. double-listed skeletons: would their groups have been pairs?
member = collections.defaultdict(list)
for a, (_, _, sk) in types.items():
    for s in sk: member[s].append(a)
dbl = {s: a for s, a in member.items() if len(a) > 1}
print("double-listed:", {s: (a, sorted(x for x in ann.get(s, ()) if x in P.SEGMENTS or x in ('left_side','right_side'))) for s, a in dbl.items()})
for s, al in dbl.items():
    for a in al:
        segs = [x for x in ann.get(s, ()) if x in P.SEGMENTS]
        for c in mate:
            if info[c]["type"] == a and segs and info[c]["segment"] == segs[0]:
                print("  pair exists in group", a, segs[0], "that double-listed cell", s, "would have joined:", c, info[c]["side"])
# 2. disagreeing types among paired cells
dis = [s for s in mate if any(P.TYPE_RE.fullmatch(x) for x in ann.get(s, ())) and info[s]["type"] not in ann.get(s, ())]
print("paired cells whose annotation type differs from the table:", [(s, info[s]["type"], sorted(x for x in ann[s] if P.TYPE_RE.fullmatch(x))) for s in dis])
# 3. G2 tokens that do not match any SF1 type name
names = set(sf1["name of cell type"].astype(str))
unk = collections.Counter()
for col in ["postsynaptic partners (<10 synapses)", "presynaptic partners (<10 synapses)"]:
    for v in sf1[col].dropna():
        for tok in str(v).split():
            if tok not in names: unk[tok] += 1
print("partner tokens not equal to a SF1 type name:", dict(unk))
print("SF1 type names with spaces:", [n for n in names if " " in n])
# 4. graph nodes that are typed cells vs fragments; how many nodes are typed
nodes, _, _ = P.read_graph()
typed = set(member)
print("graph nodes", len(nodes), "typed among them", len(nodes & typed))
# 5. Are any paired cells non-neuronal? which types
nn = collections.Counter(info[c]["type_name"] for c in mate if "non_neuronal" in info[c]["type"])
print("non-neuronal paired cells by type:", dict(nn))
# 6. annotation vocabulary hints: any 'reviewed'-like or tracing-status annotations on paired cells
voc = collections.Counter()
for c in mate:
    for x in ann.get(c, ()):
        voc[x] += 1
cand = {k: v for k, v in voc.items() if re.search(r"review|complete|incomplete|fragment|immature|asym|uncertain|todo|check|traced|left_|right_|mirror|pair", k, re.I)}
print("tracing-status-like annotations on paired cells:", cand)
print("most common annotations on paired cells:", voc.most_common(60))
