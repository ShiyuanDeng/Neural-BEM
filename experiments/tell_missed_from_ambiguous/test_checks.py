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
    ('many', [record(5)], 'missed', C.COMPUTE),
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
    assert (result['label'], result['right_answer']) == (name, answer) and result['passing'] == len(special)


def test_states_that_fail_the_check_never_make_a_rival():
    result = C.label('many', search(record(5), record(6, misfit=102., area=3.), record(7, area=3., valid=False)))
    assert result['label'] == 'missed' and result['area_range'] == [1., 1.]


def test_a_label_needs_the_complete_search_and_counts_failed_fits():
    with pytest.raises(ValueError):
        C.label('many', search()[:-1])
    failed = dict(index=9, valid=False, problem='exception')
    assert C.label('many', search(record(5), failed))['failed'] == 1
