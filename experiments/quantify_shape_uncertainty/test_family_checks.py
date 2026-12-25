"""Checks of the sample of D and of the comparisons between families, on made-up records.

    OMP_NUM_THREADS=1 PYTHONPATH=solvers:. python -m pytest experiments/quantify_shape_uncertainty/test_family_checks.py -q
"""
import json
import os
import subprocess
import sys

import numpy as np
import pytest

from experiments.quantify_shape_uncertainty import family_checks as FC      # first: limits the threads
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import pools as P
from experiments.quantify_shape_uncertainty import refit as R
from experiments.quantify_shape_uncertainty.test_pools import check, circle, line
from experiments.tell_missed_from_ambiguous import label as L

DEVELOPMENT = 'results/active_sensing/2026-12-23_dry_run_series_budget_throwaway'


def test_the_sample_by_hand():
    ends = [(i, 10.+i, 20.) for i in range(20)]                         # areas rise with the start number
    ends[7] = (7, 17., 5.)                                              # the lowest S
    # Chosen 0, 19, 7. The rest are 17 ends (1..6, 8..18), k = 5: ranks 0, 4, 8, 12, 16.
    assert FC.sample(ends) == sorted([0, 19, 7]+[1, 5, 10, 14, 18])
    assert FC.sample(ends[::-1]) == FC.sample(ends)
    assert FC.sample(ends[:8]) == list(range(8)) and FC.sample([]) == []
    nine = FC.sample(ends[:9])                                          # 0, 8, 7; the rest 1..6, k = 5: ranks 0, 1.25, 2.5, 3.75, 5
    assert nine == [0, 1, 2, 4, 5, 6, 7, 8]
    with pytest.raises(ValueError):
        FC.sample([(1, 2., 3.), (1, 2., 3.)])


def test_ties_go_to_the_lower_start_number():
    ends = [(i, 10., 20.) for i in range(12)]                           # all equal: start 0 is all three, so k = 7 of 11 ends
    ranks = [int(np.floor(j*10/6+0.5)) for j in range(7)]               # 0, 2, 3, 5, 7, 8, 10
    assert ranks == [0, 2, 3, 5, 7, 8, 10] and FC.sample(ends) == [0]+[1+r for r in ranks]


def test_always_eight_distinct_ends():
    generator = np.random.default_rng(3)
    for n in range(9, 200, 7):
        ends = [(i, a, s) for i, (a, s) in enumerate(generator.integers(1, 30, (n, 2)))]
        chosen = FC.sample(ends)
        areas = [a for _, a, _ in ends]
        assert len(set(chosen)) == 8 and min(areas) in [areas[i] for i in chosen] and max(areas) in [areas[i] for i in chosen]


def test_the_list_on_the_development_run():
    listed = FC.ends_of_D(DEVELOPMENT)
    assert [(c['seed'], c['layout'], c['sampled'], len(c['starts']), c['passing_ends']) for c in listed] == [
        (0, 'few', True, 8, 37), (1, 'few', True, 8, 38)]
    for c in listed:
        passing = {r['index'] for r in L.read_records(L.case_folder(DEVELOPMENT, (c['seed'], c['layout'])), 200) if P.C.passes(r)}
        assert set(c['starts']) <= passing


def test_named_cases_are_for_development_runs_only(tmp_path):
    listed = FC.ends_of_D(DEVELOPMENT, named=[[1, 'many'], [0, 'middle'], [0, 'few']])
    assert [(c['seed'], c['layout'], c['sampled'], len(c['starts'])) for c in listed] == [
        (0, 'few', True, 8), (1, 'few', True, 8), (0, 'middle', False, 39), (1, 'many', False, 31)]       # every end off FEW
    with pytest.raises(ValueError, match='development runs only'):
        FC.ends_of_D(DEVELOPMENT, test_seeds=True, named=[[0, 'middle']])
    out = tmp_path/'d_list.json'
    refused = subprocess.run([sys.executable, '-m', 'experiments.quantify_shape_uncertainty.family_checks', 'list', '--run', DEVELOPMENT, '--out', str(out),
                              '--cases', '0:middle', '--test-seeds'], env=dict(os.environ, PYTHONPATH='solvers:.'), capture_output=True, text=True)
    assert refused.returncode == 2 and 'refused with --test-seeds' in refused.stderr and not out.exists()


def test_a_labelled_case_is_refused(tmp_path):
    (tmp_path/'labels.json').write_text(json.dumps(dict(cases=[dict(seed=107, layout='middle', outcome='ambiguous')])))
    with pytest.raises(ValueError, match='test case'):
        FC.ends_of_D(tmp_path)


# --- A beside D ----------------------------------------------------------------------------------------

def line_D(radius, S_=20., **options):
    q = np.r_[circle(radius)[:7], 0, 0, np.log(9.)]
    one = line(circle(radius), S_, **options)
    one['ends']['nearest'].update(q=q.tolist(), H=np.diag([1e6]*9+[1e4]).tolist())
    return one


def read(lines, family, sampled=False):
    checks = {(one['first'], 'nearest'): check(lines[one['first']]) for one in P.group(lines)[0]}
    return FC.read_D(lines, checks, sampled) if family == F.D else P.read_pool(lines, checks, F.A)


def test_pairs_both_ways():
    one_A, two_A = read(dict(a=line(circle(0.03))), F.A), read(dict(a=line(circle(0.03)), b=line(circle(0.036), 21.)), F.A)
    one_D, two_D = read(dict(a=line_D(0.03)), F.D), read(dict(a=line_D(0.03), b=line_D(0.036, 21.)), F.D)
    assert [FC.beside(a, d)['pair'] for a, d in ((two_A, one_D), (one_A, two_D), (two_A, two_D), (one_A, one_D))] == list(FC.PAIRS)
    assert [FC.beside(a, d)['row_agrees'] for a, d in ((two_A, one_D), (two_A, two_D), (one_A, one_D))] == [False, True, True]
    failed = read(dict(a=line_D(0.03), b=line_D(0.036, 21.), c=line_D(0.03, outcome=R.EDGE)), F.D)
    assert failed['status'] == P.PARTIAL and FC.beside(one_A, failed)['pair'] == FC.D_ONLY
    json.dumps(FC.beside(one_A, failed), allow_nan=False)


def test_a_sampled_case_is_never_complete():
    one, two = (read(lines, F.D, sampled=True) for lines in (dict(a=line_D(0.03)), dict(a=line_D(0.03), b=line_D(0.036, 21.))))
    row = lambda reading: reading['readings']['fit']['densities'][P.FLAT]['row']
    assert (one['status'], one['all_sampled_ends_are_candidates'], row(one)) == ('sampled', True, None)
    of = lambda reading: reading['readings']['fit']['densities'][P.FLAT]['class']
    assert (of(one), of(two)) == (P.NONE_FOUND, P.ABOVE_HEAVY)          # a sample claims no absence
    assert (two['status'], row(two)) == ('sampled', 1)                  # a pair found there still counts
    assert FC.beside(read(dict(a=line(circle(0.03))), F.A), one)['row_agrees'] is None


def test_check_C_beside_A():
    a = read(dict(a=line(circle(0.03))), F.A)
    line_C = line_D(0.031, 19.)
    line_C['ends']['nearest']['slowest'] = 0.5
    good, not_minimum = (FC.beside_C(a, line_C, dict(minimum=m, reason=r), 0.1) for m, r in ((True, None), (False, 'a small step descends')))
    assert (good['outcome'], good['A']['S'], good['C']['S'], good['C']['width']) == (R.CANDIDATE, 20., 19., 0.1)
    assert (not_minimum['outcome'], not_minimum['reason']) == (R.NO_MINIMUM, 'a small step descends')
    nothing = FC.beside_C(a, dict(outcome=R.NO_START, counts=None, ends={}), None, None)
    assert (nothing['outcome'], nothing['C']) == (R.NO_START, None)
