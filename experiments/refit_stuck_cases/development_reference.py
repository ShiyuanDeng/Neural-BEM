"""Development seeds only: the reference pools of a control whose cases activity 01 never read. For the dry run on MIDDLE.

    PYTHONPATH=solvers:. python -m experiments.refit_stuck_cases.development_reference <lines.jsonl.gz> <run of E2> <layout> <out.json.gz>

``lines`` are activity 01's refits in family A of the stored ends of some cases (``development_checks/refit_ends.py end``). The
pool of a case holds the lines of its passing ends. It is settled with real local checks and read by activity 01's ``read_pool``;
the file has the shape of its ``pools.json.gz``.
"""
import gzip
import json
import sys
from pathlib import Path

from experiments.quantify_shape_uncertainty import refit as R          # first: limits the threads

from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import pools as P
from experiments.quantify_shape_uncertainty.local import local_check
from experiments.quantify_shape_uncertainty.parts import write_packed
from experiments.tell_missed_from_ambiguous import checks as C

from .cases import name_of


def main():
    source, e2, layout, out = sys.argv[1:]
    cases = {}
    with gzip.open(source, 'rt') as handle:
        for line in map(json.loads, handle):
            if line['kind'] == C.PASSES:
                cases.setdefault((line['seed'], layout), {})[name_of(line['index'])] = line
    label = []
    for case, lines in sorted(cases.items()):
        data, checks = R.open_case(e2, case), {}                       # refuses seeds from 100 on
        while True:
            needs = P.settle(lines, checks, {})['needs']
            if any(what == 'retry' for what, _, _ in needs):
                raise SystemExit(f'{case}: a local check failed; a retry is not made here')
            if not needs:
                break
            checks.update({(name, start): local_check(lines[name]['ends'][start]['q'], F.A, data) for _, name, start in needs})
        reading = P.read_pool(lines, checks, F.A)
        label.append(dict(seed=case[0], layout=layout, reading={k: v for k, v in reading.items() if k != 'ends'}))
        print(case, reading['status'], len(reading['groups']), 'group')
    write_packed(Path(out), dict(label=label))


if __name__ == '__main__':
    main()
