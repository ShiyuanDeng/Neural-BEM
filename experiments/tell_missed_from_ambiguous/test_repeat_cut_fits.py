"""Checks of the repeats of cut fits, on development seeds and small budgets."""
import json
from dataclasses import replace

import pytest

from experiments.tell_missed_from_ambiguous import repeat_cut_fits as R     # first: limits the threads
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import line_scene as S
from experiments.tell_missed_from_ambiguous import many_starts as MS
from experiments.tell_missed_from_ambiguous.line_data import make_case
from experiments.tell_missed_from_ambiguous.pool import write_json

SMALL, LARGE, STARTS, CASE = 1500, 12000, 3, (1, 'few')


@pytest.fixture(scope='module')
def source(tmp_path_factory):
    """A run of one searched case whose fits have a small budget, with its labels."""
    out = tmp_path_factory.mktemp('source')
    folder, made = L.case_folder(out, CASE), make_case(CASE[0], S.LAYOUTS[CASE[1]])
    folder.mkdir(parents=True)
    settings = replace(L.SETTINGS, series_budget=SMALL)
    write_json(folder/'case.json', MS.case_settings(made, settings))
    kept = L.load_case(str(folder/'case.json'))
    for index in range(STARTS):
        MS.fit_start(dict(folder=str(folder), index=index, seed=1, traces=kept['traces'], data=kept['data'], eta=kept['eta'], settings=kept['settings']))
    entry = dict(C.label(CASE[1], L.read_records(folder, STARTS), starts=STARTS), seed=1, layout='few', group='few')
    write_json(out/'labels.json', dict(sizes=dict(starts=STARTS), cases=[entry], pass_line=dict(missed=[], ambiguous=[list(CASE)])))
    write_json(out/'part_a.state.json', dict(ended='all fits ended'))
    return out


@pytest.fixture(scope='module')
def repeated(source, tmp_path_factory):
    out = tmp_path_factory.mktemp('repeats')
    before = {p: p.read_bytes() for p in source.rglob('*') if p.is_file()}
    assert R.run(out, source, LARGE, 1)
    assert before == {p: p.read_bytes() for p in source.rglob('*') if p.is_file()}           # the source is only read
    return out


def test_every_cut_fit_is_repeated_and_goes_through_the_cut(source, repeated):
    fits = R.cut_fits(source)
    assert len(fits) > 1 and fits == [(1, 'few', r['index']) for r in L.read_records(L.case_folder(source, CASE), STARTS) if r['met_budget']]
    for fit in fits:
        first, again = R.read(R.first_record(source, fit)), R.read(repeated/'fits'/f'{R.name_of(fit)}.json')
        assert again['through']['holds'] and again['start'] == first['start'] and again['series_terms'] > first['series_terms']
        assert not again['met_budget'] or again['series_terms'] <= LARGE


def test_a_repeat_is_the_fit_that_the_larger_budget_gives(source, repeated, tmp_path):
    fit = R.cut_fits(source)[0]
    kept = L.load_case(str(L.case_folder(source, CASE)/'case.json'))
    plain = MS.fit_start(dict(folder=str(tmp_path), index=fit[2], seed=1, traces=kept['traces'], data=kept['data'], eta=kept['eta'],
                              settings=dict(kept['settings'], series_budget=LARGE)))
    again = R.read(repeated/'fits'/f'{R.name_of(fit)}.json')
    assert all(json.dumps(plain.get(k)) == json.dumps(again.get(k)) for k in ('state', 'misfit', 'misfit_fine', 'series_terms', 'met_budget', 'outcome', 'valid'))


def test_a_kept_repeat_is_not_run_again_and_another_budget_is_refused(source, repeated):
    path = sorted((repeated/'fits').glob('*.json'))[0]
    before = path.stat().st_mtime_ns
    assert R.run(repeated, source, LARGE, 1) and path.stat().st_mtime_ns == before
    with pytest.raises(ValueError, match='another budget'):
        R.run(repeated, source, LARGE+1, 1)


def test_a_source_that_still_runs_is_refused(source, tmp_path):
    (tmp_path/'part_a.state.json').write_text('{"running": []}')
    with pytest.raises(ValueError, match='still runs'):
        R.run(tmp_path/'out', tmp_path, 1, 1)


def test_the_summary_replaces_the_cut_fits_and_changes_nothing_else(source, repeated):
    result = R.collect(repeated, source)
    assert result['cut_fits'] == result['repeated'] == len(R.cut_fits(source)) and not result['missing'] and not result['not_through_the_cut']
    records = [R.read(repeated/'fits'/f'{R.name_of((*CASE, r["index"]))}.json') if r['met_budget'] else r
               for r in L.read_records(L.case_folder(source, CASE), STARTS)]
    case, = result['cases']
    assert case['with_repeats']['label'] == C.label('few', records, starts=STARTS)['label'] and case['pass_line'] == 'ambiguous'
    assert case['still_unknown'] == result['cut_again'] and (repeated/'summary.md').read_text().count('\n| seed0001') == result['repeated']


def test_a_repeat_that_leaves_the_path_is_told_apart(source, repeated):
    fit = R.cut_fits(source)[0]
    first, again = R.read(R.first_record(source, fit)), R.read(repeated/'fits'/f'{R.name_of(fit)}.json')
    states = R.walk(repeated/'steps'/R.name_of(fit))
    assert R.through(first, again['stages'], states)['holds']
    moved = [(stage, step, loss, dict(s, real=[x+1e-6 for x in s['real']])) for stage, step, loss, s in states]
    other = R.through(first, again['stages'], moved)
    assert not other['holds'] and other['nearest']['coefficient_difference_mm'] == pytest.approx(1e-3, rel=1e-6)
    assert not R.through(first, [dict(s, accepted=s['accepted']+1) for s in again['stages']], states)['holds'] or len(first['stages']) == 1


def test_labels_with_a_passing_repeat():
    end = lambda i, passes, area=1.: dict(index=i, misfit=70. if passes else 1e4, misfit_fine=70. if passes else 1e4, count=80, area=area, valid=True, problem=None)
    records = [end(0, False), end(1, True, 2.), end(2, False)]
    part_a, new, ended = R.case_labels((1, 'many'), records, {2: end(2, True, 3.)}, 3)
    assert (part_a['label'], new['label']) == ('missed', 'many_and_ambiguous') and (part_a['passing'], new['passing']) == (1, 2)
    assert R.rests_on_a_fit_cut_again(part_a, new, ended) is False
    again = R.case_labels((1, 'many'), records, {2: dict(end(2, True, 3.), met_budget=True)}, 3)
    assert again[1]['label'] == 'many_and_ambiguous' and R.rests_on_a_fit_cut_again(*again) is True
    # Another fit that ended by itself gives the same label, so the difference does not rest on the one cut again.
    both = R.case_labels((1, 'many'), [*records, end(3, False)], {2: dict(end(2, True, 3.), met_budget=True), 3: end(3, True, 3.)}, 4)
    assert R.rests_on_a_fit_cut_again(*both) is False
    assert R.rests_on_a_fit_cut_again(*R.case_labels((1, 'many'), records, {}, 3)) is None
    assert R.case_labels((1, 'many'), records[:1], {}, 3) is None
