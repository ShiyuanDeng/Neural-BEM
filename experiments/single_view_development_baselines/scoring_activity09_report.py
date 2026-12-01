"""Render an activity 09 report from the independently published cohort scores."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from classical_io import ROOT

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
    sections=[header,render("original16")]
    if args.include_fresh:
        sections.append(render("fresh24"))
    print("\n".join(sections))
