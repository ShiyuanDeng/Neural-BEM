import numpy as np
import pytest

from . import track_turning_target_noisy as D


def clean_of(scene, frame):
    data = D.read(D.clean_paths(scene, frame)[1])
    return np.asarray(data['clean_real'])+1j*np.asarray(data['clean_imag'])


@pytest.mark.parametrize('scene', D.CASES)
def test_frame_zero_noise_is_the_shared_protocol_array(scene):
    observed, sigma = D.draw(clean_of(scene, 0), 0, scene, 0)
    saved = D.N.load(1, 0, D.case_of(scene))
    assert np.array_equal(observed, saved['observed'])
    assert np.array_equal(sigma, saved['sigma_real_imag'])


def test_frame_seeds_are_fixed_and_differ_by_frame():
    clean = clean_of('hook', 0)
    units = []
    for frame in D.FRAMES:
        first, sigma = D.draw(clean, 0, 'hook', frame)
        again, _ = D.draw(clean, 0, 'hook', frame)
        assert np.array_equal(first, again)
        units.append((first-clean)/sigma)
    for i in range(len(units)):
        for j in range(i):
            assert not np.allclose(units[i], units[j])
    other, sigma = D.draw(clean, 1, 'hook', 2)
    assert not np.allclose((other-clean)/sigma, units[2])


def test_noise_files_hold_one_percent_and_reach_the_fit(tmp_path):
    path = D.make_noise(tmp_path, 0, 'asymmetric', 3)
    assert D.make_noise(tmp_path, 0, 'asymmetric', 3) == path          # checked, not replaced
    with np.load(path) as saved:
        assert saved['realized_relative'].mean() == pytest.approx(.01, rel=.15)
        assert saved['expected_relative'] == .01 and int(saved['frame']) == 3
        observed, sigma = saved['observed'], saved['sigma_real_imag']
    real = D.noisy_real('asymmetric', path)
    assert len(real) == 19 and all(o.sigma_real_imag > 0 for o in real)
    assert np.allclose([o.sigma_real_imag for o in real], sigma)
    assert np.array_equal(np.array([np.asarray(o.scattered).reshape(-1) for o in real]).T, observed)
    np.savez_compressed(path, **{**dict(np.load(path)), 'observed': observed+1e-12})
    with pytest.raises(ValueError, match='differs from its rule'):
        D.make_noise(tmp_path, 0, 'asymmetric', 3)


def test_previous_arm_carries_its_own_untouched_state(tmp_path, monkeypatch):
    shape = D.curve_from(D.read(D.T.sealed_paths('hook')[0]))
    prior = D.T.moved(shape, D.T.pivot_of(shape), degrees=7, shift_mm=1)
    path = tmp_path/'d0'/'sequence'/'hook'/'2'/'previous'/'record.json'
    D.write(path, dict(usable=True, passed=False, final_curve=D.T.curve_record(prior), contrast=12.5))
    monkeypatch.setattr(D, 'fit', lambda root, folder, scene, arm, curve, material, *args: dict(curve=curve, contrast=material))
    monkeypatch.setattr(D, 'residual', lambda record, real: None)
    record = D.sequence_slot(tmp_path, 0, 'hook', 3, 'previous')
    assert np.array_equal(record['curve'].coefficients, prior.coefficients) and record['contrast'] == 12.5
    assert record['noise_percent'] == 1 and len(record['noise_declared']) == 19
    D.write(path, dict(usable=False))
    assert D.sequence_slot(tmp_path, 0, 'hook', 3, 'previous')['reading'] == 'unavailable'


def test_frame_zero_previous_is_given_and_cold_is_fitted(tmp_path, monkeypatch):
    given = D.sequence_slot(tmp_path, 0, 'asymmetric', 0, 'previous')
    assert given['outcome'] == 'given' and given['area_error'] < 1e-10 and given['contrast'] == 13.3
    monkeypatch.setattr(D.T.bem, 'weak_start', lambda initial, observation, solver, execution: (2.5, {}))
    monkeypatch.setattr(D, 'fit', lambda root, folder, scene, arm, curve, material, truth, data, real: dict(arm=arm, data=data, real=real))
    monkeypatch.setattr(D, 'residual', lambda record, real: None)
    cold = D.sequence_slot(tmp_path, 0, 'asymmetric', 0, 'cold')
    assert cold['data'] == D.noise_path(tmp_path, 0, 'asymmetric', 0)
    assert all(o.sigma_real_imag > 0 for o in cold['real'])


def test_slot_order_and_budget(tmp_path):
    slots = list(D.production_slots(0))
    fits = [s for s in slots if '/sequence/' in s and not s.endswith('/0/previous')]
    assert len(fits) == 18 and slots[0] == 'd0/sequence/asymmetric/0/previous'
    assert slots.index('d0/plot/asymmetric') < slots.index('d0/sequence/hook/0/previous')
    assert not any('/5/' in s for s in slots)
    (tmp_path/'attempts').mkdir()
    for n in range(D.LIMIT):
        (tmp_path/'attempts'/f'{n:03}.json').write_text('{}')
    with pytest.raises(RuntimeError, match='allows 40'):
        D.fit(tmp_path, tmp_path, 'hook', 'cold', None, 1., None, None, ())


def test_entry_changed_only_by_the_noise_cleanup_is_admitted(tmp_path):
    truth_path = D.T.sealed_paths('hook')[0]
    truth = D.curve_from(D.read(truth_path))
    coefficients = np.array(D.resize(D.T.moved(truth, D.T.pivot_of(truth), degrees=-5), 192).coefficients)
    coefficients[0] += 1e-6                                                # a harmonic above band 64
    initial = D.T.FourierCurve(coefficients)
    attempt = tmp_path/'attempt-001'
    D.write(attempt/'runner'/'entry_state.json', dict(curve=D.T.curve_record(D.resize(D.resize(initial, 64), 192))))
    D.write(attempt/'returned_outline.json', D.T.curve_record(truth))

    def record():
        return dict(usable=False, attempt=1, contrast=13.3, start_area_error=.08, reading='no usable state',
                    truth_path=str(truth_path.relative_to(D.C.ROOT)),
                    entry_check=dict(configuration_difference=0., stored_band=192))
    admitted = D.entry_after_cleanup(record(), tmp_path, initial)
    assert admitted['usable'] and admitted['reading'] == 'corrected' and admitted['area_error'] < 1e-10
    assert admitted['entry_after_noise_cleanup']['difference'] == 0
    assert admitted['entry_after_noise_cleanup']['removed_above_band'] > 0
    D.write(attempt/'runner'/'entry_state.json', dict(curve=D.T.curve_record(initial)))
    assert not D.entry_after_cleanup(record(), tmp_path, initial)['usable']        # not the crop: refused
    changed = record()
    changed['entry_check']['configuration_difference'] = 1e-9
    assert not D.entry_after_cleanup(changed, tmp_path, initial)['usable']         # start not received: refused
