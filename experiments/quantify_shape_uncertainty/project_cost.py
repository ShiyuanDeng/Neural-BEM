"""The measured cost of the dry run, and what it says about the run on the 271 cases.

    PYTHONPATH=solvers:. python -m experiments.quantify_shape_uncertainty.project_cost --run <dry run> --timing <refits.jsonl.gz of time_development>

Reads ``work.json`` of a dry run, and for D on FEW the 75 development ends with their retries. The counts of ends are the
plan's. How the label ends split over the data sizes is not in it, so each number is a range: every record priced at the
cheapest and at the dearest data size's mean. C (a refit and its check, so two records a case) is priced on every pool with
ends, an upper bound: FEW has no C. The checks of A run from the pools with ends to all cases, at the dry run's first
members a case; a case with more groups needs more. A second start or a retry of A is in it only as often as in the dry run. Nothing of the labelled cases is read. Writes ``cost.json`` and prints it.
"""
import argparse
import gzip
import json
from pathlib import Path

LABEL_ENDS, RULE_ENDS, D_ENDS, D_FEW_ENDS = 16_975, 4_907, 2_019, 160      # plan 01; start 0 is already a label end
CASES, POOLS_WITH_ENDS = 271, 168
KINDS = ('factorisations', 'fine_factorisations', 'forward_right_hand_sides', 'reciprocal_right_hand_sides', 'seconds')


def means(work):
    """The mean of a record, by kind."""
    n = work['records']
    total = dict(factorisations=work['fit']['factorisations'], fine_factorisations=work['fine']['factorisations'], seconds=work['seconds'],
                 **{k: work['fit'][k]+work['fine'][k] for k in ('forward_right_hand_sides', 'reciprocal_right_hand_sides')})
    return {k: total[k]/n for k in KINDS}


def between(rows, count, most=None):
    """{kind: [low, high]} of ``count`` records (``most`` at the high end) at the cheapest and at the dearest of these means."""
    return {k: [n*pick(r[k] for r in rows) for n, pick in ((count, min), (most or count, max))] for k in KINDS}


def project(work, few_in_d):
    of = lambda part, layouts=('few', 'middle', 'many'): [means(work[part][x]) for x in layouts if work[part][x]['records']]
    cases = work['cases_with_ends']
    checks = sum(w['records'] for w in work['checks'].values())/cases       # distinct first members a case, over all its pools
    checks_d = sum(w['records'] for w in work['checks_d'].values())
    parts = dict(label_refits=between(of('label_refits'), LABEL_ENDS), rule_refits=between(of('rule_refits') or of('label_refits'), RULE_ENDS),
                 checks=between(of('checks'), checks*POOLS_WITH_ENDS, checks*CASES), family_c=between(of('family_c', ('middle', 'many')), 2*POOLS_WITH_ENDS),
                 family_d_middle_many=between(of('family_d', ('middle', 'many')), D_ENDS), family_d_few=between([few_in_d], D_FEW_ENDS),
                 checks_d=between(of('checks_d'), max(checks_d, 1)/max(work['cases_in_d'], 1)*38))
    total = {k: [sum(p[k][i] for p in parts.values()) for i in (0, 1)] for k in KINDS}
    return dict(parts=parts, total=total, core_hours=[v/3600 for v in total['seconds']], first_members_a_case=checks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--timing', type=Path, required=True)
    a = parser.parse_args()
    work = json.loads((a.run/'work.json').read_text())
    with gzip.open(a.timing, 'rt') as lines:
        few = [line for line in map(json.loads, lines) if (line['name'], line['layout']) == ('D', 'few')]
    add = lambda kind: {k: sum(line[kind][k] for line in few) for k in few[0][kind]}
    result = dict(measured={part: {x: dict(records=w['records'], **means(w)) for x, w in one.items() if w['records']} for part, one in work.items() if isinstance(one, dict)},
                  d_on_few=means(dict(records=len(few), fit=add('work'), fine=add('work_fine'), seconds=sum(line['seconds'] for line in few))))
    result['projection'] = project(work, result['d_on_few'])
    (a.run/'cost.json').write_text(json.dumps(result, indent=1)+'\n')
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
