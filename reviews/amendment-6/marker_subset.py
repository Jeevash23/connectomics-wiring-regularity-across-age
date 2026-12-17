# How many couples (n>=2) have both ends in types identified by something other than wiring? Totals only.
import sys, pathlib, collections, re
STUDY = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(STUDY / "code"))
from p5 import platy as P
mate, info, _, _, edges, types, sf1 = P.partners()
rows = P._couple_rows(mate, info, edges, types, sf1)
def phen(a):
    if a not in sf1.index: return ""
    v = sf1.loc[a]["transmitter phenotype"]; return "" if not isinstance(v, str) else v
def cls(a): return sf1.loc[a]["Sensory/inter/motor neuron"] if a in sf1.index else "?"
def marker(a):
    toks = re.sub(r"dense cored vesicles|clear synaptic vesicles", "", phen(a)).strip()
    return bool(toks)
def nonwiring(a):
    c = cls(a)
    return c == "Sensory neuron" or c in ("muscle", "gland cell", "glia cell") or marker(a)
cnt = collections.Counter()
for r in rows:
    if r["autapse"] or r["n"] < 2: continue
    a, b = info[r["pre"]]["type"], info[r["post"]]["type"]
    cnt[(nonwiring(a), nonwiring(b))] += 1
print("couples n>=2 by (sender non-wiring-identified, receiver non-wiring-identified):", dict(cnt))
print("phenotypes of paired types:", collections.Counter(phen(info[c]["type"]) for c in mate if info[c]["side"] == "L").most_common(30))
