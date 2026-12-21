from dataclasses import asdict
import inspect

import numpy as np
import pytest

from bem_inverse.continuation.geometry import resize
from bem_inverse.errors import UpdateRefused

from . import track_deforming_target_c4 as D


def sealed(scene):
    return D.curve_from(D.read(D.sealed_paths(scene)[0]))


@pytest.mark.parametrize('scene', D.CASES)
def test_stretch_keeps_band_area_and_centroid_and_composes(scene):
    truth = sealed(scene)
    c = D.centroid(truth)
    once = D.stretch(D.stretch(truth, .1, c), .25, c)
    both = D.stretch(truth, .35, c)
    assert once.band == both.band == truth.band
    assert np.max(abs(once.coefficients-both.coefficients)) < 1e-12
    p, q = D.starts.polygon(truth, 8192), D.starts.polygon(both, 8192)
    assert q.is_valid and q.area == pytest.approx(p.area, rel=1e-9)
    assert abs(D.centroid(both)-c) < 1e-9
    assert np.array_equal(D.frame_truth(scene, 0).coefficients, truth.coefficients)


@pytest.mark.parametrize('scene', D.CASES)
def test_each_step_equals_07s_turn_of_the_same_frame(scene):
    steps, totals = D.path(scene)
    assert totals[0] == 0 and np.allclose(np.diff(totals), steps) and steps[0] == steps[1] and steps[2] == steps[3]
    frames = [D.frame_truth(scene, f) for f in D.FRAMES]
    for f in D.FRAMES[1:]:
        turned = D.curve_from(D.read(D.RUN_07/'frames'/scene/str(f)/'truth.json'))
        before = frames[0] if f == 1 else D.curve_from(D.read(D.RUN_07/'frames'/scene/str(f-1)/'truth.json'))
        assert abs(D.area_error(frames[f], frames[f-1])-D.area_error(turned, before)) <= D.STEP_TOLERANCE
        assert D.starts.polygon(frames[f], 8192).is_valid


def test_forecast_reads_no_truth_and_repeats_the_geometry_check():
    assert list(inspect.signature(D.forecast).parameters) == ['older', 'latest', 'band', 'samples', 'storage']
    truth = sealed('hook')
    same, details = D.forecast(truth, truth)
    assert np.allclose(same.coefficients, resize(truth, 192).coefficients, atol=1e-12, rtol=0)
    assert details['refused'] is None and details['seconds'] > 0
    # Values from the plan's geometry check (check_deformation_geometry_output.txt), in percent to 3 decimals.
    for scene, frame, carry, expected in (('asymmetric', 2, 8.223, .911), ('hook', 4, 22.567, 2.943),
                                          ('c_shape', 5, 68.856, 44.513)):
        frames = [D.frame_truth(scene, f) for f in (frame-2, frame-1, frame)]
        guess, _ = D.forecast(frames[0], frames[1])
        assert 100*D.area_error(frames[1], frames[2]) == pytest.approx(carry, abs=6e-4)
        assert 100*D.area_error(guess, frames[2]) == pytest.approx(expected, abs=6e-4)


def test_capped_policy_differs_from_the_full_one_only_in_fit_units():
    original = D.starts.policy
    full, cold = asdict(original('full')), asdict(original('default'))
    with D.capped():
        inside = asdict(D.starts.policy('full'))
        assert asdict(D.starts.policy('default')) == cold
    assert D.starts.policy is original
    assert {k for k in full if full[k] != inside[k]} == {'fit_units'}
    assert inside['fit_units'] == D.CAP_UNITS == 259 and full['fit_units'] == 13412


def record(curve, contrast=4., **extra):
    return dict(usable=True, final_curve=D.curve_record(curve), contrast=contrast, area_error=.001, reading='corrected',
                start_area_error=.08, outcome='COMPLETED_SCHEDULE', **extra)


def test_arms_share_frames_then_carry_forecast_or_cap(tmp_path, monkeypatch):
    truth = sealed('hook')
    c = D.centroid(truth)
    frames = [D.stretch(truth, s, c) for s in (0., .03, .06)]
    for f in (0, 1):
        D.write(D.sequence_folder(tmp_path, 'clean', 'hook', f, 'previous')/'record.json', record(frames[f], 4.+f/10))
    monkeypatch.setattr(D, 'clean_paths', lambda root, scene, frame: D.sealed_paths(scene))
    seen = []

    def fit_slot(root, folder, scene, arm, curve, contrast, *args):
        seen.append(D.starts.policy('full').fit_units)
        return dict(curve=curve, contrast=contrast, arm=arm)
    monkeypatch.setattr(D.D7, 'fit_slot', fit_slot)
    for f, arm in ((0, 'forecast'), (1, 'forecast'), (0, 'capped')):
        out = D.sequence_slot(tmp_path, 'clean', 'hook', f, arm)
        assert out['shared_with'] == 'previous' and out['arm'] == arm and out['contrast'] == 4.+f/10
        D.write(D.sequence_folder(tmp_path, 'clean', 'hook', f, arm)/'record.json', out)
    capped = D.sequence_slot(tmp_path, 'clean', 'hook', 1, 'capped')
    assert np.array_equal(capped['curve'].coefficients, frames[0].coefficients) and seen == [D.CAP_UNITS]
    assert capped['fit_units'] == D.CAP_UNITS
    carried = D.sequence_slot(tmp_path, 'clean', 'hook', 2, 'previous')
    assert np.array_equal(carried['curve'].coefficients, frames[1].coefficients) and seen[-1] == 13412
    ahead = D.sequence_slot(tmp_path, 'clean', 'hook', 2, 'forecast')
    expected, _ = D.forecast(frames[0], frames[1])
    assert np.array_equal(ahead['curve'].coefficients, expected.coefficients) and ahead['contrast'] == 4.1
    assert ahead['forecast_fallback'] is False and ahead['forecast_seconds'] > 0
    saved = D.read(D.sequence_folder(tmp_path, 'clean', 'hook', 2, 'forecast')/'forecast.json')
    assert saved['fallback'] is False and saved['cyclic_shift'] >= 0

    out = D.sequence_slot(tmp_path, 'clean', 'hook', 0, 'forecast_capped')
    assert out['shared_with'] == 'previous' and out['arm'] == 'forecast_capped'
    D.write(D.sequence_folder(tmp_path, 'clean', 'hook', 0, 'forecast_capped')/'record.json', out)
    D.write(D.sequence_folder(tmp_path, 'clean', 'hook', 1, 'capped')/'record.json', record(frames[1], 4.2))
    out = D.sequence_slot(tmp_path, 'clean', 'hook', 1, 'forecast_capped')
    assert out['shared_with'] == 'capped' and out['contrast'] == 4.2
    D.write(D.sequence_folder(tmp_path, 'clean', 'hook', 1, 'forecast_capped')/'record.json', out)
    both = D.sequence_slot(tmp_path, 'clean', 'hook', 2, 'forecast_capped')
    assert np.array_equal(both['curve'].coefficients, expected.coefficients) and both['contrast'] == 4.2
    assert seen[-1] == D.CAP_UNITS and both['fit_units'] == D.CAP_UNITS and both['forecast_fallback'] is False
    assert (D.sequence_folder(tmp_path, 'clean', 'hook', 2, 'forecast_capped')/'forecast.json').is_file()

    def refuse(*args, **kwargs):
        raise UpdateRefused('self-crossing', 'segments 3 and 40 cross')
    monkeypatch.setattr(D, 'geometry_update', refuse)
    fallback = D.sequence_slot(tmp_path, 'clean', 'hook', 2, 'forecast')
    assert fallback['forecast_fallback'] and 'self-crossing' in fallback['forecast_refused']
    assert np.array_equal(fallback['curve'].coefficients, frames[1].coefficients)
    D.write(D.sequence_folder(tmp_path, 'clean', 'hook', 1, 'forecast')/'record.json', dict(usable=False))
    assert D.sequence_slot(tmp_path, 'clean', 'hook', 2, 'forecast')['reading'] == 'unavailable'


def test_noisy_frame_zero_reuses_07s_fit_only_when_everything_matches(tmp_path, monkeypatch):
    for scene in D.NOISY_CASES:
        reused, reasons = D.reused_noisy_cold(tmp_path, scene)
        assert reasons == [] and reused['area_error'] < .05 and reused['reused_from'].startswith('results/bem/turning_target_c4')
    noise = tmp_path/'d0'/'noise'/'hook'/'0.npz'
    with np.load(noise) as saved:
        observed = saved['observed']
    assert np.array_equal(observed, D.D7.N.load(1, 0, 'hook__c4')['observed'])
    fake = tmp_path/'run07'
    folder = fake/'d0'/'sequence'/'hook'/'0'/'cold'
    D.write(folder/'record.json', dict(D.read(D.RUN_07/'d0/sequence/hook/0/cold/record.json'), seconds_limit=60.))
    (fake/'d0'/'noise'/'hook').mkdir(parents=True)
    (fake/'d0'/'noise'/'hook'/'0.npz').write_bytes((D.RUN_07/'d0/noise/hook/0.npz').read_bytes())
    monkeypatch.setattr(D, 'RUN_07', fake)
    reused, reasons = D.reused_noisy_cold(tmp_path, 'hook')
    assert reused is None and 'seconds_limit differs' in reasons


def test_truth_check_passes_rule_frames_and_fails_a_changed_one(tmp_path):
    for scene in D.CASES:
        for f in D.FRAMES[1:]:
            D.write(tmp_path/'frames'/scene/str(f)/'truth.json', D.curve_record(D.frame_truth(scene, f)))
    found = D.truth_check(tmp_path)
    assert found['passed'] and len(found['rows']) == 15
    moved = D.T.moved(D.frame_truth('hook', 3), 0j, shift_mm=.001)
    D.write(tmp_path/'frames/hook/3/truth.json', D.curve_record(moved))
    assert not D.truth_check(tmp_path)['passed']


def test_slot_order_counts_and_attempt_limit(tmp_path):
    checks = list(D.check_slots())
    assert len(checks) == 22
    assert checks[-4:] == ['checks/truths', 'checks/forecast', 'checks/noise', 'checks/noisy_frame0']
    slots = list(D.production_slots())
    assert len(set(slots)) == len(slots)
    assert D.ARMS == ('cold', 'previous', 'forecast', 'capped', 'forecast_capped')
    assert D.NOISY_ARMS == ('previous', 'forecast', 'capped')
    assert slots[:5] == [f'clean/sequence/asymmetric/0/{arm}' for arm in D.ARMS]
    assert slots.index('plot/clean/c_shape') < slots.index('d0/sequence/asymmetric/0/cold')
    assert slots.index('d0/sequence/hook/0/cold') < slots.index('d0/sequence/hook/0/previous')
    fits = [s for s in slots if '/sequence/' in s and not s.split('/')[3] == '0'
            and not (s.split('/')[-1] in ('forecast', 'forecast_capped') and s.split('/')[3] == '1')]
    assert sum(s.startswith('clean') for s in fits) == 69 and sum(s.startswith('d0') for s in fits) == 28
    assert checks[:3] == ['checks/base', 'checks/generator', 'checks/frame0']
    (tmp_path/'attempts').mkdir()
    for n in range(D.D7.MAX_ATTEMPTS):
        (tmp_path/'attempts'/f'{n:03}.json').write_text('{}')
    with pytest.raises(RuntimeError, match='Attempt 120 needs the coordinator'):
        D.D7.fit_slot(tmp_path, tmp_path, 'hook', 'previous', None, 4., None, None, ())


def test_paths_rows_and_noise_keys_are_the_contrast_4_cases_and_07s(tmp_path, monkeypatch):
    for scene in D.CASES:
        found = D.row(scene)
        assert D.case_of(scene) == found['id'] == f'{scene}__c4' and found['contrast'] == D.CONTRAST == 4
        truth, data = D.sealed_paths(scene)
        assert truth == D.C.ROOT/found['truth'] and data == D.C.ROOT/found['data'] and f'/{scene}/c4/' in str(data)
    # Given 07's frame-1 catalog, the noise rule must give back 07's frame-1 noisy catalog bit for bit: same keys.
    monkeypatch.setattr(D.D7, 'clean_paths', lambda root, scene, frame: (
        D.RUN_07/'frames'/scene/str(frame)/'truth.json', D.RUN_07/'frames'/scene/str(frame)/'observations.json'))
    made = D.make_noise(tmp_path, 'hook', 1)
    with np.load(made) as ours, np.load(D.RUN_07/'d0/noise/hook/1.npz') as theirs:
        assert set(ours.files) == set(theirs.files)
        assert all(np.array_equal(ours[k], theirs[k]) for k in ours.files)


def test_the_cap_reaches_the_fit_call_through_one_fit(monkeypatch):
    """``one_fit`` looks up ``policy`` at call time, so the capped context reaches the runner; outside it, it does not."""
    seen = []

    class Stop(Exception):
        pass

    def fit(problem, **kwargs):
        seen.append(kwargs['policy'].fit_units)
        raise Stop
    monkeypatch.setattr(D.starts, 'fit', fit)
    monkeypatch.setattr(D.starts.campaign, '_physics', lambda solver, execution: (object(), None))
    monkeypatch.setattr(D.starts, 'Problem', lambda *args: None)
    monkeypatch.setattr(D.starts, 'first_fit', lambda policy_, problem, physics: type('Op', (), dict(
        label=D.starts.FIRST_STAGE['full'], stage=type('S', (), dict(curve_modes=D.starts.STORED['full']))))())
    start = resize(sealed('hook'), 192)
    for wrapped in (True, False):
        with pytest.raises(Stop):
            if wrapped:
                with D.capped():
                    D.starts.one_fit('full', start, (), 4., None)
            else:
                D.starts.one_fit('full', start, (), 4., None)
    assert seen == [D.CAP_UNITS, 13412]


def test_identity_check_passes_a_cut_short_carry_trace_and_fails_a_changed_one(tmp_path):
    rows = [dict(stage='full_1_M11', iteration=i, work_units=u, area_error=e, seconds=.1*i)
            for i, (u, e) in enumerate(((19, .076), (76, .017), (133, .0041), (190, .0041), (247, .0041), (304, .004),
                                        (361, .004)))]
    def save(arm, kept, outcome, **change):
        folder = D.sequence_folder(tmp_path, 'clean', 'hook', 1, arm)
        trace = [dict(r, **change) if r['work_units'] == 190 else r for r in rows[:kept]]
        D.write(folder/'attempt-001'/'trace.json', dict(rows=trace))
        record = dict(trace=str((folder/'attempt-001'/'trace.json').relative_to(tmp_path)), outcome=outcome)
        D.write(folder/'record.json', record)
        return record
    save('previous', 7, 'COMPLETED_SCHEDULE')
    found = D.identity_check(tmp_path, 'clean', 'hook', save('capped', 5, 'TRIAL_SOLVE_CAP'))
    assert found['passed'] and found['rows'] == 5 and found['largest_area_difference'] == 0
    assert not D.identity_check(tmp_path, 'clean', 'hook', save('capped', 5, 'COMPLETED_SCHEDULE'))['passed']
    assert not D.identity_check(tmp_path, 'clean', 'hook', save('capped', 5, 'TRIAL_SOLVE_CAP', area_error=.0043))['passed']
    assert not D.identity_check(tmp_path, 'clean', 'hook', save('capped', 5, 'TRIAL_SOLVE_CAP', work_units=191))['passed']
    assert D.identity_check(tmp_path, 'clean', 'hook', save('capped', 5, 'TRIAL_SOLVE_CAP', area_error=.00415))['passed']
