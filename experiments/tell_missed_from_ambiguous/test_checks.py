"""Checks of the data check and the labels, on made-up records."""
import numpy as np
import pytest

from experiments.tell_missed_from_ambiguous import checks as C


def record(index, misfit=70., area=1., count=80, **changes):
    return dict(dict(index=index, misfit=misfit, misfit_fine=misfit, area=area, count=count, valid=True), **changes)


def search(*special, count=80):
    """200 records that all fail the check, except those given."""
    given = {r['index']: r for r in special}
    return [given.get(i, record(i, misfit=1e4, count=count)) for i in range(C.STARTS)]


def test_limits_are_the_plan_s():
    assert C.LIMITS['p95'](20) == pytest.approx(31.41, abs=.005) and C.LIMITS['p95'](80) == pytest.approx(101.88, abs=.005)
    assert C.LIMITS['p95'](40) == pytest.approx(55.76, abs=.005)
    assert C.LIMITS['discrepancy'](20) == pytest.approx(24.2)


def test_passes_needs_validity_and_both_resolutions():
    assert C.passes(record(0, 101.8)) and not C.passes(record(0, 101.9)) and C.passes(record(0, 101.9), 'p99')
    assert not C.passes(record(0, misfit_fine=102.)) and not C.passes(record(0, valid=False))
    assert not C.passes(record(0, misfit=np.nan))
    without = record(0)
    del without['misfit_fine']
    assert not C.passes(without)
    assert not C.passes(dict(index=0, valid=False, problem='exception'))


def test_differs_at_the_line_and_in_any_order():
    assert C.differs(1., 1.3) and C.differs(1.3, 1.) and not C.differs(1., 1.2999)
    assert not C.any_differ([]) and not C.any_differ([record(0)])
    # A chain of close areas still differs at its ends.
    assert C.any_differ([record(0, area=1.), record(1, area=1.2), record(2, area=1.4)])


@pytest.mark.parametrize('layout, special, name, answer', [
    ('many', [record(0, 110., area=1.3), record(5)], 'missed', C.COMPUTE),
    ('many', [record(0, 110., area=1.2), record(5)], 'failed_with_agreeing_area', C.COMPUTE),
    ('many', [record(0, valid=False, problem='permittivity out of range', area=3.), record(5)], 'default_invalid', C.COMPUTE),
    ('many', [dict(index=0, valid=False, problem='exception'), record(5)], 'default_exception', C.COMPUTE),
    ('many', [record(0, misfit_fine=np.nan), record(5)], 'default_exception', C.COMPUTE),
    ('many', [record(0, 110., area=1.3), record(5), record(6, area=1.4)], 'many_and_ambiguous', C.MEASURE),
    ('many', [record(0), record(5, area=1.2)], 'found', C.STOP),
    ('many', [], 'stuck_everywhere', C.COMPUTE),
    ('many', [record(5), record(6, area=1.3)], 'many_and_ambiguous', C.MEASURE),
    ('few', [record(5), record(6, area=.7)], 'ambiguous', C.MEASURE),
    ('few', [record(0), record(6, area=.7)], 'ambiguous', C.MEASURE),
    ('few', [record(0)], 'few_and_unique', C.STOP),
    ('few', [record(5)], 'few_and_unique', C.COMPUTE),
    ('few', [], 'few_and_stuck', C.COMPUTE),
    ('middle', [record(0), record(6, area=.7)], 'middle_and_ambiguous', C.MEASURE),
    ('middle', [record(0)], 'middle_and_unique', C.STOP),
    ('middle', [record(5)], 'middle_and_unique', C.COMPUTE),
    ('middle', [], 'middle_and_stuck', C.COMPUTE),
])
def test_labels_follow_the_plan_s_table(layout, special, name, answer):
    result = C.label(layout, search(*special))
    others = {(r['outcome'], r['right_answer']) for r in (C.label(x, search(*special)) for x in ('few', 'middle', 'many'))}
    assert others == {(result['outcome'], result['right_answer'])}       # the answer never reads the layout
    assert (result['label'], result['right_answer']) == (name, answer) and result['passing'] == sum(map(C.passes, special))
    assert result['ends'][C.PASSES] == result['passing'] and sum(result['ends'].values()) == C.STARTS


def test_states_that_fail_the_check_never_make_a_rival():
    result = C.label('many', search(record(0, 110., area=2.), record(5), record(6, misfit=102., area=3.), record(7, area=3., valid=False)))
    assert result['label'] == 'missed' and result['area_range'] == [1., 1.]


def test_a_label_needs_the_complete_search_and_counts_failed_fits():
    with pytest.raises(ValueError):
        C.label('many', search()[:-1])
    raised = dict(index=9, valid=False, problem='exception')
    unchecked = {k: v for k, v in record(10, fine_problem='exception').items() if k != 'misfit_fine'}
    invalid = record(11, valid=False, problem='crosses itself')
    ends = C.label('many', search(record(5), raised, unchecked, invalid))['ends']
    assert (ends[C.NO_END], ends[C.UNCHECKED], ends[C.INVALID], ends[C.PASSES]) == (1, 1, 1, 1)


def test_the_kind_of_an_end_and_old_records():
    assert C.end_kind(dict(index=0, valid=False, problem='exception')) == C.NO_END
    # Before the fine check had a field of its own, its failure was written over the state's validity.
    old = dict(index=0, misfit=70., count=80, area=1., valid=False, problem='exception')
    new = dict(old, valid=True, problem=None, fine_problem='exception')
    assert C.end_kind(old) == C.end_kind(new) == C.UNCHECKED and C.has_valid_end(old) and C.has_valid_end(new)
    assert C.end_kind(record(0, np.nan)) == C.UNCHECKED and C.end_kind(record(0, 102.)) == C.FAILS
    assert C.end_kind(record(0, valid=False, problem='crosses itself')) == C.INVALID
    # The stop reason plays no part.
    assert C.end_kind(record(0, outcome='NUMERICAL_FAILURE', stop='NUMERICAL_FAILURE')) == C.PASSES


def test_the_area_of_start_0_is_compared_with_the_best_passing_end_in_every_layout():
    best, other = record(5, 60., area=1.), record(6, 70., area=1.2)
    for layout in ('few', 'middle', 'many'):
        assert C.label(layout, search(record(0, 110., area=1.35), best, other))['default_area_differs'] is True
        assert C.label(layout, search(record(0, 110., area=1.25), best, other))['default_area_differs'] is False
        assert C.label(layout, search(record(0, 110.)))['default_area_differs'] is None
        assert C.label(layout, search(dict(index=0, valid=False, problem='exception'), best))['default_area_differs'] is None
        assert C.label(layout, search(record(0, valid=False, problem='not anticlockwise', area=-1.), best))['default_area_differs'] is None
