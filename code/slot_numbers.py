"""Slots look. Print the numbers the note quotes, straight from the saved JSON outputs (EXPLORATORY).

No computation beyond rounding and picking fields. Writes nothing.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
B = ROOT / "results/exploratory/slots"


def r(v, k=2):
    return "NA" if v is None else (f"{v:.{k}f}" if isinstance(v, float) else str(v))


def iv(a, k=2):
    return f"({r(a[0], k)} to {r(a[1], k)})"


def main():
    reg = json.loads((B / "register/registration.json").read_text())
    print("REGISTRATION pairs", reg["n_pairs"], "landmarks", reg["n_slab_landmarks"])
    print(" no map e1 median", r(reg["no_map_e1"]["median"], 0))
    for m, v in reg["held_out"].items():
        e = v["e1"]
        print(f" {m}: e1 median {r(e['median'], 0)} p75 {r(e['p75'], 0)} p90 {r(e['p90'], 0)} rms xyz {[round(q) for q in v['e1_rms_per_axis_x_y_z']]}"
              f" e2 median {r(v['e2_median_over_pairs'], 0)}")
    for m in ("A0", "A1"):
        print(f" full {m} det {r(reg['full_fit_' + m]['determinant'], 3)} sv {[round(q, 3) for q in reg['full_fit_' + m]['singular_values']]}"
              f" zrow {[round(q, 3) for q in reg['full_fit_' + m]['matrix_rows_x_y_z'][2]]}")
    print(" chosen", reg["chosen"])

    sc = json.loads((B / "sidechecks/sidechecks.json").read_text())
    print("SIDE CHECK A")
    for g, v in sc["a_flatness"].items():
        print(f" {g}: couples {v['n_couples']} D {r(v['D'])} {iv(v['D_interval'])} slope {r(v['slope_logD_on_log_total'])} {iv(v['slope_interval'])}"
              f" a {r(v['fitted']['set_number_a'])} g {r(v['fitted']['fixed_percentage_g'], 4)}")
        for b, w in v["bands"].items():
            p = w["predicted"]
            print(f"   {b}: n {w['n_couples']} mean total {r(w['mean_total'], 1)} D {r(w['D'])} {iv(w['D_interval'])} | slots {r(p['slots'])}"
                  f" setnum {r(p['set_number_fitted'])} pm1 {r(p['set_number_plus_minus_one'])} pct {r(p['fixed_percentage'])}")
    print("SIDE CHECK B")
    for g, v in sc["b_spacing"].items():
        print(f" {g}: sides {v['sides']} ratio {r(v['ratio'])} {iv(v['ratio_interval'])} median nn obs {r(v['observed_median_nn_nm'], 0)}"
              f" null {r(v['null_median_nn_nm'], 0)} below500 {r(v['share_below']['500']['observed'])} vs {r(v['share_below']['500']['null'])}")

    mp = B / "match/match.json"
    if not mp.exists():
        return
    m = json.loads(mp.read_text())
    print("MATCH map", m["map"], "tau", m["tau_nm"], "couples n>=2", m["couples_n_ge_2"], "both sides", m["couples_both_sides"],
          "leave-out sets", m["leave_out_sets"], "f", m["failure_rates"])
    for g, gv in m["summary"].items():
        for b, s in gv.items():
            if "by_variant" not in s:
                print(f" {g} {b}: couples {s['n_couples']}")
                continue
            da, dm = s["D_all_couples_sites"], s["D_matched_couples_sites"]
            ds = s["D_all_couples_study_counts"]
            print(f" {g} {b}: couples {s['n_couples']} centroid offset median {r(s['median_centroid_offset_nm'], 0)}"
                  f" D all {r(da['D']) if da else 'NA'} {iv(da['interval']) if da else ''} (n {da['n_couples'] if da else ''})"
                  f" D study {r(ds['D']) if ds else 'NA'} D matched {r(dm['D']) if dm else 'NA'} {iv(dm['interval']) if dm else ''}")
            for vk, e in s["by_variant"].items():
                line = (f"   {vk}: share {r(e['share_over_mean'])} {iv(e['share_interval'])} /min {r(e['share_over_min'])} /max {r(e['share_over_max'])}"
                        f" saturated {r(e['saturated_couples_share'])} f {r(e['failure_rate_f'])} primary {e['primary_chance_null']}")
                print(line)
                for nn, d in e["nulls"].items():
                    print(f"      {nn}: used {d['couples_used']} real {r(d['real_share_same_couples'])} null {r(d['null_share'])}"
                          f" excess {r(d['excess'])} {iv(d['excess_interval'])} ratio {r(d['ratio_real_to_null'])}"
                          f" q_cond {r(d['q_cond'])} q_cond_f0 {r(d['q_cond_f0'])} {iv(d['q_cond_interval_f0'])} q_share {r(d['q_share'])}")


if __name__ == "__main__":
    main()
