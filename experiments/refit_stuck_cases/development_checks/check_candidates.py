"""Development seeds only: activity 01's local check at one candidate of each case of a file of ``refit_ends.py end`` lines.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.refit_stuck_cases.development_checks.check_candidates <lines.jsonl.gz> <out.jsonl.gz> <workers> [first]

The candidate is the one of lowest S, or with ``first`` the one of the lowest start index: start 0's own where it has one.

Also prints, for each case, how far its candidates lie from the lowest one in that one's H (standard deviations), and
whether activity 01's probes would trust it (``pools.distrust``).
"""
import gzip
import json
import sys
from collections import defaultdict

from experiments.refit_stuck_cases.development_checks import refit_ends as D          # first: limits the threads

import numpy as np

from experiments.fit_space_time_shapes.parallel import guarded_map
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import pools as P
from experiments.quantify_shape_uncertainty.local import local_check


def check_task(item):
    seed, q, spread, members, index = item
    check = local_check(q, F.A, D.open_case(seed))
    return dict(check, widest=spread, members=members, index=index)


def main():
    lines = [json.loads(line) for line in gzip.open(sys.argv[1], 'rt')]
    found, by_start = defaultdict(list), len(sys.argv) > 4 and sys.argv[4] == 'first'
    for line in lines:
        if line['outcome'] == 'candidate':
            found[line['seed']].append(dict(line['ends'][line['counts']], index=line['index']))
    items = []
    for seed, ends in sorted(found.items()):
        ends.sort(key=lambda e: e['index'] if by_start else e['S'])
        first, H = np.array(ends[0]['q']), np.array(ends[0]['H'])
        spread = max(float(np.sqrt((np.array(e['q'])-first)@H@(np.array(e['q'])-first))) for e in ends)
        items.append((seed, ends[0]['q'], spread, len(ends), ends[0]['index']))
    checks = guarded_map(check_task, items, int(sys.argv[3]), log=print)
    with gzip.open(sys.argv[2], 'wt') as handle:
        handle.writelines(json.dumps(check)+'\n' for check in checks)
    for check in checks:
        rises = [p['rise_over_predicted'] for p in check['probes'] if p['rise_over_predicted'] is not None]
        print(f"seed {check['seed']}, start {check['index']}: minimum {check['minimum']} ({check['reason']}), members {check['members']} within {check['widest']:.1e} sd, "
              f"drop {check['predicted_drop']:.1e} / {check['predicted_drop_fine']:.1e}, weakest {check['weakest']:.3f}, worst J error {max(e for e in check['J_errors'] if e is not None):.1e}, "
              f"probe rises {min(rises):.2f} to {max(rises):.2f}, half-width of log area {1.96*check['sd_log_area']:.3f}, distrust {P.distrust(check)}, "
              f"{check['seconds']:.1f} s, {check['work']['factorisations']+check['work_fine']['factorisations']} factorisations")
    print('minima:', sum(c['minimum'] for c in checks), 'of', len(checks))


if __name__ == '__main__':
    main()
