"""Break the 24 scored cases of the final comparison down by the number of true objects. No solve.

Reads the frozen maps of activity 12 (checked against its freeze), its saved scores, and the truth of
those 24 cases only. Two readings of a map are used, both fixed in
docs/iterations/recover_multiple_interfaces/13_score_topology_cases/plan.md.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FINAL = ROOT/'results/multiple_interfaces/2026-12-01_run_final_single_view_comparison'
OUT = ROOT/'results/multiple_interfaces/2026-12-01_score_topology_cases/breakdown'
sys.path[:0] = [str(HERE), str(HERE.parent/'reconstruct_single_view')]
import neutral_inputs as N  # noqa: E402
import topology as T  # noqa: E402

ARMS = ('finalist', 'bounded_raw', 'april_clipped')
CONDITIONS = ('evaluation', 'evaluation_noise05')
GROUPS = ('one', 'two', 'three_or_more')


def group(count):
    return GROUPS[min(count, 3)-1]


def frozen_map(entry):
    path = FINAL/entry['file']
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
        raise ValueError(f'{path} is not the frozen file.')
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z['relative_permittivity'], float)


def summarise(rows, key):
    """Per group of true object count under one reading: counts, overlap and mean contrast error."""
    table = {}
    for name in GROUPS:
        members = [r for r in rows if group(r[f'{key}_true_objects']) == name]
        if not members:
            table[name] = dict(n=0)
            continue
        table[name] = dict(
            n=len(members), cases=[r['case'] for r in members],
            count_correct=sum(r[f'{key}_map_objects'] == r[f'{key}_true_objects'] for r in members),
            all_matched_none_false=sum(r[f'{key}_missed'] == 0 and r[f'{key}_false'] == 0 for r in members),
            objects_found=sum(r[f'{key}_found'] for r in members), objects_total=sum(r[f'{key}_true_objects'] for r in members),
            false_objects=sum(r[f'{key}_false'] for r in members),
            cases_with_map_holes=sum(bool(r[f'{key}_map_holes']) for r in members),
            mean_support_iou=float(np.mean([r[f'{key}_iou'] for r in members])),
            mean_contrast_error=float(np.mean([r['contrast_error'] for r in members])),
            mean_contrast_error_april_released=float(np.mean([r['april_released_contrast_error'] for r in members])),
            finalist_kept_boundary_fit=sum(r['finalist_choice'] == 'bounded_raw' for r in members))
    return table


def main():
    freeze = json.loads((FINAL/'freeze.json').read_text())
    entries = {(e['condition'], e['case'], e['arm']): e for e in freeze['entries']}
    with (FINAL/'scores/per_case.csv').open() as handle:
        saved = {(r['condition'], r['case'], r['arm']): r for r in csv.DictReader(handle)}
    cohort = json.loads((FINAL/'cohort.json').read_text())['final']['evaluation']
    if [N.case_id(i) for i in cohort] != freeze['cases']:
        raise ValueError('The cohort is not the frozen one.')
    truth_maps = N.load_archive()['data']['epsilon_gt']
    truths, rows = {}, []
    for index in cohort:                                  # the 24 scored cases; no other truth is touched
        case, truth = N.case_id(index), np.asarray(truth_maps[index], float)
        if truth.min() != 1.:
            raise ValueError(f'{case}: the background is not exactly 1.')
        truths[case] = T.describe_truth(truth)
        actual, cut = T.actual_support(truth), T.half_peak(truth)
        for condition in CONDITIONS:
            maps = {arm: frozen_map(entries[condition, case, arm]) for arm in ARMS}
            choice = [arm for arm in ARMS[1:] if np.array_equal(maps['finalist'], maps[arm])]
            if len(choice) != 1:
                raise ValueError(f'{condition} {case}: the finalist equals {choice}, expected exactly one constituent.')
            for arm in ARMS:
                score = saved[condition, case, arm]
                a, h = T.match(actual, T.map_support(maps[arm], truth)), T.match(cut, T.half_peak(maps[arm]))
                published = (int(score['true_components']), int(score['predicted_components']), float(score['support_iou']))
                if (h['true_objects'], h['map_objects']) != published[:2] or abs(h['iou']-published[2]) > 1e-12:
                    raise ValueError(f'{condition} {case} {arm}: the half-peak counts differ from the saved scores.')
                rows.append(dict(condition=condition, case=case, arm=arm, finalist_choice=choice[0],
                                 contrast_error=float(score['contrast_error']),
                                 april_released_contrast_error=float(saved[condition, case, 'april']['contrast_error']),
                                 material_values=len(truths[case]['material_values']),
                                 **{f'actual_{k}': v for k, v in a.items()}, **{f'half_peak_{k}': v for k, v in h.items()}))
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT/'per_case.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(schema='topology-breakdown/1', freeze_sha256=hashlib.sha256((FINAL/'freeze.json').read_bytes()).hexdigest(),
                   cases=freeze['cases'], arms=ARMS, half_peak_matches_saved_scores=True, truth=truths,
                   truth_totals=dict(
                       with_enclosed_background=[c for c, t in truths.items() if t['enclosed_background_pixels']],
                       with_filled_core=[c for c, t in truths.items() if t['filled_cores']],
                       with_half_peak_hole=[c for c, t in truths.items() if t['half_peak_holes']],
                       objects_differ_between_readings=[c for c, t in truths.items() if t['objects'] != t['half_peak_objects']],
                       more_material_values_than_objects=[c for c, t in truths.items() if len(t['material_values']) > t['objects']],
                       by_actual_objects={g: [c for c, t in truths.items() if group(t['objects']) == g] for g in GROUPS},
                       by_half_peak_objects={g: [c for c, t in truths.items() if group(t['half_peak_objects']) == g] for g in GROUPS}),
                   groups={reading: {condition: {arm: summarise([r for r in rows if r['condition'] == condition and r['arm'] == arm], reading)
                                                 for arm in ARMS} for condition in CONDITIONS}
                           for reading in ('actual', 'half_peak')})
    (OUT/'summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    print(json.dumps(summary['truth_totals'], indent=1))
    for reading in ('actual', 'half_peak'):
        for condition in CONDITIONS:
            for arm in ARMS:
                for g, s in summary['groups'][reading][condition][arm].items():
                    if s['n']:
                        print(f'{reading:9s} {condition:18s} {arm:13s} {g:13s} n={s["n"]:2d} count ok {s["count_correct"]:2d} matched {s["all_matched_none_false"]:2d} '
                              f'found {s["objects_found"]}/{s["objects_total"]} false {s["false_objects"]} holes {s["cases_with_map_holes"]} '
                              f'iou {s["mean_support_iou"]:.3f} err {s["mean_contrast_error"]:.3f} kept fit {s["finalist_kept_boundary_fit"]}')


if __name__ == '__main__':
    main()
