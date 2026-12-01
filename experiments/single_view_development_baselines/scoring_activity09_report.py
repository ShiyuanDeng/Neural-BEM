"""Render an activity 09 report from the independently published cohort scores."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from classical_io import ROOT, RUNS

REL = Path("results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits")
LABEL = dict(april="April released",april_clipped="April clipped",bem="Bounded BEM",fixed="Half blend",
             selector="Endpoint selector",scalar="Scalar fit",regional="BEM regions",regional_april="April bins")
COND = dict(clean="Clean",noise05="5%")
MAIN = ("contrast_error","field_measured","field_unseen15")


def formatted(x):
    if x is None:
        return "unavailable"
    if x != 0 and abs(x)<0.001:
        return f"{x:.2g}"
    return f"{x:.4f}"


def cell(v):
    lo,hi=v["paired_95"]
    return f'{formatted(v["mean"])} [{formatted(lo)}, {formatted(hi)}]'


def original_parity(rows):
    earlier = RUNS/"2026-12-01_single_view_development_baselines/scores"
    index = {(r["condition"],r["case"],r["arm"]):r for r in rows}
    errors = []
    for arm, filename, old_arm in (("april","april.json","april"),
            ("april_clipped","activity08/april_clipped.json","april_clipped"),
            ("bem","activity08/v3.json","v3_bounded_raw")):
        reference = [r for r in json.loads((earlier/filename).read_bytes())["rows"] if r["method"]==old_arm]
        if len(reference)!=32:
            raise ValueError("Expected 32 earlier scores for "+arm)
        for old in reference:
            co = "clean" if old["condition"]=="development" else "noise05"
            row = index[co,old["case"],arm]
            if row["input_sha256"] != old["input_sha256"]:
                raise ValueError("Original standalone score used a different observation")
            errors.extend(abs(float(row[k])-old[k]) for k in (*MAIN,"release_rrmse","release_psnr","release_ssim"))
    return max(errors)


def render(cohort):
    path = ROOT/REL/"scores"/cohort
    prefix = "../../../../"+str(REL/"scores"/cohort)+"/"
    s=json.loads((path/"summary.json").read_bytes())
    costs=json.loads((path/"costs.json").read_bytes())
    with (path/"per_case.csv").open() as stream:
        rows=list(csv.DictReader(stream))
    n=len(s["cases"])
    title="Previously selected 16" if n==16 else "Fresh hash-drawn 24"
    c=s["freezes"]["clean"]["freeze_commit"][:9]
    z=s["freezes"]["noise05"]["freeze_commit"][:9]
    failure_n=sum(r["failed"]=="True" for r in rows)
    checked=max(r["worst_tx"] for r in s["truth_forward"])
    replay=max(float(r["max_abs_recorded_row_error_difference"] or 0) for r in rows)
    lines=[f"## {title}", "",
        f"After investigator-codex released this cohort, the scorer verified clean freeze `{c}` and noisy freeze `{z}`. "
        f"It scored all {len(rows)} published case/arm/condition records with {failure_n} frozen failures. "
        f"[Per-case scores]({prefix}per_case.csv) · [Freeze and truth-forward receipts]({prefix}summary.json)", "",
        "| Condition | Arm | Mean contrast error | Measured TX0 | Unused 15 | Mean charged seconds | Mean correction seconds |",
        "|---|---|---:|---:|---:|---:|---:|"]
    labels = {}
    for co in COND:
        pairs = s["paired"][co]
        labels[co] = [LABEL[m] for m in ("april","april_clipped","bem","fixed","selector","scalar","regional_april")
                      if pairs[m+" minus regional"]["contrast_error"]["paired_95"][0] > 0]
    means = [s["summaries"][co]["regional"]["metrics"]["contrast_error"]["mean"] for co in COND]
    text = f"Mean regional contrast error was {means[0]:.4f} clean and {means[1]:.4f} noisy. "
    if labels["clean"]==labels["noise05"] and labels["clean"]:
        text += "It had positive paired improvements in both conditions against "+", ".join(labels["clean"])+"."
    else:
        text += "Comparators with positive paired improvements were "+(", ".join(labels["clean"]) or "none")
        text += " clean and "+(", ".join(labels["noise05"]) or "none")+" noisy."
    if all(not set(labels[co]).intersection(("Endpoint selector","Scalar fit")) for co in COND):
        text += " Neither condition established an incremental regional image advantage over the selector or scalar fit."
    lines[4:4] = [text,""]
    for co,group in s["summaries"].items():
        for arm,r in group.items():
            vals=[r["metrics"][k]["mean"] for k in MAIN] + [r["costs"][k]["mean"] for k in ("wall_seconds","correction_seconds")]
            lines.append("| "+" | ".join([COND[co],LABEL[arm],*map(formatted,vals)])+" |")
    lines += ["", "### Paired comparisons with the proposed regional correction", "",
        "Positive differences favor the BEM-region correction. Each cell gives the mean difference and its paired 95% interval. "
        f"The complete table includes all 28 pairs per condition and their time differences. [Per-case differences]({prefix}paired_per_case.csv)", "",
        "| Condition | Comparator | Contrast error | Measured TX0 | Unused 15 |",
        "|---|---|---:|---:|---:|"]
    for co in COND:
        for ctrl in ("selector","scalar","regional_april","fixed","bem","april_clipped","april"):
            v=s["paired"][co][f"{ctrl} minus regional"]
            lines.append("| "+" | ".join([COND[co],LABEL[ctrl],*[cell(v[k]) for k in MAIN]])+" |")
    lines += ["","### Scalar correction against endpoint selection","",
              "Here the difference is selector minus scalar. Positive values favor scalar.",
              "", "| Condition | Contrast error | Measured TX0 | Unused 15 |", "|---|---:|---:|---:|"]
    for co in COND:
        item=s["paired"][co]["selector minus scalar"]
        lines.append("| "+" | ".join([COND[co],*[cell(item[k]) for k in MAIN]])+" |")
    lines += ["", "### Selection, masks and work", ""]
    for co in COND:
        sel=s["selector"][co]
        bs=s["decisions"][co]["regional"]
        ap=s["decisions"][co]["regional_april"]
        rw=[r for r in costs if r["condition"]==co and r["arm"]=="regional"]
        corr=s["summaries"][co]["regional"]["costs"]
        work=[r["work"]["correction"] for r in rw if r["work"]]
        lines += [
            f'{COND[co]} endpoint selection agreed with the independent measured-row choice on {sel["replay_match"]}/{sel["valid_pairs"]}. '
            f'It selected the lower contrast error on {sel["lower_error_selections"]}/{sel["valid_pairs"]-sel["image_ties"]} non-tied cases. '
            f'The Spearman correlation of the BEM-minus-April replay and contrast-error gaps was {formatted(sel["gap_spearman"])}.', "",
            f'{COND[co]} BEM masks accepted a further weight update on {bs["accepted_update_cases"]}/{n} cases. '
            f'April bins did so on {ap["accepted_update_cases"]}/{n}. '
            f'BEM exterior weights reached zero on {bs["exterior_zero_cases"]}/{n}. '
            f'The April partition contained an empty bin on {ap["empty_partition_cases"]}/{n}.', "",
            f'{COND[co]} regional mean charged time was {formatted(corr["wall_seconds"]["mean"])} s, including '
            f'{formatted(corr["april_seconds"]["mean"])} s for April, {formatted(corr["bem_seconds"]["mean"])} s for BEM '
            f'and {formatted(corr["correction_seconds"]["mean"])} s for correction. '
            f'Mean suite elapsed time with both constituents cached was {formatted(corr["suite_elapsed_seconds"]["mean"])} s.', "",
            f'{COND[co]} regional correction averaged {np.mean([x["forward_solves"] for x in work]):.2f} forward and '
            f'{np.mean([x["tangent_solves"] for x in work]):.2f} tangent solves per successful case. '
            f'Mean reported peak RSS was {formatted(corr["peak_memory_gib"]["mean"])} GiB.', ""]
    lines += [f"The largest per-transmitter truth-forward error was {checked:.3g}. Recomputed fit, confirmation and all-row errors agreed with the returned records to {replay:.3g} absolute. "
              f"[Selector choices]({prefix}selector_per_case.csv) · [Weights, fallbacks and masks]({prefix}decisions.json) · [Full work and cost receipts]({prefix}costs.json)", ""]
    support=json.loads((path/"support_counts.json").read_bytes())
    lines += ["### Support counts of both endpoints","",
              f"Counts use four-connected support above half of each map’s own peak contrast. "
              f"The April-clipped and BEM images are the inputs to every blend. "
              f"[Case counts and outputs on joint errors]({prefix}support_counts.json)","",
              "| Condition | April endpoint | Both correct | Only April wrong | Only BEM wrong | Both wrong | Cases both wrong |",
              "|---|---|---:|---:|---:|---:|---|"]
    for co in COND:
        for key,label in (("april_and_bem","Released"),("april_clipped_and_bem","Clipped")):
            v=support["conditions"][co]["pairs"][key]
            values=[str(v[x]) for x in ("both_correct","only_april_wrong","only_bem_wrong","both_wrong")]
            lines.append("| "+" | ".join([COND[co],label,*values,", ".join(v["both_wrong_cases"]) or "none"])+" |")
    recovery=[]
    for co in COND:
        v=support["conditions"][co]["pairs"]["april_clipped_and_bem"]
        counts=v["correct_among_both_wrong"]
        recovery.append(f'{COND[co]} among the {v["both_wrong"]} joint errors, selector recovered the count on '
                        f'{len(counts["selector"])}, scalar on {len(counts["scalar"])}, BEM regions on '
                        f'{len(counts["regional"])} and April bins on {len(counts["regional_april"])}.')
    if all(not values for co in COND for values in
           support["conditions"][co]["pairs"]["april_clipped_and_bem"]["correct_among_both_wrong"].values()):
        lines += ["","The selector, scalar fit and both regional fits retained a wrong count on every case "
                  "where both clipped April and BEM had the wrong count.",""]
    else:
        lines += [""," ".join(recovery),""]
    if cohort=="original16":
        max_delta = original_parity(rows)
        lines.extend([f"Across the 96 original standalone scores, the largest difference from the published activity 07/08 "
                      f"contrast, measured-field, unused-field and three release metrics was {max_delta:g}.",""])
    return "\n".join(lines)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-fresh",action="store_true")
    args=parser.parse_args()
    header="""# Independent scoring of prior-assisted boundary corrections

Scored on 1 December 2026, using 32 measurements from transmitter 0. The primary comparison tests whether the regional correction improves contrast-image error over both the endpoint selector and the scalar correction. The secondary scores compare the common forward prediction on the measured TX0 row and the 15 unused clean transmitters. [Study plan](plan.md) · [Scoring plan](plan_scoring.md)

Each cohort and condition uses all its cases in the locked order. Intervals are 95% percentile intervals from 10,000 paired case resamples, seed 20261201. A lower endpoint above zero supports the named development advantage. The same cases supply the two noise conditions. The four-row confirmation groups were available during constituent estimation.

Every fitted combination uses the bounded BEM image and the pretrained April image clipped to [1, 1.5]. The regional control partitions those same two images using April intensity bins. The April model's exact training membership and training cost are unknown. All reported times are CPU inference costs and charge both original constituent times where needed. [April provenance](plan_april.md)
"""
    if args.include_fresh:
        header=header.replace("Scored on 1 December 2026", """On the 24 fresh cases, regional correction improved contrast-image error against each standalone endpoint and the fixed blend in both noise conditions. Its paired intervals against endpoint selection and scalar correction included zero. The fresh selector picked the lower-error endpoint on 24/24 clean and 19/24 noisy cases.

Clean regional correction lowered measured-row error by 0.0081 relative to the selector. The corresponding interval on 15 unused views included zero. Mean charged regional time was 8.075 s clean and 9.509 s noisy, including 0.053 s and 0.051 s of correction.

Scored on 1 December 2026""")
    sections=[header,render("original16")]
    if args.include_fresh:
        sections.append(render("fresh24"))
    print("\n".join(sections))
