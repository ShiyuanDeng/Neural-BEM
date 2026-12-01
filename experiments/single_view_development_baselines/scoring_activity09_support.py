"""Count paired support errors from the already scored development maps."""
import argparse
import csv

from classical_io import RUNS, file_sha, write_json
from scoring_activity09_pairs import ARMS, CONDITIONS

SCORES = RUNS/"2026-12-01_correct_learned_images_with_boundary_fits/scores"


def analyze(path):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    index = {(r["condition"], r["case"], r["arm"]): r for r in rows}
    if len(index) != len(rows):
        raise ValueError("Repeated scored case/arm/condition")
    result = {}
    for co in CONDITIONS:
        cases = [r["case"] for r in rows if r["condition"]==co and r["arm"]=="april_clipped"]
        cases_detail = []
        for case in cases:
            by_arm = {arm:index[co,case,arm] for arm in ARMS if (co,case,arm) in index}
            truth = int(by_arm["bem"]["true_components"])
            if any(int(r["true_components"])!=truth for r in by_arm.values()):
                raise ValueError("Constituents have different reference counts")
            counts = {a:int(r["predicted_components"]) for a,r in by_arm.items()}
            wrong = {a:n!=truth for a,n in counts.items()}
            cases_detail.append(dict(case=case,true_components=truth,predicted_counts=counts,
                clipped_and_bem_both_wrong=wrong["april_clipped"] and wrong["bem"],
                released_and_bem_both_wrong=wrong["april"] and wrong["bem"]))
        pairs = {}
        for arm in ("april","april_clipped"):
            breakdown = dict(both_correct=0,only_april_wrong=0,only_bem_wrong=0,both_wrong=0)
            joint, recovered = [], {a:[] for a in ("selector","scalar","regional","regional_april")}
            for r in cases_detail:
                counts, truth = r["predicted_counts"], r["true_components"]
                a,b = counts[arm]!=truth, counts["bem"]!=truth
                label = ("both_wrong" if b else "only_april_wrong") if a else ("only_bem_wrong" if b else "both_correct")
                breakdown[label] += 1
                if a and b:
                    joint.append(r["case"])
                    for method in recovered:
                        if counts.get(method)==truth:
                            recovered[method].append(r["case"])
            pairs[arm+"_and_bem"] = dict(**breakdown,both_wrong_cases=joint,correct_among_both_wrong=recovered)
        result[co] = dict(n=len(cases),pairs=pairs, cases=cases_detail)
    return dict(per_case_sha256=file_sha(path),definition="Four-connected pixels strictly above each image's half-peak positive contrast.",conditions=result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort",required=True,choices=("original16","fresh24"))
    folder=SCORES/parser.parse_args().cohort
    write_json(folder/"support_counts.json",analyze(folder/"per_case.csv"))
