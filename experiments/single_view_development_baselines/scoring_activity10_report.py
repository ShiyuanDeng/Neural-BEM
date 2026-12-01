"""Render the activity 10 development report from published cohort scores."""
import argparse
from collections import Counter
import csv
import json
from statistics import mean

import numpy as np

from scoring_activity10_freezes import BASE
from scoring_activity10_pairs import ARMS, CONDITIONS, LOCAL, PRIMARY

ROOT_LINK = "../../../../results/multiple_interfaces/" + BASE.name + "/scores"
LABELS = dict(april="Released April", april_clipped="Clipped April", bem="Bounded BEM", selector="Selector",
              scalar="Scalar", april_local="April local", april_gain_local="April gain + local",
              local_raw="Raw local", local_projected="Projected local")
LABELS.update(clean="Clean", noise05="5%")


def fmt(x, digits=4):
    return "—" if x is None else f"{x:.{digits}f}"


def show_table(head, rows):
    print("\n| " + " | ".join(head) + " |")
    print("|" + "|".join("---" for _ in head) + "|")
    for row in rows:
        print("| " + " | ".join(map(str,row)) + " |")
    print()


def read(path):
    return json.loads(path.read_bytes())


def display_cohort(name):
    directory = BASE/"scores"/name
    s = read(directory/"summary.json")
    costs = read(directory/"costs.json")
    decisions = read(directory/"decisions.json")
    with (directory/"support_per_case.csv").open() as f:
        support = list(csv.DictReader(f))
    def link(label,path):
        return f"[{label}]({ROOT_LINK}/{name}/{path})"
    print("## " + ("Reused development 24" if name=="fresh24" else "Original development 16") + "\n")
    if name=="fresh24":
        decision = s["decision"]
        count = sum(v > 0. for condition in decision["lower_95"].values() for v in condition.values())
        print(f"**Use {LABELS[decision['selected_for_both']].lower()} in both conditions.** "
              f"{count} of the ten required lower interval endpoints exceeded zero. "
              "The decision requires all five paired contrast-error comparisons to pass in each condition.\n")
    print("Each cell gives comparator minus projected local mean contrast error and its paired 95% interval. "
          "A positive value favors projected local. " + link("Per-case differences","paired_per_case.csv"))
    rows = []
    for comparator in PRIMARY:
        cells = [LABELS[comparator]]
        for co in CONDITIONS:
            m = s["paired"][co][comparator+" minus local_projected"]["contrast_error"]
            lo,hi = m["paired_95"]
            cells.append(f"{m['mean']:+.5f} [{lo:+.5f}, {hi:+.5f}]")
        rows.append(cells)
    show_table(["Comparator","Clean","5%"],rows)
    print("### Image and field error\n")
    print("Values are clean / 5% means. The measured TX0 denominator uses the stored observation for that condition. "
          "The unused 15 transmitters use the clean reference. "+link("All case scores","per_case.csv"))
    rows=[]
    for a in ARMS:
        def values(k):
            return " / ".join(fmt(s["summaries"][co][a]["metrics"][k]["mean"]) for co in CONDITIONS)
        failed = " / ".join(str(s["summaries"][co][a]["failures"]) for co in CONDITIONS)
        rows.append([LABELS[a],values("contrast_error"),values("field_measured"),values("field_unseen15"),
                     values("support_iou"),failed])
    show_table(["Arm","Contrast","Measured TX0","Unused 15","Support IoU","Failures"],rows)
    worst = max(r["worst_tx"] for r in s["truth_forward"])
    print(f"The worst relative truth-map replay error over cases and transmitters was {worst:.3g}. "
          +link("Truth checks, medians, release metrics and signed pair statistics","summary.json")+"\n")
    for co in CONDITIONS:
        data = s["paired"][co]["selector minus local_projected"]
        def field_interval(key):
            r = data[key]
            lo, hi = r["paired_95"]
            return f"{r['mean']:+.5f} [{lo:+.5f}, {hi:+.5f}]"
        print(f"{LABELS[co]} selector minus projected field error was {field_interval('field_measured')} "
              f"on the measured row and {field_interval('field_unseen15')} on the unused 15.\n")
    print("### Charged time and work\n")
    print("Times are mean seconds per prediction. Base includes April and any BEM reconstruction and scalar fit. "
          "Full correction includes inherited correction, April gain when used, and local work. "
          +link("Case costs, memory, device and stage counts","costs.json"))
    rows = []
    work_rows = []
    for co in CONDITIONS:
        for arm in ARMS:
            g = [r for r in costs if r["condition"]==co and r["arm"]==arm]
            def avg(key):
                values = [r["costs"].get(key) for r in g]
                return fmt(mean(values),3) if all(v is not None for v in values) else "—"
            row = [LABELS[co],LABELS[arm],avg("april_seconds"),avg("bem_seconds"),avg("base_correction_seconds"),
                   avg("local_seconds"),avg("correction_seconds"),avg("total_seconds")]
            rows.append(row)
            if arm in LOCAL:
                if any("stage_counts" not in r for r in g):
                    work_rows.append([LABELS[co], LABELS[arm]] + ["see case costs"]*6)
                    continue
                def counts(keys):
                    return "/".join(str(sum(r["stage_counts"][key] for r in g)) for key in keys)
                local_base = sum(r["stage_counts"]["base_forward"] for r in g) if arm != "april_gain_local" else 0
                work_rows.append([LABELS[co], LABELS[arm], counts(("inherited_forward","inherited_tangent")),
                    counts(("gain_base_and_trial_forward","gain_tangent")),local_base,
                    counts(("local_trial_forward","local_adjoint_rhs")),
                    counts(("total_correction_forward","total_correction_tangent","total_correction_adjoint_rhs")),
                    counts(("gain_to_local_reused",))])
    show_table(["Condition","Arm","April","BEM","Base correction","New work","Full correction","Total"],rows)
    print("Counts below sum actual native solves across cases. The gain stage includes its first base replay. "
          "The local base column charges the additional base replay when required.")
    show_table(["Condition","Arm","Inherited F/T","Gain F/T","Local base F","Local trials F / adjoint RHS",
                "Full correction F/T/adjoint RHS","Reused gain base"],work_rows)
    print("F and T denote forward and tangent solves. Each receiver adjoint is one right-hand side. "
          "The April network pass, Phi multiplication and BEM work retain their own units in the case receipts. "
          "An arm pays each required shared phase once.\n")
    for co in CONDITIONS:
        paid = [r for r in costs if r["condition"]==co and r["arm"]=="april_gain_local" and r.get("stage_counts")]
        if paid:
            gain_times = [r["stage_seconds"]["april_base"] + r["stage_seconds"].get("global_gain",0.) for r in paid]
            local_times = [r["costs"]["local_seconds"] - t for r,t in zip(paid,gain_times)]
            gains = [r["gain"]["gain"] for r in decisions if r["condition"]==co and r["arm"]=="april_gain_local" and r.get("gain")]
            print(f"{LABELS[co]} April gain fitting and its base replay averaged {mean(gain_times):.4f} s. "
                  f"The remaining local and setup work averaged {mean(local_times):.4f} s. "
                  f"Retained gains ranged from {min(gains):.4f} to {max(gains):.4f}.\n")
        baseline = [r["constituent_costs"] for r in costs if r["condition"]==co and r["arm"]=="selector"]
        if all("bem" in b and "april" in b for b in baseline):
            bwork = sum(b["bem"]["work"] for b in baseline)
            lower = sum(bool(b["bem"].get("work_is_lower_bound")) for b in baseline)
            net = sum(b["april"]["work"]["network_passes"] for b in baseline)
            phi = sum(b["april"]["work"]["phi_matvecs"] for b in baseline)
            print(f"{LABELS[co]} two-source arms also charged {bwork} BEM work units over the cohort "
                  f"({lower} lower-bound case receipts), {net} April network passes and {phi} Phi multiplications. "
                  "The April-only arms charged the same April work. All prediction receipts specify one CPU thread.\n")
    print("### Support, accepted changes and departure from the blend\n")
    rows=[]
    for co in CONDITIONS:
        for arm in LOCAL:
            ds = [r for r in decisions if (r["condition"],r["arm"])==(co,arm)]
            ss = [r for r in support if (r["condition"],r["arm"])==(co,arm)]
            joint = [r for r in ss if r["clipped_and_bem_wrong"]=="True"]
            geom = [r["scorer_map_diagnostics"] for r in ds if r.get("scorer_map_diagnostics",{}).get("update_l2",0)>0]
            def median(key):
                return fmt(float(np.median([r[key] for r in geom]))) if geom else "—"
            rows.append([LABELS[co],LABELS[arm],sum(bool(r.get("accepted")) for r in ds),
                sum(r["restored_count"]=="True" for r in ss),sum(r["lost_count"]=="True" for r in ss),
                f"{sum(r['correct']=='True' for r in joint)}/{len(joint)}",
                median("off_chord_fraction"),median("outside_pixel_interval_fraction")])
    show_table(["Condition","Arm","Accepted local","Restored count","Lost count","Correct on both-wrong",
                "Median off chord","Median outside interval"],rows)
    print("Count changes are relative to the scalar or clipped-April input. Both-wrong cases are those where "
          "clipped April and BEM each missed the truth count. Fractions use nonzero retained local changes from "
          "the scalar base. " + link("Support by case","support_per_case.csv")+" · "+link("Gains, ranks and trials","decisions.json")+"\n")
    for co in CONDITIONS:
        ds = [r for r in decisions if r["condition"]==co and r["arm"]=="local_projected" and r.get("opportunities")]
        different = sum(any(r["opportunities"]["raw"][key]!=r["opportunities"]["projected"][key]
                            for key in ("row","column","sign")) for r in ds)
        stops = Counter(r.get("stop_reason","failed") for r in decisions if r["condition"]==co and r["arm"]=="local_projected")
        print(f"{LABELS[co]} raw and projected rankings chose different centre/sign pairs in {different}/{len(ds)} cases. "
              f"Projected stops were "+", ".join(f"{n} {reason.replace('_',' ')}" for reason,n in sorted(stops.items()))+".\n")
    for co in CONDITIONS:
        f = s["freezes"][co]
        print(f"{LABELS[co]} freeze `{f['freeze_commit'][:9]}`, SHA-256 `{f['freeze_sha256']}`.\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohorts", nargs="+", choices=("original16","fresh24"))
    args = parser.parse_args()
    print("# Independent scores for local contrast updates\n")
    print("Scored on 1 December 2026. Each cohort retains its ordered development cases and its two paired conditions. "
          "The 24 were already inspected in activity 09. "
          "[Decision rule](plan.md) · [Scoring protocol](plan_scoring.md)\n")
    print("The final-source manufactured gain trials passed at target gains 0.82 and 1.22. "
          "At the exact public cap a decreasing gain shrank the pixel and a growing gain left it capped. "
          f"[Final source and numerical checks]({ROOT_LINK}/manufactured_gain_final.json)\n")
    print("The first original16 scoring pass verified the freezes and stopped while writing the first decision record. "
          "The corrected pass used the same freezes. "
          f"[Failed scoring attempt]({ROOT_LINK}/original16_scoring_attempt1.json)\n")
    for name in ("fresh24","original16"):
        if name in args.cohorts:
            display_cohort(name)


if __name__=="__main__":
    main()
