"""Checks of the report's read-outs on made-up tables."""
import pytest

from experiments.tell_missed_from_ambiguous import report as R     # first: limits the threads
from experiments.tell_missed_from_ambiguous import label as L


def test_it_refuses_to_read_the_truth_before_the_results_are_written(tmp_path):
    (tmp_path/'labels.json').write_text('{}')
    with pytest.raises(ValueError, match='answers.json, gaps.json'):
        R.report(tmp_path, tmp_path)


def test_wall_time_adds_relaunches():
    log = '=== part_a ends with exit 3 after 10 s, x\n=== launch\n=== part_a ends with exit 0 after 5 s, x\n=== labels ends with exit 0 after 1 s, x\n'
    assert R.wall_seconds(log) == dict(part_a=15, labels=1)


def test_work_of_a_table_counts_fits_without_an_end(tmp_path):
    good = dict(seed=1, index=0, valid=True, problem=None, misfit=9., misfit_fine=9., count=20, area=1e-3, outcome='x', stop='y', stages=[], peak_memory_mb=1.,
                seconds=61., cap_hits=0, state=dict(permittivity=8.), work=dict(factorisations=7, forward_right_hand_sides=14, reciprocal_right_hand_sides=4))
    L.write_table(tmp_path/'t.csv.gz', L.FIELDS, [L.row('few', good), L.row('few', dict(seed=1, index=1, valid=False, problem='exception'))])
    work = R.table_work(tmp_path/'t.csv.gz')
    assert (work['fits'], work['factorisations'], work['fits_over_60_s'], work['problems']) == (2, 7, 1, {'exception': 1})


def answer(seed, label, starts, changes, source=None, layout='many', doubt=False):
    return dict(seed=seed, layout=layout, label=label, budget=20, passing_starts=starts, passing_changes=changes, differing_states_from=source,
                label_doubt=doubt, changed_state=0, failed_fits=0, changes=[dict(skipped=None), dict(skipped='crosses itself')])


def test_readouts():
    labels = dict(cases=[dict(seed=1, layout='few', label='ambiguous', outcome='ambiguous'), dict(seed=2, layout='few', label='ambiguous', outcome='ambiguous'),
                         dict(seed=1, layout='many', label='missed', outcome='unique'), dict(seed=5, layout='many', default_passes=True)])
    cases = [answer(1, 'ambiguous', 3, 1, 'starts', 'few'), answer(2, 'ambiguous', 3, 1, 'finite change', 'few'),
             answer(1, 'missed', 0, 2, doubt=True), answer(3, 'stuck_everywhere', 0, 1), answer(4, 'stuck_everywhere', 0, 0)]
    r = R.readouts(labels, dict(budgets=[20], cases=cases))[20]
    assert r['ambiguous'] == dict(cases=2, differing_states_from={'starts': 1, 'finite change': 1}, same_seed_on_many={'unique': 1, 'not searched': 1})
    assert r['missed'] == dict(cases=1, budget_holds_a_passing_state=1, from_its_starts=0)
    assert r['stuck_everywhere']['a_finite_change_passes'] == 1 and r['label_doubts'] == [[1, 'many', 'missed']]
    assert r['finite_changes'] == dict(cases_without_a_valid_state=0, refitted=5, skipped={'crosses itself': 5})
