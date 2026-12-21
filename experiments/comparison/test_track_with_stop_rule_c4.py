"""Activity 11's driver, without a fit: the policy swap, the kept states, the slots, the inputs and the chaining."""
from dataclasses import asdict, replace
import gzip
import json

import numpy as np
import pytest

from bem_inverse.continuation.geometry import FourierCurve
from bem_inverse.forward_solvers.modal_muller import ModalMuller
from bem_inverse.physics import Execution
from bem_inverse.problem import Problem

from . import track_with_stop_rule_c4 as D


def test_the_rule_changes_only_the_full_entry_and_only_its_settings():
    original = D.starts.policy
    with D.policy_settings(D.RULE):
        assert D.starts.policy('full') == replace(original('full'), **D.RULE)
        assert D.starts.policy('default') == original('default') and D.starts.policy('ladder') == original('ladder')
        changed = {k for k, v in asdict(D.starts.policy('full')).items() if asdict(original('full'))[k] != v}
    assert changed == {'last_full_stage', 'loss_cut_exit'}       # ratio 0.1 and step 4 are the defaults, named here
    assert D.starts.policy is original
    assert D.RULE == dict(last_full_stage=3, loss_cut_exit=True, loss_cut_ratio=.1, loss_cut_first_step=4)


def test_the_rule_runs_stages_1_to_3_with_the_cut_and_no_frontier():
    _, _, real = D.inputs(*D.CHECK_SLOT)
    problem = Problem(FourierCurve.circle(.3), real, None, 4.)
    physics = ModalMuller(Execution(device='cpu'))
    with D.policy_settings(D.RULE):
        operations = D.starts.policy('full').operations(problem, physics)
    fits = [o for o in operations if o.kind == 'fit']
    assert [o.label for o in fits] == list(D.STAGES) and not any(o.kind == 'frontier' for o in operations)
    assert all(o.optimizer.loss_cut_exit and o.optimizer.loss_cut_ratio == .1 and o.optimizer.loss_cut_first_step == 4
               for o in fits)
    full = [o for o in D.starts.policy('full').operations(problem, physics) if o.kind == 'fit'][:3]
    assert [o.stage for o in fits] == [o.stage for o in full]          # the stages kept are the default ones


def test_keeping_states_keeps_accepted_json_and_restores_both_lists():
    kept, files = D.starts.KEPT, D.D7.TRACE_FILES
    with D.keeping_states():
        assert 'accepted.json' in D.starts.KEPT and 'accepted.json' not in D.D7.TRACE_FILES
        assert set(D.D7.TRACE_FILES) == set(files)-{'accepted.json'}
    assert (D.starts.KEPT, D.D7.TRACE_FILES) == (kept, files)


def test_compressed_states_are_lossless(tmp_path):
    runner = tmp_path/'slot'/'runner'
    runner.mkdir(parents=True)
    states = dict(states=[dict(stage='full_1_M11', iteration=i, loss=1/(i+1), units=19+57*i,
                               curve=dict(real=[.1*i, 1.], imag=[0., .5])) for i in range(3)])
    (runner/'accepted.json').write_text(json.dumps(states))
    kept = D.compress_states(runner, tmp_path)
    assert kept['states'] == 3 and not (runner/'accepted.json').exists()
    with gzip.open(tmp_path/kept['path'], 'rt') as f:
        assert json.load(f) == states


def test_slots_are_the_planned_93_fits_in_sequence_order():
    slots = list(D.production_slots())
    fits = D.fit_slots()
    # Records without a fit: frame 0 of each arm (6 turning, 10 deforming) and forecast frame 1 (5).
    assert len(fits) == 75+18 and len(slots) == 75+18+6+10+5
    assert sum(s.startswith('turning/') and not s.endswith(D.NO_INHERITANCE) for s in fits) == 30
    assert sum(s.endswith('forecast_rule') for s in fits) == 20
    fresh = [s for s in slots if s.endswith(D.NO_INHERITANCE)]
    assert len(fresh) == 18 and all(s.split('/')[1] == 'clean' and int(s.split('/')[4]) in (2, 3, 4) for s in fresh)
    assert {tuple(s.split('/')[i] for i in (0, 3)) for s in fresh} == {(m, c) for m in ('turning', 'deforming')
                                                                       for c in D.CASES}
    assert not any(s.startswith('turning/') and s.endswith('forecast_rule') for s in slots)
    assert {s.split('/')[3] for s in slots if s.startswith('deforming/d0/')} == {'asymmetric', 'hook'}
    for motion, data_set, scene in D.SEQUENCES:
        mine = [s for s in slots if s.startswith(f'{motion}/{data_set}/sequence/{scene}/')]
        frames = [int(s.split('/')[4]) for s in mine]
        assert frames == sorted(frames)


@pytest.mark.parametrize('motion, data_set, scene, frame', (('turning', 'clean', 'hook', 3),
                                                            ('turning', 'd0', 'c_shape', 4),
                                                            ('deforming', 'clean', 'asymmetric', 1),
                                                            ('deforming', 'd0', 'hook', 5)))
def test_inputs_are_the_files_the_saved_fits_read(motion, data_set, scene, frame):
    truth, data, real = D.inputs(motion, data_set, scene, frame)
    run = D.RUNS[motion]
    assert run in truth.parents and run in data.parents and len(real) > 0
    assert D.saved_digests(motion, data_set, scene, frame) == {D.digest(data)}
    if data_set != 'clean':
        assert all(o.sigma_real_imag > 0 for o in real)


def test_frame_zero_is_the_saved_carry_frame_zero():
    for motion, data_set, scene in D.SEQUENCES:
        record = D.frame0(motion, data_set, scene, 'carry_rule')
        saved = D.saved_record(motion, data_set, scene, 0, 'previous')
        assert record['usable'] and record['final_curve'] == saved['final_curve']
        assert record['contrast'] == saved['contrast'] and record['shared_with'] == 'saved carry frame 0'


def test_expected_cut_is_where_the_replay_puts_it():
    saved, rows, ends = D.saved_check_trace()
    stage = [r['loss'] for r in rows if r['stage'] == D.EXPECTED_CUT['stage']]
    k = next(k for k in range(4, len(stage)) if stage[k-1]-stage[k] < .1*(stage[k-2]-stage[k-1]))
    assert k == D.EXPECTED_CUT['step'] < ends[D.EXPECTED_CUT['stage']]['accepted_steps']


def test_each_arm_starts_from_its_own_previous_frames(tmp_path, monkeypatch):
    """A stub fit returns its start moved by 1 mm a frame; carry and forecast each chain their own records."""
    starts_seen = {}

    def stub(root, folder, scene, arm, initial, contrast, truth_path, data_path, real, settings):
        assert settings == D.RULE
        starts_seen[folder] = initial
        moved = FourierCurve(initial.coefficients+np.eye(1, len(initial.coefficients), initial.band)[0]*1e-3)
        return dict(arm=arm, usable=True, final_curve=D.curve_record(moved), contrast=contrast+.01, trace=None)

    monkeypatch.setattr(D, 'fit', stub)
    monkeypatch.setattr(D, 'inputs', lambda *a: (None, None, ()))
    root, where = tmp_path, ('deforming', 'clean', 'hook')
    for frame in range(4):
        for arm in D.ARMS['deforming']:
            folder = D.sequence_folder(root, *where, frame, arm)
            folder.mkdir(parents=True, exist_ok=True)
            D.write(folder/'record.json', D.sequence_slot(root, *where, frame, arm))
    own = {(f, a): D.own(root, *where, f, a) for f in range(4) for a in D.ARMS['deforming']}
    for frame in (1, 2, 3):
        seen = starts_seen[D.sequence_folder(root, *where, frame, 'carry_rule')]
        assert np.array_equal(seen.coefficients, D.curve_from(own[frame-1, 'carry_rule']['final_curve']).coefficients)
    assert own[1, 'forecast_rule']['shared_with'] == 'carry_rule'
    assert D.sequence_folder(root, *where, 1, 'forecast_rule') not in starts_seen
    for frame in (2, 3):
        guess, _ = D.D9.forecast(*(D.curve_from(own[f, 'forecast_rule']['final_curve']) for f in (frame-2, frame-1)))
        seen = starts_seen[D.sequence_folder(root, *where, frame, 'forecast_rule')]
        assert np.allclose(seen.coefficients, guess.coefficients, atol=0, rtol=0)


def test_no_inheritance_starts_from_the_saved_full_schedule_outline(tmp_path, monkeypatch):
    """Frames 2-4 start from the saved carry outline of the previous frame, never from this run's own records."""
    seen = {}

    def stub(root, folder, scene, arm, initial, contrast, truth_path, data_path, real, settings):
        assert settings == D.RULE and arm == D.NO_INHERITANCE
        seen[folder] = (initial, contrast)
        return dict(arm=arm, usable=True, final_curve=D.curve_record(initial), contrast=contrast, trace=None)

    monkeypatch.setattr(D, 'fit', stub)
    monkeypatch.setattr(D, 'inputs', lambda *a: (None, None, ()))
    for motion in ('turning', 'deforming'):
        for frame in D.NO_INHERITANCE_FRAMES:
            record = D.sequence_slot(tmp_path, motion, 'clean', 'hook', frame, D.NO_INHERITANCE)
            saved = D.saved_record(motion, 'clean', 'hook', frame-1, 'previous')
            initial, contrast = seen[D.sequence_folder(tmp_path, motion, 'clean', 'hook', frame, D.NO_INHERITANCE)]
            assert np.array_equal(initial.coefficients, D.curve_from(saved['final_curve']).coefficients)
            assert contrast == saved['contrast'] and record['start_record'].endswith(f'hook/{frame-1}/previous/record.json')
            assert record['start_record_sha256'] == D.digest(D.C.ROOT/record['start_record'])
    for where in (('turning', 'd0', 'hook', 2), ('deforming', 'clean', 'hook', 1), ('turning', 'clean', 'hook', 5)):
        with pytest.raises(ValueError):
            D.sequence_slot(tmp_path, *where, D.NO_INHERITANCE)
    assert D.arms('deforming', 'clean', 3) == ('carry_rule', 'forecast_rule', D.NO_INHERITANCE)
    assert D.arms('turning', 'd0', 3) == ('carry_rule',) and D.arms('turning', 'clean', 5) == ('carry_rule',)


def test_go_check_needs_no_difference_from_the_pinned_commit_and_the_checked_solvers(tmp_path, monkeypatch):
    D.write(tmp_path/'checks'/'code'/'record.json', dict(passed=True, solver_diff_sha256='a'))
    state = dict(code=dict(passed=True, solver_diff_sha256='a', imported_experiments_modules=[]), differ='')

    def git(*args):
        if args[0] == 'rev-parse':
            return 'f'*40+'\n'
        assert args[:3] == ('diff', '--name-only', 'f'*40) and 'solvers' in args
        return state['differ']

    monkeypatch.setattr(D, 'git', git)
    monkeypatch.setattr(D, 'code_check', lambda root: dict(state['code']))
    assert D.go_check(tmp_path, 'HEAD')['passed']
    state['differ'] = 'solvers/bem_inverse/fit_stage.py\n'
    assert not D.go_check(tmp_path, 'HEAD')['passed']
    state.update(differ='', code=dict(state['code'], solver_diff_sha256='b'))
    record = D.go_check(tmp_path, 'HEAD')
    assert not record['passed'] and not record['same_solvers_as_checks']
    assert len(list((tmp_path/'checks'/'code_at_go').glob('*.json'))) >= 1
