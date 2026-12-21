from types import SimpleNamespace

import numpy as np
import pytest

from bem_inverse.continuation.geometry import resize

from . import track_turning_target_c4 as D


def clean_of(scene, frame=0):
    data = D.read(D.sealed_paths(scene)[1])
    return np.asarray(data['clean_real'])+1j*np.asarray(data['clean_imag'])


def test_every_row_path_and_contrast_is_the_contrast_4_one(tmp_path, monkeypatch):
    for scene in D.CASES:
        found = D.row(scene)
        assert found['id'] == f'{scene}__c4' and found['contrast'] == 4.0 and '/c4/' in found['data']
        assert '13.3' not in str(D.sealed_paths(scene)[1])
        assert len(D.clean_real(scene, D.sealed_paths(scene)[1])) == 19
    sealed = D.read(D.sealed_paths('asymmetric')[1])
    other = D.read(D.T.sealed_paths('asymmetric')[1])                    # the 13.3 catalog
    seen = []

    def generate(scene, truth, contrast, damped, *args):
        seen.append(contrast)
        return (sealed if len(seen) == 1 else other), dict(passed=True)
    monkeypatch.setattr(D, 'make_backend', lambda *args: (None, None))
    monkeypatch.setattr(D.C, 'generate_catalog', generate)
    assert D.frame_data(tmp_path/'a', 'asymmetric', 0)['passed']
    with pytest.raises(ValueError, match='failed qualification'):
        D.frame_data(tmp_path/'b', 'asymmetric', 0)
    assert seen == [4.0, 4.0]
    truth = D.curve_from(D.read(D.sealed_paths('asymmetric')[0]))
    assert D.given('c_shape', D.sealed_paths('c_shape')[0])['contrast'] == 4.0
    assert D.T.pivot_of(truth) == pytest.approx(D.T.pivot_of(D.curve_from(D.read(tmp_path/'a'/'truth.json'))))


def test_archive_is_used_only_when_inputs_and_settings_match(tmp_path, monkeypatch):
    truth, data = D.sealed_paths('hook')
    saved = D.archived_cold('hook', truth, data)
    assert saved is not None and saved['area_error'] < .05 and saved['reading'] == 'corrected'
    assert abs(saved['contrast']-4) < 1e-4 and saved['seconds'] > 0 and saved['accepted_steps'] > 0
    record = D.read(D.starts.SAVED/'warmup'/'hook__c4.json')
    for field, value in [('geometry_update', 'spectral'), ('seconds_limit', 60.), ('real_data_sha256', '0')]:
        (tmp_path/'warmup').mkdir(exist_ok=True)
        D.write(tmp_path/'warmup'/'hook__c4.json', {**record, field: value})
        monkeypatch.setattr(D.starts, 'SAVED', tmp_path)
        assert D.archived_cold('hook', truth, data) is None


def test_fitted_frame_zero_for_last_answer_and_given_for_c_shape(tmp_path, monkeypatch):
    shape = D.curve_from(D.read(D.sealed_paths('hook')[0]))
    fitted = D.T.moved(shape, D.T.pivot_of(shape), degrees=2)
    cold = dict(arm='cold', usable=True, final_curve=D.curve_record(fitted), contrast=3.9, area_error=.01,
                outcome='COMPLETED_SCHEDULE', reading='corrected', start_area_error=2.)
    D.write(D.sequence_folder(tmp_path, 'clean', 'hook', 0, 'cold')/'record.json', cold)
    zero = D.sequence_slot(tmp_path, 'clean', 'hook', 0, 'previous')
    assert zero['frame0'] == 'fitted' and zero['contrast'] == 3.9
    assert np.array_equal(D.curve_from(zero['final_curve']).coefficients, fitted.coefficients)
    D.write(D.sequence_folder(tmp_path, 'clean', 'hook', 0, 'previous')/'record.json', zero)
    monkeypatch.setattr(D, 'clean_paths', lambda root, scene, frame: D.sealed_paths(scene))
    monkeypatch.setattr(D, 'fit_slot', lambda root, folder, scene, arm, curve, material, *args: dict(curve=curve, contrast=material))
    one = D.sequence_slot(tmp_path, 'clean', 'hook', 1, 'previous')
    assert np.array_equal(one['curve'].coefficients, fitted.coefficients) and one['contrast'] == 3.9
    c_shape = D.sequence_slot(tmp_path, 'clean', 'c_shape', 0, 'previous')
    assert c_shape['frame0'] == 'given' and c_shape['area_error'] < 1e-10 and c_shape['contrast'] == 4.0
    D.write(D.sequence_folder(tmp_path, 'clean', 'hook', 1, 'previous')/'record.json', dict(usable=False))
    assert D.sequence_slot(tmp_path, 'clean', 'hook', 2, 'previous')['reading'] == 'unavailable'


@pytest.mark.parametrize('scene,index', [('asymmetric', 13), ('hook', 19), ('c_shape', 16)])
def test_noise_seeds_are_fixed_differ_by_frame_and_match_the_shared_array(scene, index):
    assert D.S.CASES.index(D.case_of(scene)) == index
    clean = clean_of(scene)
    observed, sigma = D.draw(clean, scene, 0)
    shared = D.N.load(1, 0, f'{scene}__c4')
    assert np.array_equal(observed, shared['observed']) and np.array_equal(sigma, shared['sigma_real_imag'])
    units = []
    for frame in D.FRAMES:
        first, sigma = D.draw(clean, scene, frame)
        assert np.array_equal(first, D.draw(clean, scene, frame)[0])
        units.append((first-clean)/sigma)
    assert all(not np.allclose(units[i], units[j]) for i in range(len(units)) for j in range(i))


def fake_runner(folder, initial, truth):
    """Runner records of a two-stage fit: stage A over units 0-100 and 0-2 s, stage B over 100-160 and 2-5 s."""
    start = resize(initial, 192)
    curves = [D.T.moved(truth, D.T.pivot_of(truth), degrees=d) for d in (8, 4, 2, 1, .5, 0)]
    curves[0] = start
    units = (1, 50, 100, 101, 130, 160)
    stages = ('full_1_M11',)*3 + ('full_2_M15',)*3
    states = [dict(stage=s, iteration=i % 3, loss=1./(i+1), units=u, maximum_stage_residual=.1, M=11,
                   active_frequency_count=19, curve=D.curve_record(resize(c, 192)))
              for i, (s, u, c) in enumerate(zip(stages, units, curves))]
    D.write(folder/'configuration.json', dict(initial=D.curve_record(start)))
    D.write(folder/'accepted.json', dict(states=states))
    D.write(folder/'decisions.json', dict(decisions=[
        dict(operation=dict(label='full_1_M11'), reason='resolved stage entered', work=dict(seconds=0., work_units=0)),
        dict(operation=dict(label='full_2_M15'), reason='resolved stage entered', work=dict(seconds=2., work_units=100))]))
    rows = [dict(stage='full_1_M11', accepted_steps=2, final_loss=.3, contrast=4., curve=states[2]['curve'],
                 work=dict(seconds=2., work_units=100)),
            dict(stage='full_2_M15', accepted_steps=2, final_loss=.1, contrast=4., curve=states[5]['curve'],
                 work=dict(seconds=5., work_units=160))]
    result = dict(final_curve=states[5]['curve'], final_contrast=4., stages=rows, outcome='COMPLETED_SCHEDULE',
                  detail='', physics={}, fit_and_localization_seconds=5.01, fit_and_localization_units=160)
    D.write(folder/'fit_result.json', result)
    D.write(folder/'checkpoint.json', {})
    return result


def test_fit_keeps_a_step_trace_then_prunes_the_step_records(tmp_path, monkeypatch):
    truth_path, data_path = D.sealed_paths('hook')
    truth = D.curve_from(D.read(truth_path))
    initial = D.T.moved(truth, D.T.pivot_of(truth), degrees=8)

    def one_fit(entry, start, real, contrast, runner):
        return fake_runner(runner, start, truth), D.starts.policy(entry)
    monkeypatch.setattr(D.starts, 'one_fit', one_fit)
    monkeypatch.setattr(D.starts, 'revision', lambda: 'test')
    monkeypatch.setattr(D.T.subprocess, 'run', lambda *args, **kwargs: SimpleNamespace(stdout='GPU status'))
    monkeypatch.setattr(D, 'gpu_compute', lambda: ([f'{D.os.getpid()}, python, 700 MiB'], []))
    kept = D.starts.KEPT
    record = D.fit_slot(tmp_path, tmp_path/'slot', 'hook', 'previous', initial, 4., truth_path, data_path, ())
    assert D.starts.KEPT == kept
    assert record['usable'] and record['reading'] == 'corrected' and record['work_units'] == 160
    assert record['accepted_steps'] == 4 and record['gpu_alone'] and not record['gpu_shared'] and record['case'] == 'hook__c4'
    stages = D.read(tmp_path/record['stages_file'])['stages']
    assert [s['stage'] for s in stages] == ['full_1_M11', 'full_2_M15'] and stages[1]['work']['seconds'] == 5.
    assert all('curve' in s for s in stages)
    attempt = tmp_path/'slot'/'attempt-001'
    assert sorted(p.name for p in (attempt/'runner').iterdir()) == ['configuration.json', 'entry_state.json']
    assert set(D.TRACE_FILES) <= set(record['pruned_bytes'])
    rows = D.read(attempt/'trace.json')['rows']
    seconds = [r['seconds'] for r in rows]
    assert seconds[2] == 2. and seconds[5] == 5. and seconds[3] == pytest.approx(2.05)
    assert all(b >= a for a, b in zip(seconds, seconds[1:]))
    assert rows[0]['area_error'] == pytest.approx(record['start_area_error'])     # clean: no crop at entry
    assert rows[0]['area_error'] > .05 and rows[-1]['area_error'] < 1e-9
    assert record['first_within_s'] == seconds[next(i for i, r in enumerate(rows) if r['area_error'] <= .05)]
    assert D.within([dict(seconds=1, area_error=.01), dict(seconds=2, area_error=.07), dict(seconds=3, area_error=.02)]) \
        == dict(first_within_s=1, stays_within_s=3)
    assert D.within([dict(seconds=1, area_error=.01), dict(seconds=2, area_error=.07)])['stays_within_s'] is None


def test_attempt_limit_and_slot_order(tmp_path):
    (tmp_path/'attempts').mkdir()
    for n in range(D.MAX_ATTEMPTS):
        (tmp_path/'attempts'/f'{n:03}.json').write_text('{}')
    with pytest.raises(RuntimeError, match='Attempt 120 needs the coordinator'):
        D.fit_slot(tmp_path, tmp_path, 'hook', 'cold', None, 1., None, None, ())
    checks = list(D.check_slots())
    assert checks[0] == 'checks/base' and checks[-2:] == ['checks/noise', 'checks/truths'] and len(checks) == 19
    slots = list(D.production_slots())
    assert len(set(slots)) == len(slots) == 78
    assert slots[0] == 'clean/sequence/asymmetric/0/cold' and slots[1] == 'clean/sequence/asymmetric/0/previous'
    assert slots.index('plot/clean/c_shape') < slots.index('d0/sequence/asymmetric/0/cold')
    fits = [s for s in slots if '/sequence/' in s and not s.endswith('/0/previous')
            and s != 'clean/sequence/asymmetric/0/cold' and not (s.startswith('clean') and s.endswith('/0/cold'))]
    assert len(fits) == 63                                                  # 30 clean, 33 noisy


def test_gpu_alone_ignores_the_driver_and_counts_any_other_compute_process(monkeypatch):
    own = D.os.getpid()
    listing = f'{own}, python, 732 MiB\n4242, occ_fit.py, 934 MiB\n'
    monkeypatch.setattr(D.subprocess, 'run', lambda *args, **kwargs: SimpleNamespace(stdout=listing))
    rows, others = D.gpu_compute()
    assert len(rows) == 2 and others == ['4242, occ_fit.py, 934 MiB']
    monkeypatch.setattr(D.subprocess, 'run', lambda *args, **kwargs: SimpleNamespace(stdout=f'{own}, python, 732 MiB\n'))
    assert D.gpu_compute()[1] == []


def saved_noisy(scene):
    saved = D.read(D.NOISY_SAVED/f'{scene}__c4.json')
    stages = [dict(stage=s['stage'].replace('warmup_025_real', 'warmup_real')) for s in saved['stages']]
    return saved, dict(stages=stages, outcome=saved['outcome'], area_error=saved['area_error'], seconds=1.)


@pytest.mark.parametrize('scene', D.CASES)
def test_noisy_base_check_passes_a_match_and_fails_each_difference(scene, tmp_path):
    saved, record = saved_noisy(scene)
    declared = saved['noise_sigma_declared']
    clean = clean_of(scene)
    assert np.array_equal(D.draw(clean, scene, 0)[1], declared)             # the shared draw-0 noise level
    assert D.noisy_base_check(scene, record, declared)['passed']
    assert D.noisy_base_check(scene, {**record, 'area_error': saved['area_error']+2e-4}, declared)['passed'] is False
    assert D.noisy_base_check(scene, {**record, 'outcome': 'COMPLETED_SCHEDULE'}, declared)['passed'] is False
    assert D.noisy_base_check(scene, {**record, 'stages': record['stages'][:-1]}, declared)['passed'] is False
    assert D.noisy_base_check(scene, {**record, 'area_error': None}, declared)['passed'] is False
    assert D.noisy_base_check(scene, record, [2*v for v in declared])['passed'] is False
    folder = D.sequence_folder(tmp_path, 'd0', scene, 0, 'cold')
    D.write(folder/'record.json', dict(noisy_base_check=D.noisy_base_check(scene, record, declared)))
    assert D.noisy_half_paused(tmp_path) is None
    D.write(folder/'record.json', dict(noisy_base_check=dict(passed=False)))
    assert D.noisy_half_paused(tmp_path) == folder/'record.json'
    slot = str(folder.relative_to(tmp_path))
    D.write(tmp_path/'coordinator_decisions.json', dict(cleared_noisy_base_checks={'d0/sequence/other/0/cold': {}}))
    assert D.noisy_half_paused(tmp_path) == folder/'record.json'
    D.write(tmp_path/'coordinator_decisions.json', dict(cleared_noisy_base_checks={slot: dict(words='go on')}))
    assert D.cleared(tmp_path, slot) and D.noisy_half_paused(tmp_path) is None


def test_truth_check_compares_with_activity_03_byte_for_byte(tmp_path):
    for scene in D.T.CASES:
        truth = D.curve_from(D.read(D.sealed_paths(scene)[0]))
        for frame in D.FRAMES[1:]:
            D.write(tmp_path/'frames'/scene/str(frame)/'truth.json',
                    D.curve_record(D.T.moved(truth, D.T.pivot_of(truth), D.ANGLES[frame])))
    assert D.truth_check(tmp_path)['passed']
    shifted = D.T.moved(D.curve_from(D.read(tmp_path/'frames/hook/3/truth.json')), 0j, shift_mm=.001)
    D.write(tmp_path/'frames/hook/3/truth.json', D.curve_record(shifted))
    assert not D.truth_check(tmp_path)['passed']
