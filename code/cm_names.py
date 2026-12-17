"""Amendment 5. The naming rule of NOTE-own-contact-measure.md (Appendix A), made deterministic.

The first version (contact_measure_analysis.name_cells, kept unchanged) broke ties in the vote by the order in
which Python iterates over a set of names. That order changes from process to process (hash randomisation),
so the same inputs could give 11 or 12 added names on Dataset 6. Here every iteration is sorted and ties are
resolved by a stated rule. Thresholds are unchanged.

  - A label surrounds a mark if it holds at least 10% of the mark's shell voxels.
  - Each surrounded mark gives one vote to each distinct postsynaptic name of the mark, except names already
    given by the calibration and the mark's own presynaptic name.
  - The candidate is the name with most votes. If two or more names share the most votes, there is no candidate.
  - The name is given if the candidate has at least 5 votes, the votes are at least half of all marks listing
    that name as postsynaptic, and the name is a neuron of the nerve ring list.
  - If two labels win the same name, the one with more votes takes it. If they have equal votes, neither does.
  - Hidden-name check: every calibration-named label votes with no names left out. It is checked if its
    calibration name is listed as postsynaptic by at least 5 marks, its most-voted name is unique, and that name
    has at least 5 votes and reaches a recall of at least 0.5, as the giving rule requires (the 5-vote condition
    was added on 30 November after the review of draft 2, fault 5; draft 2 is code/cm_names_draft2.py). It is right if that name equals its calibration name. A label whose top
    vote is tied is not checked, because under the rule a tie gives no name and so cannot give a wrong one. The
    number of such labels (with at least 5 votes and recall 0.5), and the share right if they were counted
    wrong, are reported beside the check.
    (Decided on 30 November after seeing that counting ties as wrong gives 0.80 to 0.93 in the six animals,
    against 0.94 to 1.0 when they are left out. Reported to the hub as an interpretation of the plan.)
"""
from collections import Counter, defaultdict


def name_cells(p1, records, names0, info_all):
    marks = p1["marks"]
    shell_marks = defaultdict(list)
    for vid in sorted(marks, key=int):
        m = marks[vid]
        tot = sum(m["shell"].values())
        for s in sorted(m["shell"], key=int):
            if tot and m["shell"][s] / tot >= 0.1:
                shell_marks[int(s)].append(int(vid))
    rec = {int(r["vast_id"]): r for r in records}
    post_count = Counter(p for r in records for p in sorted(set(r["post"])))

    def vote(s, exclude):
        c = Counter()
        for vid in shell_marks.get(s, []):
            r = rec.get(vid)
            if r is None:
                continue
            for p in sorted(set(r["post"])):
                if p not in exclude and p != r["pre"]:
                    c[p] += 1
        if not c:
            return None
        top = max(c.values())
        winners = sorted(p for p, k in c.items() if k == top)
        nm = winners[0]
        return {"name": nm if len(winners) == 1 else None, "tied_names": winners if len(winners) > 1 else [],
                "votes": top, "marks_around": len(shell_marks[s]), "purity": top / len(shell_marks[s]),
                "recall": top / post_count[nm]}

    check, ties_in_check = [], 0
    for s in sorted(names0):
        nm = names0[s]
        v = vote(s, exclude=set())
        if v is None or post_count.get(nm, 0) < 5:
            continue
        if v["name"] is None:          # a tie gives no name under the rule, so it cannot give a wrong one: not checked, counted
            rc = max(v["votes"] / post_count[p] for p in v["tied_names"])
            if rc >= 0.5 and v["votes"] >= 5:
                ties_in_check += 1
            continue
        if v["recall"] >= 0.5 and v["votes"] >= 5:
            check.append(v["name"] == nm)
    named_set = set(names0.values())
    cand = {}
    labels = sorted({int(s) for m in marks.values() for s in m["shell"]})
    ties_unnamed = 0
    for s in labels:
        if s in names0:
            continue
        v = vote(s, exclude=named_set)
        if v is None:
            continue
        if v["name"] is None:
            ties_unnamed += 1
            continue
        if v["votes"] >= 5 and v["recall"] >= 0.5 and v["name"] in info_all:
            cand[s] = v
    by_name = defaultdict(list)
    for s, v in cand.items():
        by_name[v["name"]].append((v["votes"], s))
    added, contested = {}, 0
    for nm in sorted(by_name):
        lst = sorted(by_name[nm], reverse=True)
        if len(lst) > 1 and lst[0][0] == lst[1][0]:
            contested += 1
            continue
        added[lst[0][1]] = nm
    info = {"check_on_named_cells": {"cells_checked": len(check), "share_right_under_the_rule": (sum(check) / len(check)) if check else float("nan"),
                                     "tied_votes_not_checked": ties_in_check,
                                     "share_right_if_ties_counted_wrong": (sum(check) / (len(check) + ties_in_check)) if check else float("nan")},
            "added": {nm: {"label": int(s), **{k: (round(x, 3) if isinstance(x, float) else x) for k, x in cand[s].items() if k not in ("name", "tied_names")}}
                      for s, nm in sorted(added.items(), key=lambda q: q[1])},
            "rejected_candidates_same_name": int(len(cand) - len(added)), "names_with_equal_claims_given_to_no_one": contested,
            "unnamed_labels_with_a_tied_vote": ties_unnamed}
    return added, info
