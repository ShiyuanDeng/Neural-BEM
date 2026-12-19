"""The truth-band starts, their entry stages and the fixed reading rules. No solves, no fits."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from bem_inverse.continuation.geometry import FourierCurve, resize
from bem_inverse.problem import Problem
from experiments.benchmark import campaign
from experiments.comparison import bem, check_truth_band_starts as T
from experiments.comparison.check_stage_stops import BASE
from experiments.comparison.runs import RESULTS

PLAN = campaign.ROOT / 'docs/iterations/assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be'
# The plan's table: start error in percent for disc, band3, band4, band8 (None: no valid start).
TABLE = dict(kite=(34.32, 0., 0., 0.), peanut=(47.39, 0., 0., 0.), star=(30.93, 30.93, 16.59, 0.),
             asymmetric=(25.30, 13.82, 9.70, 0.), c_shape=(63.36, 15.97, 13.42, 1.50), hook=(80.39, 28.49, 20.52, 2.18),
             cross=(32.13, 18.40, 18.40, 1.54), cog=(17.15, 17.15, 17.15, 9.23), aphex_twin=(73.55, None, 19.13, 7.85))


def plan_script():
    spec = importlib.util.spec_from_file_location('check_starts', PLAN / 'check_starts.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope='module')
def slots():
    return {scene: T.slots(scene) for scene in T.SCENES}


def test_starts_are_built_exactly_as_the_plan_script_builds_them():
    script = plan_script()
    for scene in T.SCENES:
        mine, theirs = T.starts(scene)[0], script.starts(scene)[0]
        assert mine.keys() == theirs.keys()
        for arm in mine:
            assert (mine[arm] is None) == (theirs[arm] is None)
            if mine[arm] is not None:
                assert np.array_equal(mine[arm].coefficients, theirs[arm].coefficients)


def test_the_table_the_four_pointers_and_the_count_of_41(slots):
    kinds = {(scene, s['arm']): s for scene in T.SCENES for s in slots[scene]}
    for scene, row in TABLE.items():
        for arm, expected in zip(('disc', 'band3', 'band4', 'band8'), row):
            slot = kinds[scene, arm]
            if expected is None:
                assert slot['kind'] == 'no_valid_start'
            else:
                assert abs(100*slot['start_error']-expected) < .005
    assert abs(100*kinds['peanut', 'band1']['start_error']-22.02) < .005
    assert sorted(k for k, s in kinds.items() if s['kind'] == 'pointer') == [
        ('cog', 'band4'), ('cross', 'band4'), ('kite', 'band4'), ('peanut', 'band4')]
    assert all(s['target'] == 'band3' for s in kinds.values() if s['kind'] == 'pointer')
    assert [k for k, s in kinds.items() if s['kind'] == 'no_valid_start'] == [('aphex_twin', 'band3')]
    assert sum(s['kind'] == 'fit' for s in kinds.values()) == 41 and len(kinds) == 46
    assert [arm for scene, arm in kinds if scene == 'peanut'] == ['disc', 'band1', 'band3', 'band4', 'band8', 'truth']
    assert all('band1' not in [s['arm'] for s in slots[scene]] for scene in T.SCENES if scene != 'peanut')


def test_which_starts_are_the_truth_a_disc_or_an_outline(slots):
    kinds = {(scene, s['arm']): s for scene in T.SCENES for s in slots[scene] if s['kind'] != 'no_valid_start'}
    truth = sorted(k for k, s in kinds.items() if s['is_truth'] and k[1] != 'truth')
    assert truth == sorted([('kite', 'band3'), ('kite', 'band4'), ('kite', 'band8'), ('peanut', 'band3'),
                            ('peanut', 'band4'), ('peanut', 'band8'), ('star', 'band8'), ('asymmetric', 'band8')])
    assert all(kinds[scene, 'truth']['is_truth'] for scene in T.SCENES)
    turned = sorted(k for k, s in kinds.items() if s['is_disc'] and k[1] != 'disc')
    assert turned == [('cog', 'band3'), ('cog', 'band4'), ('star', 'band3')]
    assert kinds['star', 'band3']['kind'] == 'fit' and kinds['cog', 'band3']['kind'] == 'fit'   # turned discs run
    outline = sorted({scene for (scene, arm), s in kinds.items() if arm in ('band3', 'band4')
                      and not s['is_disc'] and not s['is_truth']})
    assert outline == ['aphex_twin', 'asymmetric', 'c_shape', 'cross', 'hook', 'star']


def test_same_start_rule_needs_the_same_entry_and_the_tolerance():
    radius = 1.
    a = FourierCurve.circle(radius, .1+.2j)
    near = FourierCurve(a.coefficients+1e-9)
    far = FourierCurve(a.coefficients+1e-3)
    assert T.gap(a, near) <= T.TOLERANCE*radius < T.gap(a, far)
    assert T.gap(a, resize(a, 8)) == 0.        # padding changes nothing


def test_every_start_enters_whole(slots):
    for scene in T.SCENES:
        for slot in slots[scene]:
            if slot['kind'] != 'fit':
                continue
            stored = T.STORED[slot['entry']]
            start = slot['start']
            assert start.band <= stored
            assert np.array_equal(resize(resize(start, stored), start.band).coefficients, start.coefficients)


def test_the_three_policies_open_with_stored_bands_4_8_and_192():
    row = campaign.row('cross__c13.3')
    real, damped = bem.observations(BASE, row, RESULTS)
    assert damped is None
    problem = Problem(T.starts('cross')[0]['disc'], real, None, T.CONTRAST)
    physics = SimpleNamespace(resolution_profile=lambda band, **_: dict(production=8*band, kind='modal_muller'))
    for entry in ('default', 'ladder', 'full'):
        policy = T.policy(entry)
        assert policy.fit_seconds == bem.FIT_SECONDS == 120. and policy.fit_units == 13412
        first = T.first_fit(policy, problem, physics)
        assert (first.label, first.stage.curve_modes) == (T.FIRST_STAGE[entry], T.STORED[entry])
    stored = [op.stage.curve_modes for op in T.policy('default').operations(problem, physics) if op.kind == 'fit']
    assert stored == sorted(stored) and stored[:5] == [4, 8, 12, 16, 20] and set(stored[5:]) == {192}


def test_how_a_fit_ended():
    stage = lambda steps: dict(accepted_steps=steps)
    assert T.ending('COMPLETED_SCHEDULE', None, [], {'full_6_M37': 1}, False) == 'finished'
    assert T.ending('TRIAL_WALL_LIMIT', 'hard wall limit', [stage(3)], {'full_6_M37': 1, 'full_7_M43': 1}, False) == 'finished'
    assert T.ending('NUMERICAL_FAILURE', 'x', [stage(3)], {'full_6_M37': 1}, False) == 'finished'
    assert T.ending('TRIAL_WALL_LIMIT', 'hard wall limit', [stage(0)], {'full_1_M11': 1}, True) == 'not_finished'
    assert T.ending('TRIAL_SOLVE_CAP', 'total work cap reached', [stage(1)], {'warmup_real': 1}, False) == 'not_finished'
    assert T.ending('NUMERICAL_FAILURE', 'production evaluation failed at candidate state', [stage(1)], {'full_1_M11': 1}, True) == 'failed'
    refusal = 'initial state is not solver-ready'
    assert T.ending('NUMERICAL_FAILURE', refusal, [stage(0)], {'warmup_real': 1}, False) == 'no_valid_start'
    assert T.ending('NUMERICAL_FAILURE', refusal, [stage(0)], {'full_1_M11': 1}, True) == 'failed'     # the truth refused
    assert T.ending('NUMERICAL_FAILURE', refusal, [stage(2), stage(0)], {'warmup_real': 1, 'ladder_1_real': 1}, False) == 'failed'
    assert T.ending('EXCEPTION', 'x', [], {}, False) == 'unclassified'


def test_what_an_arm_shows():
    assert T.reading(.20, 'finished', .01) == 'recovers'
    assert T.reading(.02, 'finished', .01) == 'holds'
    assert T.reading(.02, 'finished', .30) == T.reading(.20, 'finished', .06) == 'misses'
    assert T.reading(0., 'failed', 0.) == 'misses'            # a failed truth start returns about the truth
    assert T.reading(.20, 'not_finished', .01) == 'not finished'
    assert T.reading(None, 'no_valid_start', None) == 'no valid start'


def arm(start_error, reading, entry='default', **more):
    return dict(start_error=start_error, reading=reading, entry=entry, **more)


def test_a_case_is_read_by_the_fixed_rules():
    case = T.read_case('hook', dict(
        disc=arm(.80, 'misses', is_disc=True), band3=arm(.28, 'misses'), band4=arm(.20, 'recovers'),
        band8=arm(.02, 'holds', 'ladder'), truth=arm(0., 'holds', 'full', is_truth=True)))
    assert case['question_1'] == {'truth': 'holds'} and case['disc'] == 'misses'
    assert case['outline_start_recovers'] and not case['counts_towards_closing']
    assert case['question_2'] == dict(order=['band4', 'band3', 'disc'], skipped=[], recovers_from=.20, misses_from=.28, ordered=True)
    # A farther start recovers while a closer one misses: not ordered.
    odd = T.read_case('hook', dict(disc=arm(.80, 'recovers', is_disc=True), band3=arm(.28, 'misses'),
                                   band4=arm(.20, 'recovers'), truth=arm(0., 'holds', 'full', is_truth=True)))
    assert not odd['question_2']['ordered'] and odd['question_2']['recovers_from'] is None
    # A turned disc is read with the disc and is no outline start; an unfinished fit keeps the case from closing.
    cog = dict(disc=arm(.17, 'misses', is_disc=True), band3=arm(.17, 'recovers', is_disc=True),
               band4=arm(.17, 'recovers', is_disc=True, pointer='band3'), band8=arm(.09, 'misses', 'ladder'),
               truth=arm(0., 'holds', 'full', is_truth=True))
    read = T.read_case('cog', cog)
    assert read['turned_disc'] == {'band3': 'recovers'} and read['parameter_origin_matters']
    assert not read['outline_start_recovers'] and read['question_2']['order'] == ['disc']
    closing = {k: {**v, 'reading': 'misses'} for k, v in cog.items() if k != 'truth'} | {'truth': cog['truth']}
    assert T.read_case('cog', closing)['counts_towards_closing']
    assert not T.read_case('kite', closing)['counts_towards_closing']          # kite is left out
    closing['band8'] = {**closing['band8'], 'reading': 'not finished'}
    assert not T.read_case('cog', closing)['counts_towards_closing']
    # The truth under the whole default, and a skipped start.
    peanut = T.read_case('peanut', dict(
        disc=arm(.47, 'misses', is_disc=True), band1=arm(.22, 'not finished'), band3=arm(0., 'misses', is_truth=True),
        band8=arm(0., 'holds', 'ladder', is_truth=True), truth=arm(0., 'holds', 'full', is_truth=True)))
    assert peanut['question_1'] == {'band3': 'misses', 'band8': 'holds', 'truth': 'holds'}
    assert peanut['question_2']['skipped'] == ['band1'] and peanut['question_2']['misses_from'] == .47
    assert not peanut['outline_start_recovers'] and not peanut['counts_towards_closing']


def test_the_verdict_counts():
    def case(outline, closing, disc='misses'):
        return dict(outline_start_recovers=outline, counts_towards_closing=closing, disc=disc)
    assert T.verdict([case(True, False)]*5+[case(False, True)]*4)['ideas_3_and_4'] == 'open'
    assert T.verdict([case(True, False)]*4+[case(False, True)]*5)['ideas_3_and_4'] == 'closed'
    mixed = T.verdict([case(True, False)]*4+[case(False, True)]*4+[case(False, False, 'recovers')])
    assert mixed == dict(a_right_disc_is_enough_on=1, outline_start_recovers_on=4, counts_towards_closing=4, ideas_3_and_4='mixed')


def test_the_list_runs_a_pointers_target_first():
    order = [(case, slot['arm']) for case, slot in T.all_slots()]
    assert len(order) == 46 and order[0] == ('kite__c13.3', 'disc')
    for case, slot in T.all_slots():
        if slot['kind'] == 'pointer':
            assert order.index((case, slot['target'])) < order.index((case, slot['arm']))
