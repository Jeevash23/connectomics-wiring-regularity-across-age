"""Write REPORT.md from the saved outputs. Every number in the report is formatted here from a JSON file.

  python -I code/make_report.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
A = json.loads((ROOT / "results/stage_A.json").read_text())
DC = json.loads((ROOT / "results/discovery_core.json").read_text())
SB = json.loads((ROOT / "results/posthoc/size_balance.json").read_text())
FZ = json.loads((ROOT / "frozen_digests.json").read_text())


def _load(rel):
    f = ROOT / rel
    return json.loads(f.read_text()) if f.exists() else None


MT = _load("results/machine/test.json")            # Amendment 1, once it has run
CAL = _load("results/machine/calibration.json")
FZ1 = _load("frozen_amendment1.json")
import sys  # noqa: E402
PREVIEW = sys.argv[sys.argv.index("--preview") + 1] if "--preview" in sys.argv else None      # layout check on another Amendment 2 file
MT2 = _load(PREVIEW or "results/machine2/test.json")          # Amendment 2, once it has run
FZ2 = _load("frozen_amendment2.json")
FZ2A = _load("frozen_amendment2_run1.json")      # the record of the first freeze, when a first run stopped with an error
BILL = _load("results/machine2/compute_cost_total.json")       # the total only; the itemised billing record is not released
# the night of 29 to 30 November: two more prospective tests and one post hoc check (added after their results, DECISIONS items 117 to 121)
A5 = _load("results/contact2/test.json")
A6 = _load("results/platynereis/test.json")
FZ5 = _load("frozen_amendment5.json")
FZ6 = _load("frozen_amendment6.json")
DAU = _load("results/posthoc/dauer_units.json")
CM = _load("results/exploratory/contact_measure/analysis.json")
GD1 = _load("results/genes/dev_ceiling.json")
GD3 = _load("results/genes/dev_scores.json")

NAMES = {"n2u_adult": "N2U, adult", "jsh_L4": "JSH, L4", "pristionchus_s14_adult": "Pristionchus 14, adult",
         "pristionchus_s15_adult": "Pristionchus 15, adult", "dauer": "Dauer"}
TEAM_NOTE = {"White et al. 1986": "C. elegans, by hand", "Cook et al. 2025": "Pristionchus pacificus, by hand", "Yim et al. 2024": "C. elegans dauer, by a trained network"}


def d(r):
    return f"{r['dispersion']:.2f} ({r['interval'][0]:.2f} to {r['interval'][1]:.2f})" if "dispersion" in r else "too few"


def g(c):
    return f"{c['difference']:+.2f} ({c['interval'][0]:+.2f} to {c['interval'][1]:+.2f})" if c else "too few"


def pc(v):
    return f"{100 * v:.0f}%"


def machine_section(w, T, n):
    """Amendment 1. Every number comes from results/machine/test.json and calibration.json."""
    hm, ch, pr = CAL["hand_marks"], CAL["detector_settings_chosen"], CAL["partner_rule_chosen"]
    ms, st = T["machine_synapses"], T["settings"]
    rows = (("hand_counts", "The authors' hand counts (known before, discovery data)"),
            ("control_hand_synapses_machine_naming_and_partners", "Control. Hand synapses with machine naming and partners"),
            ("machine", "Machine synapses"),
            ("machine_touching_a_hand_mark", "Machine synapses that touch a hand mark"),
            ("machine_not_touching_a_hand_mark", "Machine synapses that touch no hand mark"))
    w(f"## {n}. Amendment 1. The same worm scored again by machine (prospective for the machine counts)\n")
    w(f"**Why.** The test above left two readings standing. This experiment attacks one of them. A worm whose hand counts show the regular core was scored again by a program that cannot see cell names, the wiring diagram or the other side. The amendment was frozen at {FZ1['frozen_at']} and the test ran once at {T['run_at']}.\n")
    w("**The animal.** Witvliet Dataset 6, a third-stage larva. It is a discovery animal for the hand counts, so this is not a new independent animal. Its machine counts had never been made, so a prediction about them could fail.\n")
    w("**What was done.**")
    w("- **Detector.** The published network that found the dauer's synapses, with its published weights and no retraining, run over the whole nerve ring of the public image stack.")
    w(f"- **Settings.** Chosen by agreement with the hand marks on the first half of the sections. A machine synapse is a connected group of at least {st['minimum_size']} voxels at or above {st['threshold']}. On the second half, which played no part in the choice, the detector finds {pc(ch['on_second_half']['share_of_hand_marks_found'])} of the {ch['on_second_half']['hand_marks']} hand-marked synapses, and {pc(ch['on_second_half']['share_of_machine_synapses_on_a_mark'])} of its synapses in named cells touch a hand mark.")
    w(f"- **Names.** The public segmentation gives cells numbers. A number takes the name carried by the hand marks inside that cell. {hm['cells_named']} cells were named and no cell had marks of two names.")
    w(f"- **Partners.** The named neurons that hold at least {pc(st['f'])} of the cell voxels within {st['k']} voxels of the synapse. On the second half {pc(pr['on_second_half']['share_of_machine_partners_in_the_table'])} of the partners this rule gives are in the authors' table, and it finds {pc(pr['on_second_half']['share_of_table_partners_found'])} of the table's partners.")
    w("- **No step before the test compared left with right.** The test code was first run with every split replaced by a coin flip.\n")
    w(f"**Machine synapses.** {ms['groups']:,} in the block, {ms['in_a_named_neuron']:,} of them in a named neuron, of which {ms['touching_a_hand_mark']:,} touch a hand mark. They give {T['machine']['connections']:,} connections and {T['machine']['synapses']:,} synapse-partner counts, against {T['hand_counts']['connections']:,} and {T['hand_counts']['synapses']:,} by hand.\n")
    w("| Counts | Newborn's connections | Couples | Chance test | Verdict | Other connections |")
    w("| --- | --- | --- | --- | --- | --- |")
    for k, lab in rows:
        c = T[k]["core"]
        pv = f"{c['p_more_regular_than_chance']:.4f}" if "p_more_regular_than_chance" in c else "–"
        w(f"| {lab} | {d(c)} | {c['n_couples']} | {pv} | {c['verdict']} | {d(T[k]['new'])} |")
    w("\n1 is chance, and lower is more regular. The chance test is the share of simulated chance splits at least as regular as the data.\n")
    cc = T["control_hand_synapses_machine_naming_and_partners"]["core"]
    w(f"**The control that had to pass.** Hand synapses put through the machine's naming and partner steps must still read as regular, at 0.70 or below. They give {d(cc)}, {cc['verdict']}. The control {'passes' if T['control_passes'] else 'does not pass'}.\n")
    bm = T["benchmark_real_regularity_seen_through_the_detector"]
    w(f"**What a real regularity should look like through this detector.** The hand counts were degraded 2,000 times by the detector's measured errors ({pc(bm['share_found'])} of synapses found, {bm['false_per_true_found']:.2f} false synapses for every true one found). The middle 95% of the results runs from {bm['range'][0]:.2f} to {bm['range'][1]:.2f}, with {bm['middle']:.2f} in the middle. Chance is 1.\n")
    m1 = T["M1"]
    w(f"**M1, by the reading fixed in advance.** The machine counts give {d(T['machine']['core'])} for the newborn's connections, {m1['machine_verdict']}. The reading is \"{m1['reading']}\".\n")
    w("**Secondary, descriptive.**\n")
    w("| Counts | Gap, other minus newborn's | Gap with matched totals | Evenness of two-sided couples, newborn's | Its chance test |")
    w("| --- | --- | --- | --- | --- |")
    for k, lab in rows:
        e = T[k]["core_two_sided_evenness"]
        ev, ep = (f"{e['ratio_to_chance']:.2f}", f"{e['p_more_even_than_chance']:.4f}") if "ratio_to_chance" in e else ("too few", "–")
        w(f"| {lab} | {g(T[k].get('new_minus_core'))} | {g(T[k].get('new_minus_core_matched_totals'))} | {ev} | {ep} |")
    w("\n**By size of the connection, newborn's connections.**\n")
    w("| Counts | 2 | 3 to 4 | 5 to 8 | 9 to 16 | 17 to 64 |")
    w("| --- | --- | --- | --- | --- | --- |")
    for k, lab in rows[:3]:
        bt = T[k]["core"].get("by_total", {})
        w(f"| {lab} | " + " | ".join(f"{bt[q]['dispersion']:.2f}" if q in bt else "–" for q in ("2-2", "3-4", "5-8", "9-16", "17-64")) + " |")
    th = T["machine_size_imbalance_by_third"]
    hd = SB["animals"]["dataset6"]["thirds"]
    if all(v is not None for v in th.values()):
        w("\n**Summed size in place of number.** The squared relative difference in summed synapse size between the copies, for the newborn's connections with both copies present, in thirds of total size. Lower is more even. The two rows use different size units and different sets of couples, so they are a loose comparison.\n")
        w("| Counts | Weakest third | Middle third | Strongest third |")
        w("| --- | --- | --- | --- |")
        w("| Machine synapses | " + " | ".join(f"{th[q]:.3f}" for q in ("weakest", "middle", "strongest")) + " |")
        w("| Hand marks of the same animal (post hoc analysis of section 5) | " + " | ".join(f"{v['size_imbalance']:.3f}" for v in hd.values()) + " |")
    w("")


KIND_LABELS = (("hand", "The authors' hand counts (known before, discovery data)"),
               ("control", "Control. Hand marks with machine naming and partners"),
               ("hand_marks_found", "F2. Hand marks that the detector finds"),
               ("machine", "M2. Machine synapses as first cut"),
               ("joined", "U2. Machine synapses with joined pieces"),
               ("joined_on_a_mark", "Joined machine synapses that touch a hand mark"),
               ("joined_off_any_mark", "Joined machine synapses that touch no hand mark"),
               ("machine_off_any_mark", "Machine synapses as first cut that touch no hand mark"))
PH1 = _load("results/posthoc/found_marks_dataset6.json")
PH2 = _load("results/posthoc/dev_units_dataset6.json")
PH3 = _load("results/posthoc/joined_units_dataset6.json")
U6 = _load("results/machine2/units_dataset6.json")


def pv(c):
    return f"{c['p_more_regular_than_chance']:.4f}" if "p_more_regular_than_chance" in c else "–"


def rows_of(w, block, kinds=KIND_LABELS):
    w("| Counts | Newborn's connections | Couples | Chance test | Verdict | Other connections |")
    w("| --- | --- | --- | --- | --- | --- |")
    for k, lab in kinds:
        if k in block:
            c = block[k]["core"]
            w(f"| {lab} | {d(c)} | {c['n_couples']} | {pv(c)} | {c['verdict']} | {d(block[k]['new'])} |")


def posthoc6_section(w, n):
    """After Amendment 1, on Dataset 6. Post hoc. Numbers from results/posthoc/ and results/machine2/units_dataset6.json."""
    st = PH2["steps"]
    k = list(st)
    bd = PH1["blind_detector"]
    r6 = PH3["animals"]["dataset6"]
    ch = U6["settings_chosen"]
    w(f"## {n}. Why the machine count failed, and a fair count (post hoc, Dataset 6)\n")
    w("Everything in this section was done after the test of Amendment 1 and on the same animal. It is post hoc.\n")
    w(f"**Do the hand marks the detector finds keep the regularity?** The question and its reading were written before the analysis ran. The detector touches {pc(PH1['share_found'])} of the control's hand marks. Counted as hand marks, the found ones give {PH1['found_marks']['dispersion']:.2f} for the newborn's connections. A detector that picked marks blindly at one rate would give {bd['uniform']['range'][0]:.2f} to {bd['uniform']['range'][1]:.2f}. So the synapses the detector sees are regular. Its choice of synapses is not what removes the regularity.\n")
    w("**Where is the regularity lost?** A trace of the steps from hand marks to machine synapses.\n")
    w("| Step | Newborn's connections | Couples |")
    w("| --- | --- | --- |")
    labs = ("All hand marks, counted as hand marks", "Found hand marks, counted as hand marks", "Found hand marks, with the machine's partners",
            "Machine synapses on a mark, with the hand marks' partners", "Machine synapses on a mark, with the machine's partners")
    for key, lab in zip(k[:5], labs):
        w(f"| {lab} | {st[key]['dispersion']:.2f} | {st[key]['couples']} |")
    pm = PH2["machine_synapses_per_found_hand_mark"]
    tot = sum(pm.values())
    w(f"\nThe partner calls change little. The loss comes when machine synapses are counted in place of hand marks. Of {tot:,} found hand marks, {pm['1']} are touched by one machine synapse, {pm['2']} by two, {pm['3']} by three and {pm['4']} by four or more. A machine synapse spans {PH2['sections_spanned_by_a_machine_synapse_mean']:.1f} sections on average. The program cuts a synapse that runs through several sections into pieces and counts each piece. The benchmark of Amendment 1 assumed one machine synapse for each synapse found, so its range was too low and the reading \"points to hand scoring\" does not bear weight.\n")
    old = U6["amendment_1_units_at_their_chosen_setting"]["second_half"]
    w(f"**A count with joined pieces.** Pieces in the same cell are joined when they lie in the same or neighbouring squares of a set size, in sections at most a set number apart. The rule was written down before any joined count was compared between left and right. Its settings were chosen by how nearly one machine synapse matches one hand mark, a number that knows nothing of sides. In this animal the choice was a threshold of {ch['threshold']}, squares of {ch['d']} voxels and sections up to {ch['g']} apart. A found hand mark is then touched by {ch['on_second_half']['machine_synapses_per_found_hand_mark']:.2f} machine synapses on average, where it was {old['machine_synapses_per_found_hand_mark']:.2f}.\n")
    r6 = {**r6, "control": MT["control_hand_synapses_machine_naming_and_partners"], "machine": MT["machine"]}      # the frozen test's own values for these two rows
    rows_of(w, r6, (("control", "Control. Hand marks with machine naming and partners"), ("hand_marks_found", "Hand marks that the detector finds"),
                    ("machine", "Machine synapses as first cut (the test of Amendment 1)"), ("joined", "Machine synapses with joined pieces"),
                    ("joined_on_a_mark", "Joined machine synapses that touch a hand mark"), ("joined_off_any_mark", "Joined machine synapses that touch no hand mark")))
    bj = r6["joined_benchmark_real_regularity_seen_through_the_detector"]["range"]
    w(f"\nWith joined pieces the machine counts of this animal are more regular than chance, and they lie inside the range expected for a real regularity ({bj[0]:.2f} to {bj[1]:.2f}). The idea of joining pieces came after a failed result, on this animal. That is why the five further animals of Amendment 2 matter.\n")


GATE_LABELS = {"mean_purity_of_a_cell_name": "purity of a cell name", "share_of_hand_marks_found": "hand marks found",
               "share_of_machine_synapses_on_a_mark": "machine synapses on a mark", "share_of_machine_partners_in_the_table": "partners in the authors' table"}
FIRST_KINDS = (("hand", "The authors' hand counts (known before, discovery data)"),
               ("control", "Control. Hand marks with machine naming and partners"),
               ("hand_marks_found", "F2. Hand marks that the detector finds"),
               ("machine", "M2. Machine synapses as first cut"),
               ("machine_on_a_mark", "First-cut machine synapses that touch a hand mark"),
               ("machine_off_any_mark", "First-cut machine synapses that touch no hand mark"))
JOINED_KINDS = (("hand", "The authors' hand counts (known before, discovery data)"),
                ("control", "Control. Hand marks with machine naming and partners"),
                ("joined", "U2. Machine synapses with joined pieces"),
                ("joined_on_a_mark", "Joined machine synapses that touch a hand mark"),
                ("joined_off_any_mark", "Joined machine synapses that touch no hand mark"))


def listed(names):
    k = [a[-1] for a in names]
    return k[0] if len(k) == 1 else ", ".join(k[:-1]) + " and " + k[-1]


def failed(gates):
    return ", ".join(f"{GATE_LABELS[q]} {v['value']:.3f} where the gate needs {v['needs_at_least']:.2f}" for q, v in gates.items() if not v["passes"])


def machine2_section(w, T, n):
    """Amendment 2. Every number comes from results/machine2/test.json and the calibration files."""
    names = list(T["animals"])
    cals = {a: _load(f"results/machine2/calibration_{a}.json") for a in names}
    ucals = {a: _load(f"results/machine2/units_{a}.json") for a in names}
    age = lambda a: DC["left_right"][f"Dataset{a[-1]}"]["age_hours"]
    m2, f2, u2, P = T["M2"], T["F2"], T["U2"], T["pooled"]
    w(f"## {n}. Amendment 2. Five more worms scored again by machine (prospective for the machine counts)\n")
    w(f"**Why.** One animal cannot carry this question. Five more discovery animals have the same public volumes. The plan for them was written while the test of Amendment 1 was still running. Two tests were added after that result and before any left and right split of a new animal existed. The amendment was frozen at {(FZ2A or FZ2)['frozen_at'] if FZ2 else '(not yet frozen)'}." + (f" A first run stopped with a programming error before any value was written, printed or seen. One lookup in the code was corrected under a dated note, the files were frozen again at {FZ2['frozen_at']} and the test was run again from the start." if FZ2A and FZ2 else "") + f" The result comes from the run of {T['run_at']}.\n")
    w("**The three tests.**")
    w("- **M2, as first written.** Machine synapses as first cut are more regular than chance. After Dataset 6 this was expected to fail for the cutting reason, and the amendment says so before the test.")
    w("- **F2, added.** The hand marks the detector finds are more regular than chance, and not less regular than a blind pick of marks.")
    w("- **U2, added.** Machine synapses with joined pieces are more regular than chance. The amendment names this the fair machine test of the question.\n")
    w("**The gates.** An animal enters a test only if four gates hold for that test's machine synapses. The values are from the second half of each animal's sections, which played no part in choosing its settings.\n")
    w("| Animal (age in hours) | Machine synapses | Hand marks found | Machine synapses on a mark | Partners in the authors' table | Passes | Machine synapses for each found hand mark |")
    w("| --- | --- | --- | --- | --- | --- | --- |")
    for a in names:
        c, u = cals[a], ucals[a]
        ch = u["settings_chosen"]
        per = (u["amendment_1_units_at_their_chosen_setting"]["second_half"]["machine_synapses_per_found_hand_mark"], ch["on_second_half"]["machine_synapses_per_found_hand_mark"])
        for lab, gt, ok, pp in (("First cut", c["gates"], c["usable"], per[0]), (f"Joined (threshold {ch['threshold']}, squares of {ch['d']} voxels, {ch['g']} sections)", u["gates"], u["usable"], per[1])):
            w(f"| {a[-1]} ({age(a)}) | {lab} | {gt['share_of_hand_marks_found']['value']:.3f} | {gt['share_of_machine_synapses_on_a_mark']['value']:.3f} | {gt['share_of_machine_partners_in_the_table']['value']:.3f} | {'yes' if ok else '**no**'} | {pp:.2f} |")
    lo = T["left_out"]
    w(f"\n**Which animals enter which test.** The gates were applied as written, test by test, and the lists were fixed in the amendment before any left and right split of a new animal existed. M2 and F2 use Datasets {listed(m2['animals'])}. U2 uses Datasets {listed(u2['animals'])}." +
      "".join(f" Dataset {a[-1]} is left out of M2 and F2 ({failed(gt)})." for a, gt in lo["first_cut"].items()) +
      "".join(f" Dataset {a[-1]} is left out of U2 ({failed(gt)})." for a, gt in lo["joined"].items()) + "\n")
    w("1 is chance, and lower is more regular. Animals are pooled as the protocol pools the animals of one team.\n")
    if "first_cut" in P:
        pf = P["first_cut"]
        w(f"**M2 and F2, pooled over Datasets {listed(m2['animals'])}.**\n")
        rows_of(w, pf, FIRST_KINDS)
        cc, bm = pf["control"]["core"], m2["benchmark"]
        w(f"\n- **The control that had to pass.** Hand marks through the machine's naming and partner steps give {d(cc)}, {cc['verdict']}. The control {'passes' if m2['control_passes'] else 'does not pass'}.")
        w(f"- **M2.** Machine synapses as first cut give {d(pf['machine']['core'])}, {m2['machine_verdict']}. The range expected for a real regularity, on the assumption of one machine synapse for each synapse found, is {bm['range'][0]:.2f} to {bm['range'][1]:.2f}. The reading by the rule is \"{m2['reading']}\".")
        if "found_marks_against_a_blind_detector" in T:
            bl = T["found_marks_against_a_blind_detector"]["pooled"]["blind_detector"]
            w(f"- **F2.** The hand marks the detector finds give {d(pf['hand_marks_found']['core'])}, {f2['found_verdict']}. A blind pick of marks at one rate would give {bl['uniform']['range'][0]:.2f} to {bl['uniform']['range'][1]:.2f}. Blind picks that follow region, size or both would give {bl['by region']['range'][0]:.2f} to {bl['by region']['range'][1]:.2f}, {bl['by size']['range'][0]:.2f} to {bl['by size']['range'][1]:.2f} and {bl['by region and size']['range'][0]:.2f} to {bl['by region and size']['range'][1]:.2f}. The reading by the rule is \"{f2['reading']}\".")
        w("")
    else:
        w("**M2 and F2.** Fewer than two animals passed the gates for first-cut synapses, so they could not be run.\n")
    if "joined" in P:
        pj = P["joined"]
        w(f"**U2, pooled over Datasets {listed(u2['animals'])}.**\n")
        rows_of(w, pj, JOINED_KINDS)
        cc, bj = pj["control"]["core"], u2["benchmark"]
        w(f"\n- **The control that had to pass.** For these animals it gives {d(cc)}, {cc['verdict']}. The control {'passes' if u2['control_passes'] else 'does not pass'}.")
        w(f"- **U2.** Machine synapses with joined pieces give {d(pj['joined']['core'])}, {u2['joined_verdict']}, with a chance test of {pv(pj['joined']['core'])}. The range expected for a real regularity is {bj['range'][0]:.2f} to {bj['range'][1]:.2f}. The reading by the rule is \"{u2['reading']}\".")
        off = pj["joined_off_any_mark"]["core"]
        w(f"- **The named secondary.** If annotators had left real synapses unmarked on the fuller side, machine synapses on no hand mark would pile up on one side and read as less regular than chance. With joined pieces they give {d(off)}, {off.get('verdict', 'too few couples')}.")
        # the two bullets below were added after the result (DECISIONS item 70). They change no reading.
        if u2.get("joined_dispersion") is not None and u2["joined_dispersion"] < bj["range"][0] and "found_marks_against_a_blind_detector" in T:
            bl = T["found_marks_against_a_blind_detector"]["pooled"]["blind_detector"]
            w(f"- **The value is below the expected range (noted after the result).** The benchmark thins the hand counts at one rate and adds false synapses by chance. The machine count is more regular than that. F2 suggests the reason. The detector finds the larger marks more often. In the animals of F2 a blind pick of marks by size gives {bl['by size']['range'][0]:.2f} to {bl['by size']['range'][1]:.2f}, where a pick at one rate gives {bl['uniform']['range'][0]:.2f} to {bl['uniform']['range'][1]:.2f}. So the benchmark was too cautious. The rule does not use the benchmark when the verdict is \"more regular than chance\".")
        lo, hi, a, b = coarseness(u2["animals"])
        w(f"- **How coarse the joined count is (from the calibration files of before the test, added to the report after the result).** Merging neighbouring synapses into one can make counts look regular. The joined machine synapses are about as fine as the hand marks. On the second half of the sections each found hand mark has {lo:.2f} to {hi:.2f} joined machine synapses, animal by animal. Of the joined machine synapses that touch a mark, {a:.0f}% to {b:.0f}% touch two or more marks. On balance the joined count is no coarser than the hand count. That does not clear it, because joining merges some neighbouring synapses while it splits others, and merging lowers the dispersion." + merging_note() + " A regularity made by merging that both counts share is not ruled out either.")
        w("")
    else:
        w("**U2.** Fewer than two animals passed the gates for joined synapses, so U2 could not be run.\n")
    w("**Each animal alone (descriptive).** An animal that failed a gate for a kind of count is marked with a star in that column.\n")
    w("| Animal (age in hours) | Hand counts | Control | Found hand marks | Machine, first cut | Machine, joined | Joined, couples | Joined, chance test | Expected if real, joined |")
    w("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for a in names:
        r = T["animals"][a]
        s1, s2 = ("" if r["passes_the_gates"]["first_cut"] else " *"), ("" if r["passes_the_gates"]["joined"] else " *")
        bb = r["joined_benchmark_real_regularity_seen_through_the_detector"]["range"]
        w(f"| {a[-1]} ({age(a)}) | {d(r['hand']['core'])} | {d(r['control']['core'])} | {d(r['hand_marks_found']['core'])}{s1} | {d(r['machine']['core'])}{s1} | {d(r['joined']['core'])}{s2} | {r['joined']['core']['n_couples']} | {pv(r['joined']['core'])} | {bb[0]:.2f} to {bb[1]:.2f} |")
    if "every_animal_whatever_the_gates" in P:
        w("\n**All five animals whatever the gates (descriptive).** This shows whether leaving an animal out changes the picture.\n")
        rows_of(w, P["every_animal_whatever_the_gates"])
    if "secondary_pooled_with_dataset6" in T:
        s6 = T["secondary_pooled_with_dataset6"]
        w("\n**With Dataset 6 added (descriptive, because Dataset 6 was the development animal).**\n")
        rows_of(w, {**{k: v for k, v in s6["first_cut"].items() if k in ("hand_marks_found", "machine")}, **{k: v for k, v in s6["joined"].items() if k.startswith("joined")}},
                (("hand_marks_found", f"Hand marks that the detector finds, Datasets {listed(sorted(m2['animals'] + ['dataset6']))}"), ("machine", f"Machine synapses as first cut, Datasets {listed(sorted(m2['animals'] + ['dataset6']))}"),
                 ("joined", f"Machine synapses with joined pieces, Datasets {listed(sorted(u2['animals'] + ['dataset6']))}"), ("joined_off_any_mark", f"Joined machine synapses that touch no hand mark, Datasets {listed(sorted(u2['animals'] + ['dataset6']))}")))
    w("\n**The gap between the two groups with joined machine synapses, each animal (descriptive).**\n")
    w("| Animal | Joined, other minus newborn's | With matched totals | Hand, other minus newborn's |")
    w("| --- | --- | --- | --- |")
    for a in names:
        r = T["animals"][a]
        w(f"| {a[-1]} | {g(r['joined'].get('new_minus_core'))} | {g(r['joined'].get('new_minus_core_matched_totals'))} | {g(r['hand'].get('new_minus_core'))} |")
    w("")


PASS, HAND, UNDEC = "the regularity does not depend on hand scoring", "the result points to hand scoring", "undecided"
F_OK, F_LOST = "the marks the detector confirms are regular", "the marks the detector confirms have lost the regularity"


def merging_note():
    """How much merging can lower a dispersion, from the post hoc check of the dauer. Empty if that check is absent."""
    if not DAU:
        return ""
    a, b = DAU["U4_joined"]["sections_2_voxels_200"], DAU["U4_joined"]["sections_4_voxels_200"]
    base = DAU["U2_dispersion_from_the_public_table"]["newborn_connections"]["dispersion"]
    return (f" In the dauer, whose published synapses are whole, joining that merged {100 * (1 - a['units_per_active_zone']):.0f}% and {100 * (1 - b['units_per_active_zone']):.0f}% of them "
            f"moved a count at {base:.2f} to {a['newborn_connections']['dispersion']:.2f} and {b['newborn_connections']['dispersion']:.2f}. "
            "So part of the regularity of the joined machine count may come from merging, and this experiment cannot say how large a part.")


def coarseness(animals):
    """How fine the joined machine synapses are against the hand marks, from the calibration files (second half of the sections)."""
    per, two = [], []
    for a in animals:
        h = _load(f"results/machine2/units_{a}.json")["settings_chosen"]["on_second_half"]
        per.append(h["machine_synapses_per_found_hand_mark"])
        two.append(100 * (h["share_of_machine_synapses_on_a_mark"] - h["share_of_machine_synapses_on_exactly_one_mark"]) / h["share_of_machine_synapses_on_a_mark"])
    return min(per), max(per), min(two), max(two)


def u2_line():
    """One sentence on the fair machine test, chosen by the reading that the frozen rule returned. Written before the result existed."""
    u2 = MT2["U2"]
    r = u2.get("reading")
    k = len(u2["animals"])
    if r is None:
        return "Too few animals passed the gates for the joined count, so the fair machine test could not be run."
    val = f"{u2['joined_dispersion']:.2f} ({u2['joined_interval'][0]:.2f} to {u2['joined_interval'][1]:.2f})"
    rng_ = f"{u2['benchmark']['range'][0]:.2f} to {u2['benchmark']['range'][1]:.2f}"
    if r == PASS:
        return f"With whole synapses the machine counts of {k} further animals give {val}, more regular than chance. A real regularity was expected to read in the range {rng_}."
    if r == HAND:
        return f"With whole synapses the machine counts of {k} further animals give {val}, not told apart from chance and above the range a real regularity would give ({rng_})."
    if r == UNDEC:
        return f"With whole synapses the machine counts of {k} further animals give {val}, {u2['joined_verdict']}. A real regularity was expected to read in the range {rng_}. By the rule fixed in advance this is undecided."
    return f"The control did not pass for the {k} further animals, so the machine count says nothing."


def in_short_machine(w):
    """The bullets of "In short" for the machine experiment. The wording for every outcome was written while the test of Amendment 2 was running."""
    m2, f2, u2 = MT2["M2"], MT2["F2"], MT2["U2"]
    j6 = PH3["animals"]["dataset6"]["joined"]["core"]
    w("- **The missing experiment, run on 29 November.** Six of the discovery animals were scored again by a published synapse detector. It cannot see cell names, the wiring diagram or the other side. Two dated amendments were each frozen before their test.")
    w(f"- **First animal (prospective).** The machine counts gave {d(MT['machine']['core'])}, {MT['M1']['machine_verdict']}. By the frozen rule the reading was \"{MT['M1']['reading']}\". A post hoc look found the cause in the counting. The program cut a synapse that runs through several sections into pieces and counted each piece. With the pieces joined the same animal gives {d(j6)}. That value is post hoc.")
    w(f"- **Five further animals (prospective).** {u2_line()} The count as first cut gives {m2['machine_dispersion']:.2f} ({m2['machine_interval'][0]:.2f} to {m2['machine_interval'][1]:.2f}), {m2['machine_verdict']}, as the amendment expected before the test. The hand marks that the detector finds give {f2['found_dispersion']:.2f} ({f2['found_interval'][0]:.2f} to {f2['found_interval'][1]:.2f}), {f2['found_verdict']}.")
    r = u2.get("reading")
    if r == PASS:
        w("- **Reading.** A program that knows nothing of sides also finds the newborn's connections more regular than chance, in animals that played no part in designing the count. For these animals the regularity is not made by the annotators' choices. The claim has stated limits. The animals come from one laboratory, the detector is one network, and the rule that joins pieces into synapses was designed after the first count failed. A count by hand or by machine can also look regular if neighbouring synapses are merged into one, and the experiment does not rule that out. The second species and the dauer are not explained.\n")
    elif r == HAND:
        w("- **Reading.** With a fair count on further animals the machine does not see the regularity, and its value lies above what a real regularity would give. The evidence now points to hand scoring as the source of the regular core. The claim of a biological regularity is not supported.\n")
    elif r == UNDEC:
        w("- **Reading.** The machine experiment did not decide the question. The two readings of stage A still stand. The section on Amendment 2 says how far each is from the data.\n")
    else:
        w("- **Reading.** The machine experiment could not be read, for the reason given in the section on Amendment 2. The two readings of stage A still stand.\n")


def reading_after_machine(w):
    m2, f2, u2 = MT2["M2"], MT2["F2"], MT2["U2"]
    r = u2.get("reading")
    w("**After the machine experiment.**\n")
    w(f"1. **The first machine count failed for a reason that has nothing to do with sides.** On Dataset 6 the count as first cut read as chance. The hand marks that the detector finds were still regular there, and the loss came when pieces of one synapse were counted as several. The reading \"{MT['M1']['reading']}\" that the frozen rule returned rested on a benchmark that assumed one machine synapse for each synapse found.")
    if r == PASS:
        w(f"2. **A fair machine count sees the regularity.** {u2_line()} The joining rule and its settings use no information about left and right, and they were fixed before any of these animals was compared left against right.")
        w("3. **So the annotator reading of stage A loses its main support for these animals.** An annotator who made the two sides alike could not have steered a program that never sees a side. What remains possible is an influence through the hand marks that the experiment still uses, which is cell identity and the choice of settings by agreement. Neither involves the other side.")
    elif r == HAND:
        w(f"2. **A fair machine count does not see the regularity.** {u2_line()}")
        w("3. **So the annotator reading of stage A gains weight.** The regular core shows in hand counts and not in a machine count of the same animals.")
    elif r == UNDEC:
        w(f"2. **A fair machine count did not decide.** {u2_line()}")
        w("3. **So both readings of stage A stand.** The experiment was the right one and lacked the power or the cleanness to settle it.")
    else:
        w(f"2. **The fair machine count could not be read.** {u2_line()}")
        w("3. **So both readings of stage A stand.**")
    fr = f2.get("reading")
    fv = f"{f2['found_dispersion']:.2f} ({f2['found_interval'][0]:.2f} to {f2['found_interval'][1]:.2f})"
    if fr == F_OK:
        w(f"4. **The synapses a detector confirms are regular.** The hand marks that the detector finds give {fv}. If annotators had made the sides alike by adding doubtful marks on the emptier side, the marks a blind detector confirms would have lost the regularity. They have not.")
    elif fr == F_LOST:
        w(f"4. **The synapses a detector confirms have lost the regularity.** The hand marks that the detector finds give {fv}, above what a blind pick of marks would give. That is what doubtful marks added on the emptier side would produce.")
    else:
        w(f"4. **The hand marks that the detector finds give {fv}.** By the rule fixed in advance this test is undecided.")
    w(f"5. **A machine count depends on how pieces are joined into synapses.** The count as first cut gives {m2['machine_dispersion']:.2f} for the same kind of animals, {m2['machine_verdict']}. Any claim from the joined count rests on a joining rule that was designed after a failed first result, and the report says so wherever the claim is made.")
    if "joined" in MT2["pooled"]:
        off = MT2["pooled"]["joined"]["joined_off_any_mark"]["core"]
        if off.get("verdict") == "less regular than chance":
            w(f"6. **Machine synapses on no hand mark pile up on one side** ({d(off)}). That is the sign of real synapses left unmarked on the fuller side, and it limits how much weight the joined count can bear.")
        else:
            w(f"6. **No sign that annotators left synapses unmarked on the fuller side.** Joined machine synapses that touch no hand mark give {d(off)}, {off.get('verdict', 'too few couples')}.")
    if DAU:
        w("7. **The dauer is not explained by the cutting problem.** Its chance-level count in stage A came from the same detector, and the first animal here showed that a count can hide a regularity when synapses are cut into pieces. A post hoc check of the authors' public table shows that the dauer's synapses are whole three-dimensional objects, and joining near neighbours leaves it at chance. The size analysis of section 5 also says the dauer is less even. What differs from this study's machine count is the rule that gives a synapse its partners.")
    else:
        w("7. **The dauer's chance-level count in stage A was made by the same detector with its authors' own cutting into units.** The first animal here shows that such a count can hide a regularity that is there. The size analysis of section 5 still says the dauer is less even on a measure that does not depend on cutting. A joined count of the dauer would settle which it is.")
    w("8. **Nothing here speaks to the second species**, and nothing separates being in the newborn from being strong.\n")


def next_after_machine(w):
    r = MT2["U2"].get("reading")
    if r == PASS:
        w("**What would make this a finding others can rely on.**")
        w("- **An independent count.** A second detector, or one that marks whole synapses in three dimensions, so that no joining rule is needed. The same test on its counts.")
        w("- **The dauer.** Its images, segmentation and active zones are public. Its synapses are whole, so a joined count is not what it needs. A recount of the partners of its active zones with this study's own rule would say whether the partner rule is why it reads as chance. That needs no detector and no money.")
        w("- **A count that leans less on hand marks.** Here cell names and settings still come from hand marks. Settings could come from a held-out animal. Names need another source of identity.\n")
        w("**The question behind it.** Chance at a shared rate is what synapses placed independently along a contact would give. Counts tighter than that need a rule, such as spacing between neighbouring synapses or a set number for each connection. The positions of the synapses along each contact are in these volumes, so the spacing can be measured. That would be a new study with its own protocol.\n")
    elif r == HAND:
        w("**What follows.** The regular core should be treated as a property of hand scoring until shown otherwise. The cheaper checks are still worth making. N2U was scored twice by hand, which measures how much of a count is the scorer. A second detector would show whether this result depends on the one network used here.\n")
    else:
        w("**What would decide it.** No further animal of this series can be added. Dataset 1 defines the newborn's connections and Dataset 7 has no public volume of hand marks. The gain has to come from a cleaner count. A detector that marks whole synapses in three dimensions would remove the joining rule and most of the noise that the benchmark could not model.\n")
    w("**Still open from stage A.**")
    w("- N2U was scored twice by hand, by White et al. and again by Cook et al. 2019. Two scorings of one animal measure how much of the split is the scorer.")
    w("- Genes can come back in once the core is established as real. The question would be whether expression predicts which connections are held tight.\n")


def vi(r, k=2):
    """A value with its interval, from {"value", "interval"}."""
    return f"{r['value']:.{k}f} ({r['interval'][0]:.{k}f} to {r['interval'][1]:.{k}f})"


def contact_section(w, n):
    """Amendment 5. Numbers from results/contact2/test.json."""
    T = A5
    nb, ot, bs = T["primary"]["newborn"], T["primary"]["other"], T["benchmark_scaled"]
    rd, s4, s5 = T["reading"], T["S4_newborn_dispersion"], T["S5_robustness"]
    w(f"## {n}. Amendment 5. Does the count follow the amount of contact? (prospective)\n")
    w(f"**Why.** One plain reason for two sides to match would be that the two cells touch over the same area on both sides and that synapses form in proportion to contact. An earlier plan for this question (Amendment 3) used the authors' contact tables and was withdrawn after its review, never frozen and never run. This plan uses a contact measure made by the study from the public segmentation, measured once on odd sections and once on even sections so that its error is known. The plan passed a fresh review with fixes, was frozen at {FZ5['frozen_at']} and its test ran once at {T['run_at']}.\n")
    w("**What was tested.** Datasets 2, 3, 4, 5 and 8, on connections with a synapse on both sides. The slope b says how far the count imbalance of a couple follows its contact imbalance. Counts drawn in proportion to the measured contact give a benchmark slope, which is below 1 because couples with an empty copy are left out. C1 says that the newborn's connections follow contact by less than half of that benchmark. C2 says that they follow it at all.\n")
    w("| Animal | Coverage | Reliability of the contact share | Newborn's couples in the test | Slope, alone |")
    w("| --- | --- | --- | --- | --- |")
    for a in T["animals"]:
        g, c, e = T["gates_recomputed_on_these_counts"][a], T["couples_by_rule"][a]["newborn"], s5["each_animal_alone"][a]
        w(f"| {a[-1]} | {g['coverage']:.2f} | {g['reliability']:.2f} | {c['primary']} | {vi(e['b_newborn'])} |")
    w("")
    w("| Connections | Couples | Slope b | Benchmark | Slope over benchmark | Power across couples |")
    w("| --- | --- | --- | --- | --- | --- |")
    w(f"| The newborn's | {nb['couples']} | {vi(nb['b'])} | {bs['benchmark_newborn_B1']:.2f} | {vi(bs['b_newborn_over_benchmark'])} | {vi(nb['gamma'])} |")
    w(f"| The others | {ot['couples']} | {vi(ot['b'])} | {bs['benchmark_other']:.2f} | {vi(bs['b_other_over_benchmark'])} | {vi(ot['gamma'])} |")
    w("")
    w(f"- **C2 holds.** The interval of the slope lies above 0. The count does follow the measured contact.")
    w(f"- **C1 does not hold.** The bar was half of the benchmark, {rd['half_of_B1']:.3f}. The upper end of the interval is {nb['b']['interval'][1]:.3f}.")
    w(f"- **The reading by the rule.** \"{rd['reading']}\"")
    w(f"- **The two groups do not differ.** Scaled by its own benchmark, the slope of the others minus that of the newborn's connections is {vi(bs['S3_scaled_other_minus_newborn'])}.")
    w(f"- **An equal split fits better than a split by contact.** The dispersion of the newborn's connections is {vi(s4['equal_split'])} with an equal split and {vi(s4['split_in_proportion_to_contact'])} with a split in proportion to contact. The difference is {vi(s4['contact_minus_equal'])}.")
    w(f"- **Within a connection and across connections.** The scaled slope minus the power across couples is {vi(T['S1_newborn_b_over_B1_minus_gamma'])} for the newborn's connections.")
    w(f"- **Robustness.** With the authors' table on the same couples the slope is {vi(s5['authors_table_same_couples']['b_newborn'])}. With reaches of 18, 49 and 141 nm it is {s5['reach_18_nm']['b_newborn']['value']:.2f}, {s5['reach_49_nm']['b_newborn']['value']:.2f} and {s5['reach_141_nm']['b_newborn']['value']:.2f}. Without the 5% of couples with the most leverage it is {vi(s5['without_top_5_percent_leverage']['b_newborn'])}. With couples that have an empty copy put back it is {vi(s5['all_couples_including_an_empty_copy']['b_newborn'])} for the newborn's connections and {vi(s5['all_couples_including_an_empty_copy']['b_other'])} for the others.")
    w(f"- **Error of the measure.** The reliability of the contact share from odd against even sections is {T['S6_corrected_for_attenuation']['newborn']['reliability_odd_even']['value']:.2f}. Corrected by the upper bound of the error the slope is {vi(T['S6_corrected_for_attenuation']['newborn']['b_over_reliability_upper_bound'])}. Error of tracing that the study's measure and the authors' share is not bounded.\n")


def platy_section(w, n):
    """Amendment 6. Numbers from results/platynereis/test.json."""
    T = A6
    m, f, d = T["main_set"]["sender_type_clusters"], T["full_set"]["sender_type_clusters"], T["descriptive"]
    w(f"## {n}. Amendment 6. A second kind of animal, the Platynereis larva (prospective)\n")
    w(f"**Why.** Everything above sits in one species. A survey of other animals found one that could test the regularity, the three-day larva of the marine worm Platynereis, traced by hand in another laboratory (Verasztó et al. 2025). The first draft of the plan failed its review. The risks were that cells are paired through types built partly from wiring, that leaving out pairs with a missing cell selects even pairs, and that uneven tracing of single cells would hide a regularity. A second draft with a stricter bar passed a second review with fixes. It was frozen at {FZ6['frozen_at']} and its test ran once at {T['run_at']}.\n")
    w("| Couples | Number | Dispersion | Chance test for looser | Verdict | One copy empty, seen and expected |")
    w("| --- | --- | --- | --- | --- | --- |")
    for lab, r in (("Main set", m), ("Full set, with the pairs the published graph left out", f), ("Without the listed doubtful types", d["named_set_without_listed_types"]),
                   ("Totals of two to four", d["total_2_to_4"]), ("Totals of five or more", d["total_5_up"]), ("Head", d["episphere"]), ("Trunk", d["trunk"])):
        w(f"| {lab} | {r['n_couples']} | {r['dispersion']:.2f} ({r['interval'][0]:.2f} to {r['interval'][1]:.2f}) | {r['p_less_regular_than_chance']:.4f} | {r['verdict']} | {r['one_copy_empty_observed']:.2f} and {r['one_copy_empty_expected']:.2f} |")
    w("")
    w(f"- **The reading by the rule.** \"{T['reading']['reading']}\"")
    w(f"- **Neither side was traced more fully as a whole.** The first copies hold {d['share_of_first_copy_all_couples']:.2f} of the synapses.")
    w(f"- **Single cells differ between the sides.** The totals of a cell against its partner on the other side give a dispersion of {d['diagnostic_cell_totals_main_set']['dispersion_of_cell_totals']:.2f}. That is what cells traced to different completeness would give. The test cannot tell it from a real difference between the sides.")
    w("- **What it does and does not show.** The regularity of C. elegans is not seen in this animal. Because single cells differ so much between the sides, this does not show that the regularity is absent in annelids. A post hoc model that gives each cell its own size could not have shown a hidden regularity either (`results/platynereis/posthoc/cell_completeness.json`).\n")


def night_looks_section(w, n):
    """Exploratory and post hoc work of the same night. Numbers from results/posthoc/dauer_units.json, results/genes/ and results/exploratory/."""
    w(f"## {n}. Looks and checks of the same night (exploratory and post hoc)\n")
    if DAU:
        u, nb = DAU["U1_public_table_against_the_workbook_of_stage_A"], DAU["U2_dispersion_from_the_public_table"]["newborn_connections"]
        nr = DAU["U3_share_of_active_zones_with_a_neighbour_within_2_sections_same_sending_cell_and_a_shared_partner"]
        j1, j2 = DAU["U4_joined"]["sections_2_voxels_100"]["newborn_connections"], DAU["U4_joined"]["sections_4_voxels_200"]["newborn_connections"]
        w(f"**The dauer's published synapses are whole (post hoc).** The authors' public table of active zones is the list stage A used ({u['connections_with_the_same_count']} of {u['connections_in_either']} connections have the same count), and it repeats the dispersion of {nb['dispersion']:.2f} ({nb['interval'][0]:.2f} to {nb['interval'][1]:.2f}). Each active zone is one three-dimensional object. Only {100 * nr['50']:.1f}% of them have another active zone of the same sending cell with a shared partner within 2 sections and 50 voxels, and {100 * nr['100']:.1f}% within 100 voxels. Joining such neighbours leaves the reading at chance ({j1['dispersion']:.2f}). Joining across 4 sections and 200 voxels moves it to {j2['dispersion']:.2f} ({j2['interval'][0]:.2f} to {j2['interval'][1]:.2f}), which is the merging of neighbours that can make any count look regular and is no evidence. So the dauer's chance-level count was not the cutting problem of the first machine count. The dauer stays unexplained.\n")
    if GD1 and GD3:
        g1, g3 = GD1["L1_gap_loose_minus_tight_in_the_other_set"], GD3["newborn_rows"]["slope_gene_score"]
        w(f"**Genes and tightness (exploratory, development half of the neuron types only).** A connection's tightness is a stable property. Pairs of neuron types that are tight in four of the worms are tighter in the other four, with a gap of {g1['value']:.2f} ({g1['interval'][0]:.2f} to {g1['interval'][1]:.2f}) between the loose and the tight half. The gene scores of study C4 do not go with it. The slope of tightness on the gene score is {g3['value']:.2f} ({g3['interval'][0]:.2f} to {g3['interval'][1]:.2f}) in the newborn's rows. About ten pairs of types carry half the weight, so eight worms give only some dozens of informative cases. No test was frozen, and the test half of the neuron types was not opened.\n")
    if CM:
        pr = CM["precision_primary"]["newborn"]["couples_with_a_synapse_on_both_copies"]["odd_even"]
        w(f"**The contact measure was built on Dataset 6 (exploratory).** Its reliability there is {pr['spearman_brown_reliability']:.2f}, and the slope of the newborn's connections was {CM['exploratory_rerun']['newborn']['ours_odd_even']['slope_b_as_measured']:.2f}. The five test animals gave a larger slope, as the section on Amendment 5 shows.\n")


def in_short_night(w):
    """Bullets of "In short" for the night of 29 to 30 November. Written after the results (DECISIONS item 121)."""
    if not (A5 and A6 and FZ5 and FZ6):
        return
    nb, bs, s4, rd = A5["primary"]["newborn"], A5["benchmark_scaled"], A5["S4_newborn_dispersion"], A5["reading"]
    m = A6["main_set"]["sender_type_clusters"]
    w(f"- **Does the count follow how much the cells touch? (prospective, five further animals).** In part. Among the newborn's connections present on both sides the slope is {vi(nb['b'])}, about {bs['b_newborn_over_benchmark']['value']:.2f} of what counts drawn in proportion to the measured contact give. The prediction that it is less than half was not shown (bar {rd['half_of_B1']:.3f}, upper end {nb['b']['interval'][1]:.3f}). An equal split fits these connections better than a split by contact ({s4['equal_split']['value']:.2f} against {s4['split_in_proportion_to_contact']['value']:.2f}). So contact explains part of the count and does not explain why the two sides match.")
    w(f"- **A second kind of animal (prospective).** In the three-day larva of the marine worm Platynereis the two sides differ more than chance, at {m['dispersion']:.2f} ({m['interval'][0]:.2f} to {m['interval'][1]:.2f}). The regularity is not seen there. Single cells differ a great deal between the sides in those tables, which is what uneven tracing would give, so this does not show that the regularity is absent.")
    if DAU:
        w("- **The dauer (post hoc).** Its published synapses are whole, so the cutting problem of the first machine count does not explain its chance-level reading. It stays unexplained.")
    w("- **Where the study stands.** One fact in one species, checked by hand in two teams and by machine. It has not carried over to a second nematode or to an annelid, and the reason it happens is still open.\n")


def reading_after_night(w):
    if not (A5 and A6 and FZ5 and FZ6):
        return
    bs = A5["benchmark_scaled"]
    w("**After the night of 29 to 30 November.**\n")
    w(f"1. **Contact explains part of the count and not the matching.** The count follows the measured contact by about {bs['b_newborn_over_benchmark']['value']:.2f} of full following of that measure, in the newborn's connections and in the others alike. The counts of the two sides are more alike than their contacts are.")
    w("2. **The prediction of weak following missed its bar.** Dataset 6 had suggested a slope near 0.2. Five animals give more. The bar was set in advance and the miss is reported as a miss.")
    w("3. **Two ways of making synapses are not supported.** The two groups of connections follow contact equally. An earlier lead to the contrary came from which side a connection forms on, which is a known effect.")
    w("4. **The regularity has not carried over.** It is at chance in a second nematode and in the dauer, and the Platynereis larva reads as looser than chance. In Platynereis the tables cannot decide, because single cells differ between the sides.")
    w("5. **Genes are not shown to mark the tight connections.** The look was confined to half of the neuron types and found nothing. Eight worms hold too few informative connections for a model of tightness.")
    w("6. **The why is still open.** Packing along the contact, the amount of contact and the available gene scores have each been looked at and none accounts for the matching.\n")


def main():
    L = []
    w = L.append
    S = A["sources"]
    wh, ck, ym = S["White et al. 1986"], S["Cook et al. 2025"], S["Yim et al. 2024"]
    w("# C5. Is the wiring a worm is born with more regular than chance? Report\n")
    w(f"Generated by `code/make_report.py` from the saved outputs. The protocol was frozen at {FZ['frozen_at']} and the test ran once at {A['run_at']}. Labels are exact. Section 3 is the prospective test of stage A. Sections 6 and 8 are prospective tests of machine counts under two dated amendments. Sections 1, 5 and 7 are exploratory or post hoc and say so." + (" Sections 9 and 10 are prospective tests under Amendments 5 and 6, and section 11 is exploratory and post hoc." if (A5 and A6 and FZ5 and FZ6) else "") + "\n")
    w("## In short\n")
    w(f"- **The question.** Take the left and right copies of one connection. Are their synapse numbers more alike than chance would make them? Is that so for the connections a worm is born with, and less so for the others?")
    w(f"- **The test.** Five animals that the first look never used, from three teams. The plan was reviewed twice before it was frozen, and the first draft failed its review.")
    w(f"- **Result of stage A.** The prediction held for one team of three. In the two C. elegans animals scored by hand by White et al., the newborn's connections give {d(wh['core'])}, where 1 is chance. In the two Pristionchus adults they give {d(ck['core'])}. In the dauer, whose synapses were found by a trained network, they give {d(ym['core'])}.")
    w(f"- **Verdicts by the frozen rules.** H1 is {A['H1']['overall']}. H2 is {A['H2']['overall']}.")
    w("- **Reading of stage A.** The pattern is not specific to the eight animals where it was first seen. It shows again in two animals scored by another team decades earlier. It does not show in the one animal scored by machine, nor in the second species, whose own wiring diagram did not exist before it was scored. So after this test it could not be told apart from an effect of how people score worm synapses by hand. One experiment was missing.")
    if MT and MT2 and FZ2 and not PREVIEW:
        in_short_machine(w)
        in_short_night(w)
    else:
        w("")

    w("## 1. Where the question came from (exploratory)\n")
    w("Eight worm nerve rings from birth to adult (Witvliet et al. 2021) were compared with chance. A first reading, that regularity fades with age, did not survive review. Splitting connections by whether they exist in a newborn animal gave the picture below. These animals produced the hypotheses and cannot test them.\n")
    w("| Animal (age in hours) | " + " | ".join(f"{k} ({DC['left_right'][f'Dataset{k}']['age_hours']})" for k in range(2, 9)) + " |")
    w("| --- |" + " --- |" * 7)
    w("| In the newborn | " + " | ".join(f"{DC['left_right'][f'Dataset{k}']['core']['dispersion']:.2f}" for k in range(2, 9)) + " |")
    w("| Not in the newborn | " + " | ".join(f"{DC['left_right'][f'Dataset{k}']['new']['dispersion']:.2f}" for k in range(2, 9)) + " |\n")
    pa = DC["pooled_discovery_adults"]
    w(f"1 is chance, and lower is more regular. The two adults pooled give {d(pa['core'])} for the newborn's connections and {d(pa['new'])} for the others.\n")

    w("## 2. What was tested\n")
    w("- **H1.** The connections that exist in the discovery newborn are more regular than chance in other animals, team by team.")
    w("- **H2.** The connections absent from the newborn, which are mostly weak, are looser than the newborn's.")
    w("- **Measure.** The dispersion D of the left-right split, over couples with at least two synapses that share no cell. A verdict needs both the interval from resampling cell classes and a binomial chance test.")
    w("- **Animals.** N2U (adult) and JSH (L4) as scored by White et al. 1986. Two adult Pristionchus pacificus heads from Cook et al. 2025. The C. elegans dauer of Yim et al. 2024.")
    w("- **Before the freeze.** Only file layouts and structural counts of these animals were seen. The whole test was run once on coin-flip scrambles. Details are in `PROTOCOL.md`, `FROZEN.md` and the two passes of `REVIEW-before-freeze.md`.\n")

    w("## 3. The test (prospective)\n")
    w("| Team | Animals and scoring | Newborn's connections | Other connections | Gap | H1 | H2 |")
    w("| --- | --- | --- | --- | --- | --- | --- |")
    for s, r in S.items():
        w(f"| {s} | {TEAM_NOTE[s]} | {d(r['core'])}, {r['core']['n_couples']} couples | {d(r['new'])}, {r['new']['n_couples']} couples | {g(r['new_minus_core'])} | {r['H1']} | {r['H2']} |")
    w(f"\n**Overall.** H1 is {A['H1']['overall']}. H2 is {A['H2']['overall']}.\n")
    w("**Each animal alone.**\n")
    w("| Animal | Newborn's connections | Verdict | Other connections | All couples |")
    w("| --- | --- | --- | --- | --- |")
    for a, r in A["animals"].items():
        w(f"| {NAMES[a]} | {d(r['core'])} | {r['core']['verdict']} | {d(r['new'])} | {d(r['all'])} |")
    w("")
    w(f"- **Where H1 held.** Both White animals, each alone, and with a chance test at {wh['core']['p_more_regular_than_chance']:.4f} for the pair.")
    w(f"- **Where it did not.** Neither Pristionchus animal and not the dauer. The dauer's value is {ym['core']['dispersion']:.2f}, which is chance.")
    w(f"- **A caution on H2 for the Pristionchus team.** Its H2 is supported because the other connections are less regular than chance ({d(ck['new'])}), not because the newborn's are regular. That points to uneven completeness between the two sides or to real asymmetry, either of which would also hide regularity in the newborn's connections.\n")

    w("## 4. Secondary analyses (descriptive)\n")
    w("**Matched totals.** The gap between the two groups when the other connections are weighted to the sizes of the newborn's.\n")
    w("| Team | Gap with matched totals |")
    w("| --- | --- |")
    for s, r in S.items():
        w(f"| {s} | {g(r['new_minus_core_matched_totals'])} |")
    w("\nNo team's matched gap is told apart from zero. Being in the newborn is not separated from being strong.\n")
    w("**Evenness among two-sided couples.** Only couples with a synapse on both copies, against chance splits that also leave both occupied. Below 1 is more even than chance.\n")
    w("| Animal | Newborn's connections | Chance test | Other connections |")
    w("| --- | --- | --- | --- |")
    for a, r in A["animals"].items():
        c, n = r["core_two_sided_evenness"], r["new_two_sided_evenness"]
        w(f"| {NAMES[a]} | {c['ratio_to_chance']:.2f} | {c['p_more_even_than_chance']:.4f} | {n.get('ratio_to_chance', float('nan')):.2f} |")
    w("\nIn the White animals the counts are more even than chance even when both copies are present. Filling in a missing copy cannot produce that.\n")
    w("**Two animals as the two copies.** These do not depend on what an annotator saw inside one image stack.\n")
    w("| Pair | Newborn's connections | Verdict | Other connections |")
    w("| --- | --- | --- | --- |")
    lab = {"jsh_L4_vs_n2u_adult": "JSH against N2U (same team)", "pristionchus_s14_vs_s15": "Pristionchus 14 against 15 (same team)",
           "n2u_adult_vs_witvliet_7": "N2U against discovery adult 7 (two teams)", "n2u_adult_vs_witvliet_8": "N2U against discovery adult 8 (two teams)",
           "jsh_L4_vs_witvliet_6_L3": "JSH against discovery animal 6 (two teams)", "dauer_vs_witvliet_6_L3": "Dauer against discovery animal 6 (two teams)"}
    for k in lab:
        v = A["between_animals"][k]
        w(f"| {lab[k]} | {d(v['core'])} | {v['core']['verdict']} | {d(v['new'])} |")
    b = A["between_animals"]
    w(f"\n- The two White animals compared with each other give {d(b['jsh_L4_vs_n2u_adult']['core'])} for the newborn's connections. Two different animals are more alike than chance there.")
    w("- Across teams nothing is regular. Teams differ in what they count as a synapse, and that difference swamps the rest.")
    w(f"- The two Pristionchus animals differ more than chance ({d(b['pristionchus_s14_vs_s15']['core'])}). Series 15 holds about a third of the synapses of series 14.\n")
    am = A["adult_minus_L4_core"]
    w(f"**The adult against the L4 of the same team**, newborn's connections only. The difference is {g(am)}. No sign of a change with age between these two animals.\n")
    w("**By size of the connection, newborn's connections.**\n")
    w("| Animal | 2 | 3 to 4 | 5 to 8 | 9 to 16 | 17 to 64 |")
    w("| --- | --- | --- | --- | --- | --- |")
    for a, r in A["animals"].items():
        bt = r["core"].get("by_total", {})
        w(f"| {NAMES[a]} | " + " | ".join(f"{bt[k]['dispersion']:.2f}" if k in bt else "–" for k in ("2-2", "3-4", "5-8", "9-16", "17-64")) + " |")
    w("\nIn the White animals the regularity sits in the stronger connections. In the dauer every size class is near chance.\n")
    w("**Variants.** Embryonic neurons only, without couples between the two cells of one pair, and with couples that share a cell. The newborn's connections give:\n")
    w("| Animal | Embryonic only | Without pair couples | With shared cells |")
    w("| --- | --- | --- | --- |")
    for a, r in A["animals"].items():
        w(f"| {NAMES[a]} | " + " | ".join(f"{r[k]['core']['dispersion']:.2f}" for k in ("embryonic_neurons_only", "without_homologue_couples", "with_couples_sharing_a_cell")) + " |")
    w("\nNo variant changes the picture. A stricter core, with a synapse on both sides in the newborn, gives "
      + ", ".join(f"{r['core_on_both_sides_in_newborn']['dispersion']:.2f} for {NAMES[a].split(',')[0]}" for a, r in A["animals"].items()) + ".\n")

    w("## 5. After the test (post hoc)\n")
    w("**Why.** The dauer's synapses were found by a network and cut into units by a program. If the program cuts one synapse into several pieces, counts gain noise although the animal is no less regular. A measure that does not depend on the cutting is the summed synapse size of each copy. The question and its reading were written into `code/posthoc_size_balance.py` before it ran.\n")
    w("**What.** For the newborn's connections with both copies present, the squared relative difference in summed size between the copies, within thirds of total size. There is no chance model for sizes, so animals are only compared with each other. Lower is more even.\n")
    w("| Animal | Weakest third | Middle third | Strongest third |")
    w("| --- | --- | --- | --- |")
    for k, lab2 in (("dataset5", "Discovery animal 5 (L2)"), ("dataset6", "Discovery animal 6 (L3)"), ("dataset8", "Discovery animal 8 (adult)"), ("dauer_221021", "Dauer")):
        th = SB["animals"][k]["thirds"]
        w(f"| {lab2} | " + " | ".join(f"{v['size_imbalance']:.3f}" for v in th.values()) + " |")
    w("\n**Reading, as fixed in advance.** The dauer lies above the range of the three discovery animals in every third. So the dauer is less even on a measure that does not depend on how synapses are cut into units. Its chance-level counts are not explained by the cutting alone. Two explanations remain and this analysis cannot choose between them. The dauer may be less even, as an animal in a rewired state or as measured by a network. Or the animals scored by hand may be recorded as more even than they are.\n")

    n = 6
    if MT:
        machine_section(w, MT, n); n += 1
    if MT and PH1 and PH2 and PH3 and U6:
        posthoc6_section(w, n); n += 1
    if MT2 and (FZ2 or PREVIEW):
        machine2_section(w, MT2, n); n += 1
    if A5 and FZ5 and not PREVIEW:
        contact_section(w, n); n += 1
    if A6 and FZ6 and not PREVIEW:
        platy_section(w, n); n += 1
    if (DAU or GD1 or CM) and not PREVIEW:
        night_looks_section(w, n); n += 1

    w(f"## {n}. Reading\n")
    w("**After the test of stage A.**\n")
    w("1. **The regular core is not a quirk of the eight discovery animals.** Two further C. elegans animals, scored by another team in the 1980s, show it within each animal and between the two animals.")
    w("2. **It did not generalise to the other two sources.** These are the second species and the dauer.")
    w("3. **The sources where it fails are the ones that could have ruled out hand scoring as the cause.** The protocol said before the test that the dauer weighs most on that threat, because a network found its synapses. The second species had no wiring diagram of its own for an annotator to lean on, although its annotators knew the C. elegans one. Both came out at chance.")
    w("4. **Biology can explain the same split.** The dauer is an arrested, rewired stage. The core was defined in C. elegans and may not be the core of Pristionchus, whose data also show signs of uneven sides.")
    w("5. **So two readings stood.** Either the synapse numbers of core connections are held tight in normally developing C. elegans, or hand scoring of C. elegans records them as tighter than they are. Stage A could not decide between them.")
    w("6. **Being in the newborn is not separated from being strong.** The matched comparison is null in every team.\n")
    if MT2 and FZ2 and not PREVIEW:
        reading_after_machine(w)
        reading_after_night(w)
    n += 1

    w(f"## {n}. Limits\n")
    w("- One team of three in stage A. The claim that holds there is narrow.")
    w("- Both sources that show the pattern, the discovery animals and the White animals, are C. elegans scored by hand.")
    w("- The measure cannot tell regular counts from counts made regular by merging neighbouring synapses or by a guide for the annotator. Both are shown as limits in the simulated controls.")
    w("- Series 15 of Pristionchus is incomplete, and the core for that species is borrowed from C. elegans.")
    w("- The interval can be somewhat too narrow when a cell class behaves alike in two pooled animals. The White result is far from the line (chance test at the smallest value the simulation can give), so this does not threaten it.")
    w("- Age was not tested. The first draft's age hypotheses were dropped after review.")
    w("- The fly was not tested. Its left-right partners were chosen by matching wiring.")
    if MT2 and FZ2:
        w("- **The machine experiment.** All six animals come from one laboratory and were scored by one team. They are discovery animals for the hand counts, so the experiment tests the scorer and adds no independent animal.")
        w("- The detector was trained on another team's marks. Cell names and the choice of settings use the hand marks, for identity and for agreement only. No step before the test compared left with right.")
        w("- The first machine count failed on the first animal, and the joined count was designed after that. Its rule and settings know nothing of sides, and it was fixed before any new animal was compared left against right. The idea is still post hoc, and the report rests the claim on the animals that came after it.")
        w("- Joining pieces is a kind of merging, and merging can make counts look regular. On balance the joined machine synapses are as fine as the hand marks (section 8), but some of them span more than one mark." + merging_note() + " A regularity that comes from merging in both counts is not ruled out. Positions of synapses along each contact would test it.")
        w("- A synapse that neither the annotators nor the detector can see is outside this test.")
    if A5 and FZ5 and not PREVIEW:
        w("- **The contact test.** It is about the measured contact. Error of tracing shared by the study's measure and the authors' is not bounded. It covers connections present on both sides only. Total contact may not be the contact that matters for synapses.")
    if A6 and FZ6 and not PREVIEW:
        w("- **The Platynereis test.** Cells were paired through types that the authors defined partly by wiring, and single cells are traced to different completeness. A pass would have been weak evidence and the fail is not evidence of absence.")
    w("")
    n += 1

    w(f"## {n}. What next\n")
    if MT2 and FZ2 and not PREVIEW:
        next_after_machine(w)
        if A5 and A6 and FZ5 and FZ6:
            w("**After the night of 29 to 30 November.**")
            w("- **The dauer's partners.** Recount the partners of the dauer's own active zones with this study's rule, from the public segmentation. No detector and no money.")
            w("- **A second scoring of the same animals.** N2U and JSH were scored again by hand by Cook et al. 2019, and the per-synapse tables are on disk. That measures how much of a count is the scorer.")
            w("- **The contact that matters.** Contact near the synapses, in windows of fixed width, with the measure whose error is now known.")
            w("- **A second kind of animal needs even tracing.** The survey found no other public table that qualifies today.\n")
    else:
        w("**The decisive experiment.** Run a published synapse detector on the public images of a C. elegans that was also scored by hand, and apply this test to the machine's counts.\n")
    n += 1

    w(f"## {n}. Process\n")
    w("- The first draft of the protocol failed an independent review. Six faults had to be fixed, among them a fly dataset whose left-right partners were chosen by wiring and a size window that flattered an age trend. The study's claim changed as a result. A second pass found one more fault, which was fixed before the freeze.")
    w("- The reviewer and the author both worked under the rule that no result of a test animal is computed before the freeze.")
    if MT:
        w(f"- The machine experiment ran under two dated amendments, each frozen with digests before its test ({FZ1['frozen_at']}" + (f" and {(FZ2A or FZ2)['frozen_at']}" if FZ2 else "") + "). Each test code was first run with every left and right split replaced by a coin flip. Each test gave its result once.")
        if FZ2A:
            w("- The first run of the second test stopped with a programming error after 77 minutes, at its last stage. No result file was written and no value of a left and right comparison was printed or seen. The fault was a lookup of cell classes for the descriptive models of a blind detector, which failed for a cell whose hand marks have no partner. One lookup in `code/c5x/found.py` was corrected under a dated note (`AMENDMENT-2-NOTE-1.md`). The files were frozen again at " + FZ2['frozen_at'] + " and the test was run again from the start with the same seed. The first freeze record and the log of the stopped run are kept.")
        w(f"- The detector ran on rented GPUs. The provider's billing report puts all detector runs of both amendments, pilots included, at {BILL['dollars_total']:.2f} dollars. Everything after the detector ran on the laptop.")
        w("- The plan for the five further animals was written while the first test was still running, and its digest was logged before that result existed. The two tests added afterwards are marked as such in the amendment.")
    if A5 and A6 and FZ5 and FZ6:
        w(f"- Three more plans were written on the night of 29 to 30 November. One on contact with the authors' tables failed its review and was withdrawn without being run. One on contact with the study's own measure passed its review with fixes (frozen {FZ5['frozen_at']}). One on a second kind of animal failed its first review and passed a second (frozen {FZ6['frozen_at']}). Each test code was run on synthetic counts first, with every stage down to the written output, and each test then ran once without error.")
    w("- All numbers here come from `results/stage_A.json`, `results/discovery_core.json`, `results/posthoc/`, `results/machine/`, `results/machine2/`, `results/contact2/`, `results/platynereis/`, `results/genes/` and `results/exploratory/`.")
    dest = ROOT / "REPORT.md" if not PREVIEW else pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
    dest.write_text("\n".join(L) + "\n")
    print(dest.name, "written,", sum(len(x.split()) for x in L), "words")


if __name__ == "__main__":
    main()
