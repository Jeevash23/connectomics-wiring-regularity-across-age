# The authors' own pairing annotations on paired cells, against the loader's mate. Names and annotations only.
import sys, collections, pathlib, re, csv
STUDY = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(STUDY / "code"))
from p5 import platy as P
mate, info, left_out, meta, edges, types, sf1 = P.partners()
ann = P.read_annotations()
# skeleton names: with_soma_all_annot.txt columns?
with open(STUDY / P.FILES["annot"]) as f:
    r = csv.reader(f, delimiter="\t"); hdr = next(r); first = [next(r) for _ in range(3)]
print("annot header", hdr, first)
names = {}
with open(STUDY / P.FILES["annot"]) as f:
    r = csv.reader(f, delimiter="\t"); next(r)
    for row in r:
        if len(row) > 3: names[row[1]] = row[0] if not row[0].isdigit() else row[3]
for c in sorted(mate, key=lambda c: info[c]["type_name"]):
    pa = sorted(x for x in ann.get(c, ()) if re.search(r"pair|unpaired", x))
    if pa:
        m = mate[c]
        print(info[c]["type_name"], info[c]["side"], info[c]["segment"], c, names.get(c), "| mate", m, names.get(m), "|", pa, "| mate's:", sorted(x for x in ann.get(m, ()) if re.search(r'pair|unpaired', x)))
