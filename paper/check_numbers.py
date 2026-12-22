"""Check every study number in the manuscript beside this script against the saved outputs.

Pass 1. Each entry reads a value from a saved output file, formats it as the manuscript does and checks
that the exact string appears in the manuscript.
Pass 2. Every decimal number, percentage and integer of 100 or more in the manuscript, outside headings and
the reference list, must be produced by an entry. A short list of years, interval settings and resampling
counts is allowed anywhere. Protocol settings (gate thresholds, grids searched, reaches) are allowed only in
the Methods and the appendices, so that a result cannot slip past as a setting.

    python -I check_numbers.py      (the script finds the folder that holds results/ by walking up from its own place)

Exit status 0 when every check passes, 1 otherwise. Reads only. Writes nothing.
"""
import json
import pathlib
import re
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "results").is_dir())
MS = (HERE / "manuscript.md").read_text(encoding="utf-8")
MINUS = "−"


def load(rel):
    return json.loads((ROOT / rel).read_text())


def f(x, k=2):
    return f"{x:.{k}f}".replace("-", MINUS)


def di(r, k=2):
    return f"{f(r['dispersion'], k)} ({f(r['interval'][0], k)} to {f(r['interval'][1], k)})"


def vi(r, k=2):
    return f"{f(r['value'], k)} ({f(r['interval'][0], k)} to {f(r['interval'][1], k)})"


def gi(r, k=2):
    return f"{f(r['difference'], k)} ({f(r['interval'][0], k)} to {f(r['interval'][1], k)})"


def rng(a, b, k=2):
    return f"{f(a, k)} to {f(b, k)}"


def pct(x, k=0):
    return f"{100 * x:.{k}f}%"


ENTRIES = []
# in-plane voxel size of each animal's grid, from the study's own list of animals
GRID = {a: f"{v['lab_nm']:g}" for a, v in runpy.run_path(str(ROOT / "code/c5x/animals.py"))["ANIMALS"].items()}


def add(src, what, s):
    ENTRIES.append((src, what, s))


# ---------------------------------------------------------------- discovery animals (exploratory)
S = "results/discovery_core.json"
DC = load(S)
lr = DC["left_right"]
for k in range(2, 9):
    x = lr[f"Dataset{k}"]
    n = lambda q: x[q].get("couples") or x[q].get("n_couples")
    add(S, f"Table 1 animal {k}", f"| {k} | {'adult' if k > 6 else str(x['age_hours']) + ' h'} | {di(x['core'])} | {n('core')} | {di(x['new'])} | {n('new')} |")
add(S, "Table 1, regular at every age", "In the seven later animals these connections were more regular than chance at every age" if all(lr[f"Dataset{k}"]["core"]["verdict"] == "more regular than chance" for k in range(2, 9)) else "NOT REGULAR AT EVERY AGE")
pa = DC["pooled_discovery_adults"]
add(S, "adults pooled, newborn", f"gave {di(pa['core'])} for the newborn's connections and {di(pa['new'])} for the others")
add(S, "adults pooled, matched gap", f"shrank to {gi(pa['new_minus_core_matched_totals'])}")
add(S, "animals 2 against 3", f"Animals 2 and 3 compared with each other gave {di(DC['between']['2-3']['core'])}")
add(S, "own sides of animals 2 and 3", f"({f(lr['Dataset2']['core']['dispersion'])} and {f(lr['Dataset3']['core']['dispersion'])})")
add(S, "adults against each other", f"two adults compared with each other gave {di(DC['between']['7-8']['core'])}")
add(S, "Table B1 first group ages", f"birth to {lr['Dataset3']['age_hours']} h" if lr["Dataset1"]["age_hours"] == 0 else "AGE OF DATASET 1 IS NOT 0")
add(S, "Table B1 second group ages", f"({lr['Dataset4']['age_hours']} to {lr['Dataset6']['age_hours']} h)")

# ---------------------------------------------------------------- stage A (prospective)
S = "results/stage_A.json"
A = load(S)
W, C, Y = (A["sources"][k] for k in ("White et al. 1986", "Cook et al. 2025", "Yim et al. 2024"))
an, ba = A["animals"], A["between_animals"]
add(S, "H1 and H2 overall", f"H1 and H2 are each {A['H1']['overall']}" if A["H1"]["overall"] == A["H2"]["overall"] else "H1 AND H2 DIFFER")
for lab, r, other in (("White et al. 1986, N2U and JSH", W["core"], W["new"]), ("N2U alone, adult", an["n2u_adult"]["core"], an["n2u_adult"]["new"]),
                      ("JSH alone, fourth larval stage", an["jsh_L4"]["core"], an["jsh_L4"]["new"]),
                      ("Cook et al. 2025, two *P. pacificus* adults", C["core"], C["new"]), ("Yim et al. 2024, *C. elegans* dauer", Y["core"], Y["new"])):
    add(S, f"Table 2 {lab}", f"| {lab} | ")
    add(S, f"Table 2 values {lab}", f"| {di(r)} | {r['n_couples']} | {r['verdict']} | {di(other)} |")
add(S, "abstract White", f"dispersion of {f(W['core']['dispersion'])} (95% interval {rng(*W['core']['interval'])})")
add(S, "White pooled in text", f"{di(W['core'])} over {W['core']['n_couples']} couples")
add(S, "White chance test", f"chance test of {f(W['core']['p_more_regular_than_chance'], 4)}")
add(S, "Pristionchus and dauer in text", f"{di(C['core'])} and the dauer gave {di(Y['core'])}")
add(S, "abstract Pristionchus", f"*Pristionchus pacificus* ({f(C['core']['dispersion'])})")
add(S, "abstract dauer", f"arrested larval stage ({f(Y['core']['dispersion'])})")
add(S, "White gap H2", f"gap of {gi(W['new_minus_core'])}")
add(S, "Pristionchus other connections", f"less regular than chance, at {di(C['new'])}")
add(S, "White matched gap", f"{gi(W['new_minus_core_matched_totals'])} for the White team")
for k in ("White et al. 1986", "Cook et al. 2025", "Yim et al. 2024"):
    m = A["sources"][k]["new_minus_core_matched_totals"]
    if not (m["interval"][0] <= 0 <= m["interval"][1]):
        add(S, f"matched gap of {k}", "MATCHED GAP EXCLUDES ZERO")
ev = (an["n2u_adult"]["core_two_sided_evenness"], an["jsh_L4"]["core_two_sided_evenness"])
same = f(ev[0]["ratio_to_chance"]) == f(ev[1]["ratio_to_chance"]) and f(ev[0]["p_more_even_than_chance"], 4) == f(ev[1]["p_more_even_than_chance"], 4)
add(S, "two-sided evenness, newborn's", f"({f(ev[0]['ratio_to_chance'])} in each animal, chance test {f(ev[0]['p_more_even_than_chance'], 4)})" if same else "EVENNESS DIFFERS")
eo = (an["n2u_adult"]["new_two_sided_evenness"], an["jsh_L4"]["new_two_sided_evenness"])
add(S, "two-sided evenness, others", f"({f(eo[0]['ratio_to_chance'])} in N2U and {f(eo[1]['ratio_to_chance'])} in JSH)" if all(e["p_more_even_than_chance"] <= 0.025 for e in eo) else "OTHERS NOT MORE EVEN")
add(S, "JSH against N2U", f"the newborn's connections gave {di(ba['jsh_L4_vs_n2u_adult']['core'])}")
add(S, "N2U against adults 7 and 8", f"N2U against the two discovery adults gave {di(ba['n2u_adult_vs_witvliet_7']['core'])} and {di(ba['n2u_adult_vs_witvliet_8']['core'])}")
add(S, "JSH against animal 6", f"JSH against discovery animal 6 gave {di(ba['jsh_L4_vs_witvliet_6_L3']['core'])}")
add(S, "dauer against animal 6", f"the dauer against animal 6 gave {di(ba['dauer_vs_witvliet_6_L3']['core'])}")
cross = [ba[k]["core"]["verdict"] for k in ("n2u_adult_vs_witvliet_7", "n2u_adult_vs_witvliet_8", "jsh_L4_vs_witvliet_6_L3", "dauer_vs_witvliet_6_L3")]
add(S, "cross-team verdicts", "at chance or looser" if all(v != "more regular than chance" for v in cross) else "A CROSS-TEAM PAIR IS REGULAR")
add(S, "Pristionchus 14 against 15", f"gave {f(ba['pristionchus_s14_vs_s15']['core']['dispersion'])}, also looser")
add(S, "adult minus larva, White", f"the adult minus the larva gave {gi(A['adult_minus_L4_core'])}")
for team, key in (("White et al. 1986", "White et al. 1986"), ("Cook et al. 2025", "Cook et al. 2025"), ("Yim et al. 2024", "Yim et al. 2024")):
    r = A["sources"][key]
    add(S, f"Table 4 H1 {team}", f"| {team} | {di(r['core'])} | {r['H1']} |")
    add(S, f"Table 4 H2 {team}", f"| {team} | gap {gi(r['new_minus_core'])} | {r['H2']} |")
add(S, "upper end of the White interval", f"(0.78 and" if f(W["core"]["interval"][1]) == "0.78" else "WHITE UPPER END DIFFERS")

S = "results/structure_gate.json"
SG = load(S)
add(S, "Pristionchus synapses of the two series", f"holds {SG['pristionchus_s15_adult']['synapses']:,} synapses against {SG['pristionchus_s14_adult']['synapses']:,} in the first")

S = "results/simulated_controls.json"
P6 = load(S)["S6_power_H1"]
add(S, "power, couples", f"with {round(P6['couples_350_truth_0.6']['mean_couples_with_total_at_least_2'])} couples on average")
add(S, "power at 0.6 and 0.75", f"in {pct(P6['couples_350_truth_0.6']['share_more_regular'])} of sets and one of 0.75 in {pct(P6['couples_350_truth_0.75']['share_more_regular'])}")
S8 = load(S)["S8_LIMIT_merged_synapses"]
add(S, "merging simulation", f"merging turned a chance truth into {f(S8['merge_prob_0.3']['mean_dispersion'])} or {f(S8['merge_prob_0.6']['mean_dispersion'])}")

# ---------------------------------------------------------------- Amendment 1 and post hoc on Dataset 6
S = "results/machine/test.json"
MT = load(S)
add(S, "A1 control", f"gave {di(MT['control_hand_synapses_machine_naming_and_partners']['core'])}")
add(S, "A1 machine", f"{di(MT['machine']['core'])} over {MT['machine']['core']['n_couples']} couples")
add(S, "A1 expected range", f"({rng(*MT['benchmark_real_regularity_seen_through_the_detector']['range'])})")
add(S, "A1 reading", f"By the frozen rule the reading was \"{MT['M1']['reading']}\"")
add(S, "Table 3 D6 first cut", f"| Dataset 6 | {di(MT['machine']['core'])} | {MT['machine']['core']['n_couples']} | {MT['machine']['core']['verdict']} |")
add(S, "limits, first machine count", f"which read {f(MT['machine']['core']['dispersion'])} just above a range ending at 0.92")
add(S, "Table 4 M1", f"| Dataset 6 | {di(MT['machine']['core'])} | {MT['M1']['reading']} |")
S = "results/machine/calibration.json"
CA = load(S)
c2 = CA["detector_settings_chosen"]["on_second_half"]
add(S, "A1 hand marks found", f"{pct(c2['share_of_hand_marks_found'])} of {c2['hand_marks']} hand-marked synapses")
add(S, "A1 objects on a mark", f"{pct(c2['share_of_machine_synapses_on_a_mark'])} of its objects")
add(S, "Table B2 Dataset 6 first cut", f"| Dataset 6 | {GRID['dataset6']} | {CA['detector_settings_chosen']['threshold']}, {CA['detector_settings_chosen']['minimum_size']}, *k* {CA['partner_rule_chosen']['k']}, *f* {CA['partner_rule_chosen']['f']} |")
pur = [CA["hand_marks"]["mean_purity_of_a_cell_name"]] + [load(f"results/machine2/calibration_{a}.json")["gates"]["mean_purity_of_a_cell_name"]["value"] for a in ("dataset2", "dataset3", "dataset4", "dataset5", "dataset8")]
add("results/machine*/calibration*.json", "name purity", f"(mean name purity {f(min(pur), 1)})" if min(pur) == 1.0 else "PURITY BELOW 1")
S = "results/posthoc/found_marks_dataset6.json"
PH1 = load(S)
add(S, "found marks Dataset 6", f"still regular, at {f(PH1['found_marks']['dispersion'])}, where")
add(S, "blind uniform Dataset 6", f"would give {rng(*PH1['blind_detector']['uniform']['range'])}")
S = "results/machine2/units_dataset6.json"
U6 = load(S)
add(S, "pieces per found mark, first cut", f"touched by {f(U6['amendment_1_units_at_their_chosen_setting']['second_half']['machine_synapses_per_found_hand_mark'])} machine objects on average")
add(S, "pieces per found mark, joined", f"with {f(U6['settings_chosen']['on_second_half']['machine_synapses_per_found_hand_mark'])} objects for each found hand mark")
S = "results/posthoc/joined_units_dataset6.json"
J6 = load(S)["animals"]["dataset6"]["joined"]["core"]
add(S, "joined Dataset 6", f"joined count gave {di(J6)}")
add(S, "Table 3 D6 joined", f"| Dataset 6 | {di(J6)} | {J6['n_couples']} | {J6['verdict']} |")

# ---------------------------------------------------------------- Amendment 2
S = "results/machine2/test.json"
MT2 = load(S)
lo = MT2["left_out"]
g4 = lo["joined"]["dataset4"]["share_of_machine_partners_in_the_table"]
g8 = lo["first_cut"]["dataset8"]["share_of_hand_marks_found"]
add(S, "Dataset 4 gate", f"authors' table for joined objects ({f(g4['value'], 3)} where {f(g4['needs_at_least'])} was needed)")
add(S, "Dataset 8 gate", f"hand marks found for the count as first cut ({f(g8['value'], 3)} where {f(g8['needs_at_least'])} was needed)")
add(S, "U2 animals", "used joined objects in Datasets 2, 3, 5 and 8" if MT2["U2"]["animals"] == ["dataset2", "dataset3", "dataset5", "dataset8"] else "U2 ANIMALS DIFFER")
pj, pf, pe = MT2["pooled"]["joined"], MT2["pooled"]["first_cut"], MT2["pooled"]["every_animal_whatever_the_gates"]
add(S, "abstract U2", f"a set of four animals of the same series, three of them also in the second failed test, gave {di(pj['joined']['core'])}" if (len(MT2["U2"]["animals"]) == 4 and len(set(MT2["U2"]["animals"]) & set(MT2["M2"]["animals"])) == 3) else "U2 COUNT DIFFERS")
add(S, "U2", f"gave {di(pj['joined']['core'])} over {pj['joined']['core']['n_couples']} couples, {pj['joined']['core']['verdict']} with a chance test of {f(pj['joined']['core']['p_more_regular_than_chance'], 4)}")
add(S, "U2 control", f"control passed at {di(pj['control']['core'])}" if MT2["U2"]["control_passes"] else "U2 CONTROL FAILED")
add(S, "U2 reading", f"The frozen reading for U2 is \"{MT2['U2']['reading']}\"")
add(S, "M2", f"The count as first cut (M2) gave {di(pf['machine']['core'])}, at chance, which the frozen rule reads as \"{MT2['M2']['reading']}\"")
add(S, "F2", f"(F2) gave {di(pf['hand_marks_found']['core'])}")
add(S, "F2 reading", f"the frozen reading is \"{MT2['F2']['reading']}\"")
bl = MT2["found_marks_against_a_blind_detector"]["pooled"]["blind_detector"]
add(S, "F2 blind range at one rate", f"blind pick of marks at one rate ({rng(*bl['uniform']['range'])})")
add(S, "F2 blind range by size", f"weighted by size gives {rng(*bl['by size']['range'])}, where a pick at one rate gives {rng(*bl['uniform']['range'])}")
add(S, "all five whatever the gates", f"gave {di(pe['joined']['core'])} with joined objects")
add(S, "U2 expected range", f"seen through the detector ({rng(*MT2['U2']['benchmark']['range'])})")
add(S, "Dataset 5 alone", f"Dataset 5 gave {di(MT2['animals']['dataset5']['joined']['core'])}")
n_reg = sum(MT2["animals"][a]["joined"]["core"]["verdict"] == "more regular than chance" for a in MT2["U2"]["animals"])
add(S, "U2 animals alone", {2: "two", 3: "three", 4: "four"}[n_reg] + " of the four U2 animals were more regular than chance")
r3, r8 = MT2["animals"]["dataset3"], MT2["animals"]["dataset8"]
b3, b8 = r3["joined_benchmark_real_regularity_seen_through_the_detector"]["range"], r8["joined_benchmark_real_regularity_seen_through_the_detector"]["range"]
below = [a for a in MT2["U2"]["animals"] if MT2["animals"][a]["joined"]["core"]["dispersion"] < MT2["animals"][a]["joined_benchmark_real_regularity_seen_through_the_detector"]["range"][0]]
add(S, "animals below their own range", f"Two lay below their own expected ranges, Dataset 3 at {f(r3['joined']['core']['dispersion'])} against {rng(*b3)} and Dataset 8 at {f(r8['joined']['core']['dispersion'])} against {rng(*b8)}" if below == ["dataset3", "dataset8"] else "BELOW-RANGE ANIMALS DIFFER")
add(S, "Dataset 3 hand value", f"as low as its hand value ({f(r3['hand']['core']['dispersion'])})")
add("results/machine2/units_dataset3.json", "Dataset 3 share found", f"finds only {pct(load('results/machine2/units_dataset3.json')['settings_chosen']['on_second_half']['share_of_hand_marks_found'])} of its marks")
for key, lab in (("hand", "Hand counts of the same animals (discovery data)"), ("control", "Control, hand marks with machine naming and partners"),
                 ("joined", "U2, joined machine objects (prospective)"), ("joined_on_a_mark", "Joined objects on a hand mark"),
                 ("joined_off_any_mark", "Joined objects on no hand mark (secondary analysis named in advance)")):
    c = pj[key]["core"]
    add(S, f"Table 3 {lab}", f"| {lab} | Datasets 2, 3, 5, 8 | {di(c)} | {c['n_couples']} | {c['verdict']} |")
for key, lab in (("machine", "M2, machine objects as first cut (prospective)"), ("hand_marks_found", "F2, hand marks the detector finds (prospective)")):
    c = pf[key]["core"]
    add(S, f"Table 3 {lab}", f"| {lab} | Datasets 2, 3, 4, 5 | {di(c)} | {c['n_couples']} | {c['verdict']} |")
add(S, "Table 4 M2", f"| Datasets 2, 3, 4, 5 | {di(pf['machine']['core'])} | {MT2['M2']['reading']} |")
add(S, "Table 4 F2", f"| Datasets 2, 3, 4, 5 | {di(pf['hand_marks_found']['core'])} | {MT2['F2']['reading']} |")
add(S, "Table 4 U2", f"| Datasets 2, 3, 5, 8 | {di(pj['joined']['core'])} | {MT2['U2']['reading']} |")
add(S, "upper end of the U2 interval", f"(0.78 and {f(pj['joined']['core']['interval'][1])})")
per, two, square, widest = [], [], [], True
for a in ("dataset2", "dataset3", "dataset4", "dataset5", "dataset6", "dataset8"):
    u = load(f"results/machine2/units_{a}.json")
    ch = u["settings_chosen"]
    ds = sorted({int(re.search(r"_d_(\d+)_", k).group(1)) for k in u["settings_tried"]})
    gs = sorted({int(re.search(r"_g_(\d+)_", k).group(1)) for k in u["settings_tried"]})
    widest &= ch["d"] == max(ds) and ch["g"] == max(gs)
    if a in MT2["U2"]["animals"]:
        h = ch["on_second_half"]
        per.append(h["machine_synapses_per_found_hand_mark"])
        two.append((h["share_of_machine_synapses_on_a_mark"] - h["share_of_machine_synapses_on_exactly_one_mark"]) / h["share_of_machine_synapses_on_a_mark"])
        square.append(ch["d"] * load(f"results/machine2/calibration_{a}.json")["grid"]["lab_nm"])
    if a != "dataset6":
        cal = load(f"results/machine2/calibration_{a}.json")
        dc, pr = cal["detector_settings_chosen"], cal["partner_rule_chosen"]
        add(f"results/machine2/calibration_{a}.json", f"Table B2 first cut {a}", f"| Dataset {a[-1]} | {GRID[a]} | {dc['threshold']}, {dc['minimum_size']}, *k* {pr['k']}, *f* {pr['f']} |")
    pr2 = u["partner_rule_chosen"]
    add(f"results/machine2/units_{a}.json", f"Table B2 joined {a}", f"| {ch['threshold']}, *d* {ch['d']}, *g* {ch['g']}, {ch['minimum_size']}, *k* {pr2['k']}, *f* {pr2['f']} |")
SRC = "results/machine2/units_dataset{2,3,5,8}.json"
add(SRC, "joined objects per found mark", f"with {rng(min(per), max(per))} joined objects for each found hand mark")
add(SRC, "joined objects on two or more marks", f"but {pct(min(two))} to {pct(max(two))} of joined objects on a mark span two or more marks")
add(SRC, "limits, same share", f"in {pct(min(two))} to {pct(max(two))} of cases")
add(SRC + " and calibration grids", "chosen squares in nm", f"chosen squares were {min(square):.0f} to {max(square):.0f} nm")
add("results/machine2/units_dataset*.json", "widest settings chosen everywhere", "in every animal the largest square and the largest section gap on offer were chosen" if widest else "NOT THE WIDEST EVERYWHERE")

# ---------------------------------------------------------------- Amendment 5, contact
S = "results/contact2/test.json"
A5 = load(S)
gt = A5["gates_recomputed_on_these_counts"]
add(S, "reliability range", f"reliability of the contact share was {rng(min(v['reliability'] for v in gt.values()), max(v['reliability'] for v in gt.values()))}")
add(S, "coverage range", f"and {rng(min(v['coverage'] for v in gt.values()), max(v['coverage'] for v in gt.values()))} of the newborn's couples")
add(S, "animals", "The test used Datasets 2, 3, 4, 5 and 8" if A5["animals"] == ["dataset2", "dataset3", "dataset4", "dataset5", "dataset8"] and all(v["passes_all"] for v in gt.values()) else "ANIMALS DIFFER")
bs, nb, rd = A5["benchmark_scaled"], A5["primary"]["newborn"], A5["reading"]
add(S, "benchmark B1", f"benchmark slope of {f(bs['benchmark_newborn_B1'])}")
add(S, "slope b", f"Over {nb['couples']:,} couples of the newborn's connections the slope was {vi(nb['b'])}, or {vi(bs['b_newborn_over_benchmark'])} of the benchmark")
add(S, "abstract, slope over benchmark", f"at about {f(bs['b_newborn_over_benchmark']['value'])} of proportional following")
add(S, "C1 bar and upper end", f"Its bar, half of the benchmark, was a slope of {f(rd['half_of_B1'], 3)}, and the upper end of the slope's interval was {f(nb['b']['interval'][1], 3)}")
add(S, "C2 holds, C1 does not", "C2 holds. C1 does not." if (rd["C2_interval_above_0"] and not rd["C1_interval_below_half_B1"]) else "READING DIFFERS")
add(S, "frozen reading", f"The frozen reading is \"{rd['reading']}\"")
add(S, "Table 4 contact", f"slope {vi(nb['b'])}, bar {f(rd['half_of_B1'], 3)} |")
add(S, "others over benchmark", f"at {vi(bs['b_other_over_benchmark'])} of their own benchmark, a difference of {vi(bs['S3_scaled_other_minus_newborn'])}")
s1 = A5["S1_newborn_b_over_B1_minus_gamma"]
add(S, "S1", f"was not confirmed, at {vi(s1)}" if s1["interval"][1] >= 0 else "S1 CONFIRMED")
s4 = A5["S4_newborn_dispersion"]
add(S, "S4", f"a dispersion of {vi(s4['equal_split'])} against an equal split and {vi(s4['split_in_proportion_to_contact'])} against a split by contact, a difference of {vi(s4['contact_minus_equal'])}")
s5 = A5["S5_robustness"]
add(S, "authors' table", f"the slope was {vi(s5['authors_table_same_couples']['b_newborn'])}")
add(S, "reaches", f"With reaches of 49 and 141 nm the slope was {f(s5['reach_49_nm']['b_newborn']['value'])} and {f(s5['reach_141_nm']['b_newborn']['value'])}. With 18 nm it was {vi(s5['reach_18_nm']['b_newborn'])}")
_g = load("results/contact2/v3/gates.json")["animals"]
_open = [a for a in A5["animals"] if 2 * s5["reach_18_nm"]["reach_voxels"][a] * float(GRID[a]) < _g[a]["measure"]["gap_median_nm"]]
add("results/contact2/v3/gates.json", "gaps left open at 18 nm", "In three of the five animals it leaves more than half of the gaps between cells open" if len(_open) == 3 else f"GAPS OPEN IN {_open}")
add(S, "both variants end below the bar", "Both of these intervals end below the bar of the test." if max(s5['reach_18_nm']['b_newborn']['interval'][1], s5['without_top_5_percent_leverage']['b_newborn']['interval'][1]) < rd['half_of_B1'] else "A VARIANT IS NOT BELOW THE BAR")
_hn = [load("results/contact2/v3/gates.json")["animals"][a]["names_hidden_check_right"] for a in A5["animals"]]
add("results/contact2/v3/gates.json", "hidden names", f"{pct(min(_hn))} to {pct(max(_hn))} in each animal were recovered correctly")
add(S, "leverage", f"most leverage it was {vi(s5['without_top_5_percent_leverage']['b_newborn'])}")
add(S, "corrected", f"do not share, the slope was {vi(A5['S6_corrected_for_attenuation']['newborn']['b_over_reliability_upper_bound'])}")

# ---------------------------------------------------------------- exploratory looks
S = "results/exploratory/contact_dataset6.json"
q4 = load(S)["newborn_connections"]["Q4_by_third_of_synapse_density_low_to_high"]
add(S, "packing thirds", f"they gave {f(q4[0]['dispersion_equal_split'])}, {f(q4[1]['dispersion_equal_split'])} and {f(q4[2]['dispersion_equal_split'])}, from the sparsest third to the densest, regular in every third" if q4[2]["dispersion_equal_split"] == min(t["dispersion_equal_split"] for t in q4) and all(t["interval"][1] < 1 for t in q4) else "A THIRD IS NOT REGULAR")
S = "results/genes/dev_ceiling.json"
GC = load(S)
add(S, "tightness stable", f"with a gap of {vi(GC['L1_gap_loose_minus_tight_in_the_other_set'])}")
add(S, "shuffle share", f"the gap lay at the top {pct(GC['L2_shuffled_inside_strata_of_newborn_and_strength']['share_of_shuffles_at_or_above_seen'])} of shuffles")

# ---------------------------------------------------------------- dauer, post hoc
S = "results/posthoc/dauer_units.json"
DAU = load(S)
add(S, "dauer public table", f"repeats the dispersion of {di(DAU['U2_dispersion_from_the_public_table']['newborn_connections'])}")
nr = DAU["U3_share_of_active_zones_with_a_neighbour_within_2_sections_same_sending_cell_and_a_shared_partner"]
add(S, "neighbours within 50 voxels", f"Only {pct(nr['50'], 1)} of active zones")
add(S, "neighbours within 100 voxels", f"and {pct(nr['100'], 1)} within 100 voxels")
U4 = DAU["U4_joined"]
add(S, "joined 2 sections 100 voxels", f"left the reading at chance ({f(U4['sections_2_voxels_100']['newborn_connections']['dispersion'])})")
m10, m18 = U4["sections_2_voxels_200"], U4["sections_4_voxels_200"]
add(S, "wider joining", f"within 4 sections and 200 voxels, moved it to {f(m10['newborn_connections']['dispersion'])} and {di(m18['newborn_connections'])}")
add(S, "merging shares and values", f"joining that cut the number of synapses by {pct(1 - m10['units_per_active_zone'])} and {pct(1 - m18['units_per_active_zone'])} moved a count at {f(DAU['U2_dispersion_from_the_public_table']['newborn_connections']['dispersion'])} to {f(m10['newborn_connections']['dispersion'])} and {f(m18['newborn_connections']['dispersion'])}")
add(S, "limits, about 0.8", "to about 0.8" if round(m18["newborn_connections"]["dispersion"], 1) == 0.8 and round(m10["newborn_connections"]["dispersion"], 1) <= 0.9 else "NOT ABOUT 0.8")
S = "results/posthoc/size_balance.json"
SB = load(S)["animals"]
dau = [v["size_imbalance"] for v in SB["dauer_221021"]["thirds"].values()]
ref = [[SB[a]["thirds"][t]["size_imbalance"] for a in ("dataset5", "dataset6", "dataset8")] for t in SB["dauer_221021"]["thirds"]]
above = all(d > max(r) for d, r in zip(dau, ref))
add(S, "dauer above the three named animals", "less even than the three discovery animals it named (Datasets 5, 6 and 8) in every third of size" if above else "DAUER NOT ABOVE IN EVERY THIRD")
add(S, "dauer size imbalance", f"{f(dau[0], 3)}, {f(dau[1], 3)} and {f(dau[2], 3)} from the weakest to the strongest third")
d3 = SB["dataset3"]["thirds"]["strongest third"]["size_imbalance"]
add(S, "Dataset 3 strongest third", f"did not exceed Dataset 3 ({f(d3, 3)})" if d3 > dau[2] else "DATASET 3 BELOW THE DAUER")

# ---------------------------------------------------------------- Platynereis (prospective) and post hoc
S = "results/platynereis/test.json"
P = load(S)
m, fu, d = P["main_set"]["sender_type_clusters"], P["full_set"]["sender_type_clusters"], P["descriptive"]
add(S, "pairs", f"which gave {P['structure']['pairs']} pairs")
add(S, "main set", f"Over {m['n_couples']} couples the dispersion was {di(m)}, {m['verdict']}")
add(S, "full set", f"full set of {fu['n_couples']} couples, which adds the pairs the published graph left out, gave {di(fu)}")
add(S, "one copy empty", f"empty in {f(m['one_copy_empty_observed'])} of couples where chance expects {f(m['one_copy_empty_expected'])}")
add(S, "frozen reading", f"\"{P['reading']['reading']}\"")
add(S, "first copy share", f"held {f(d['share_of_first_copy_all_couples'])} of the synapses")
add(S, "cell totals", f"with a dispersion of {f(d['diagnostic_cell_totals_main_set']['dispersion_of_cell_totals'])} for the totals")
add(S, "Table 4 P1", f"| *Platynereis* larva | {di(m)} | {P['reading']['reading'][0].lower() + P['reading']['reading'][1:].rstrip('.')} |")
S = "results/platynereis/posthoc/cell_completeness.json"
CC = load(S)
ra = CC["reading"]["all"]
add(S, "model value and chance range", f"looser than chance ({f(ra['real_full_model'])}, against {rng(*ra['calibrated_chance_range'])} when the model holds)" if ra["reading"] == "still looser" else "READING DIFFERS")
add(S, "model reads near 2.5", f"reads near {f(CC['Q3_calibration']['counts_at_chance']['all']['median'], 1)} even when it is true")
add(S, "regular truth range", f"a regular truth at 0.6 gives {rng(*CC['Q3_calibration']['regular_at_0.6']['all']['middle_95'])}")

# ---------------------------------------------------------------- floor (exploratory, post hoc), version 2
S = "results/posthoc/floor_v2.json"
FL = load(S)["sources"]
rows = (("Witvliet 1 to 3 (the three youngest)", "Witvliet animals 1 to 3 (birth to 8 h)"), ("Witvliet 4 to 6 (older larvae)", "Witvliet animals 4 to 6 (16 to 27 h)"),
        ("Witvliet 7 and 8 (adults)", "Witvliet animals 7 and 8 (adults)"), ("White, JSH and N2U", "White et al., JSH and N2U"),
        ("Pristionchus adults", "*P. pacificus* adults"), ("Dauer", "*C. elegans* dauer"))
for key, lab in rows:
    r = FL[key]
    add(S, f"Table B1 {lab}", f"| {lab} | {r['couples']} | {vi(r['floor_a'])} | {vi(r['fixed_extra_b'])} |")
_low = [FL[k]["fixed_extra_b"]["interval"][0] > 0 for k, _ in rows]
add(S, "extra b above 0", "above 0 in every group, and its interval lies above 0 in the three groups of the discovery series and includes 0 in the other three" if _low == [True] * 3 + [False] * 3 and all(FL[k]["fixed_extra_b"]["value"] > 0 for k, _ in rows) else "EXTRA B DIFFERS")
y, ad = FL["Witvliet 1 to 3 (the three youngest)"]["floor_a"], FL["Witvliet 7 and 8 (adults)"]["floor_a"]
add(S, "floor in text", f"goes from {f(y['value'])} in the first three animals to {f(ad['value'])} in the adults")
add(S, "intervals meet at their edges", "with intervals that meet at their edges" if abs(y["interval"][1] - ad["interval"][0]) < 0.03 else "INTERVALS DO NOT MEET")

# ---------------------------------------------------------------- quoted number from a reference (checked against the saved extract)
S = "sources/papers/durbin1987/EXTRACT.md"
# the saved extract of the thesis is not part of the public release. Where it is absent the entry is kept and marked.
DURBIN = (ROOT / S).read_text(encoding="utf-8") if (ROOT / S).exists() else None
add(S if DURBIN is not None else S + " (not in this copy, checked in the study)", "Durbin, homologous pairs",
    "tested 391 homologous pairs" if (DURBIN is None or "391 pairs" in DURBIN) else "391 NOT IN THE EXTRACT")

# ---------------------------------------------------------------- times (Appendix A)
for rel, key, lab in (("frozen_digests.json", "frozen_at", "protocol frozen"), ("results/stage_A.json", "run_at", "stage A run"),
                      ("frozen_amendment1.json", "frozen_at", "A1 frozen"), ("results/machine/test.json", "run_at", "A1 run"),
                      ("frozen_amendment2_run1.json", "frozen_at", "A2 first freeze"), ("results/machine2/test.json", "run_at", "A2 run"),
                      ("frozen_amendment6.json", "frozen_at", "A6 frozen"), ("results/platynereis/test.json", "run_at", "A6 run"),
                      ("frozen_amendment5.json", "frozen_at", "A5 frozen"), ("results/contact2/test.json", "run_at", "A5 run")):
    t = load(rel)[key]
    add(rel, lab, t[:19] if t.endswith("+0530") else "TIME ZONE IS NOT +0530")
add("frozen_amendment2.json", "A2 second freeze", f"again {load('frozen_amendment2.json')['frozen_at'][11:19]}")
order = MS.index("| Amendment 6,") < MS.index("| Amendment 5,")
add("frozen_amendment5.json and frozen_amendment6.json", "time order", "in the order the tests ran" if order and load("frozen_amendment6.json")["frozen_at"] < load("frozen_amendment5.json")["frozen_at"] else "ORDER WRONG")

# ---------------------------------------------------------------- pass 1
bad = 0
print(f"{'':5}{'source':52} {'what':42} expected string")
for src, what, s in ENTRIES:
    ok = s in MS
    bad += not ok
    print(f"{'ok  ' if ok else 'MISS'} {src:52} {what:42} {s}")

# ---------------------------------------------------------------- pass 2
body = MS.split("\n## References")[0] + "\n" + (MS.split("## Appendix A")[1] if "## Appendix A" in MS else "")
methods_start = "## 4. Methods"
NUM = re.compile(r"(?<![\w.])−?\d[\d,]*(?:\.\d+)?%?")
covered = {t.rstrip(",") for _, _, s in ENTRIES for t in NUM.findall(s)}      # whole numbers produced by entries, not substrings
ANYWHERE = {"0.025": "verdict threshold", "95%": "interval level", "2,000": "resamples and draws", "2.5": "percentile", "97.5": "percentile",
            "1986": "year", "1987": "year", "2015": "year", "2017": "year", "2018": "year", "2019": "year", "2021": "year", "2024": "year", "2025": "year", "2026": "year", "10.5281": "Zenodo DOI prefix (version 7)"}
METHODS_ONLY = {"0.70": "control bar", "0.80": "gate and second bar", "0.95": "gate", "0.30": "gate", "0.50": "gate", "0.90": "gate", "0.85": "gate",
                "0.5": "threshold searched", "5.12": "grid of Dataset 2", "1.28": "stored voxel of Dataset 2", "1.536": "stored voxel of Dataset 6", "0.7": "threshold searched", "0.1": "f searched", "0.2": "f searched", "0.3": "f searched",
                "6.144": "grid of Dataset 6", "1.0": "name purity (covered by an entry)", "200": "benchmark draws", "141": "reach", "100": "voxels or couples of a gate",
                "500": "distance of the count-unit gate", "2001": "smallest chance test, 1/2001"}
unexplained = []
in_methods = False
for ln in body.splitlines():
    if ln.startswith("## "):
        in_methods = ln.startswith(methods_start) or ln.startswith("## Appendix") or ln.startswith("## Data and code")
    if ln.startswith("#") or ln.startswith("Draft for the author"):
        continue
    for tok in NUM.findall(re.sub(r"\b[Ss]ections? \d+\.\d+", "", ln)):
        t = tok.rstrip(",")
        if "." not in t and "%" not in t and int(t.replace(",", "").replace(MINUS, "-")) < 100:
            continue
        if t in covered or t in ANYWHERE or (in_methods and t in METHODS_ONLY):
            continue
        unexplained.append((t, ln[:70]))
print()
print("pass 2. numbers not produced by an entry and not an allowed setting:")
for t, ln in unexplained:
    print(f"   {t:10} in: {ln}")
if not unexplained:
    print("   none")
print(f"entries checked {len(ENTRIES)}, missing {bad}, unexplained numbers {len(unexplained)}")
sys.exit(1 if (bad or unexplained) else 0)
