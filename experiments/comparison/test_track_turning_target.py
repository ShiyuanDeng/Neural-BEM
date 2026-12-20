import numpy as np
import pytest

from . import track_turning_target as T


def test_rigid_motion_preserves_sample_order_area_and_pivot():
    shape = T.starts.truth_curve('hook')
    pivot = T.pivot_of(shape)
    turned = T.moved(shape, pivot, degrees=45)
    assert np.allclose(turned.values(256), pivot+(shape.values(256)-pivot)*np.exp(1j*np.pi/4))
    assert T.pivot_of(turned) == pytest.approx(pivot)
    assert T.starts.polygon(turned).area == pytest.approx(T.starts.polygon(shape).area)
    assert np.allclose(T.moved(turned, pivot, -45).coefficients, shape.coefficients)
    shifted = T.moved(shape, pivot, shift_mm=2)
    assert np.allclose((shifted.values(256)-shape.values(256))*T.C.S.LENGTH*1000, 2)


def test_sequence_continues_own_state_after_miss_and_skips_missing(tmp_path, monkeypatch):
    scene, frame = 'hook', 2
    truth_path, data_path = T.sealed_paths(scene)
    shape = T.curve_from(T.read(truth_path))
    pivot = T.pivot_of(shape)
    monkeypatch.setattr(T, 'check_catalog', lambda folder: None)
    monkeypatch.setattr(T, 'observations', lambda scene, path: ())
    monkeypatch.setattr(T, 'fit_slot', lambda root, folder, scene, arm, curve, material, *args: (curve, material))
    for arm, shift in [('previous', 1), ('known_turn', 2)]:
        prior = T.moved(shape, pivot, shift_mm=shift)
        path = tmp_path/'sequence'/scene/'1'/arm/'record.json'
        T.write(path, dict(usable=True, passed=False, final_curve=T.curve_record(prior), contrast=14+shift))
        curve, material = T.sequence_slot(tmp_path, tmp_path, scene, frame, arm)
        expected = prior if arm == 'previous' else T.moved(prior, pivot, 5)
        assert np.allclose(curve.coefficients, expected.coefficients)
        assert material == 14+shift
        T.write(path, dict(usable=False))
        assert not T.sequence_slot(tmp_path, tmp_path, scene, frame, arm)['usable']


def test_cold_uses_weak_start_on_current_data(monkeypatch):
    observations = [object()]
    def weak(initial, observation, solver, execution):
        assert observation is observations[0] and solver == 'modal_muller'
        assert np.array_equal(initial.coefficients, T.C.S.start_fixture().coefficients)
        return 2.7, {}
    monkeypatch.setattr(T.bem, 'weak_start', weak)
    assert T.cold_start('asymmetric', observations)[1] == 2.7
    assert T.starts.policy('default').warmup
    assert T.starts.policy('full').frequency_schedule == 'simultaneous'
    assert T.starts.policy('default').fit_seconds == 120


def test_frame_zero_is_given_and_scores_perfectly(tmp_path):
    record = T.sequence_slot(tmp_path, tmp_path, 'asymmetric', 0, 'previous')
    assert record['outcome'] == 'given' and record['passed']
    assert record['area_error'] < 1e-10 and record['rms_mm'] < .001


def test_frame_data_rejects_a_different_sealed_field(tmp_path, monkeypatch):
    _, path = T.sealed_paths('asymmetric')
    data = T.read(path)
    data['observed_real'][1][2] += 1
    monkeypatch.setattr(T, 'make_backend', lambda *args: (None, None))
    monkeypatch.setattr(T.C, 'generate_catalog', lambda *args: (data, dict(passed=True)))
    with pytest.raises(ValueError, match='failed qualification'):
        T.frame_data(tmp_path, 'asymmetric', 0)
    with pytest.raises(ValueError, match='Unqualified'):
        T.check_catalog(tmp_path)


def test_full_queue():
    slots = list(T.production_slots())
    assert len(set(slots)) == len(slots)
    assert sum(s.startswith('moves/') for s in slots) == 63
    assert sum(s.startswith('frames/') for s in slots) == 10
    assert sum(s.startswith('sequence/') for s in slots) == 36
    assert slots[-1] == 'plot/hook/5'


def test_range_uses_only_corrected_steps_before_first_gap():
    rows = [(1, dict(reading=T.reading(.05, .05))), (2, dict(reading=T.reading(.08,.05))),
            (4, dict(reading=T.reading(.12,None))), (8, dict(reading=T.reading(.20,.01)))]
    assert [r['reading'] for _, r in rows] == ['held', 'corrected', 'no usable state', 'corrected']
    assert T.corrected_range(rows) == dict(largest_corrected=2, first_miss_or_gap=4)
    assert T.corrected_range(rows[:1])['largest_corrected'] is None


def test_failed_entry_records_start_prunes_runner_and_keeps_going(tmp_path, monkeypatch):
    from types import SimpleNamespace
    truth, data = T.sealed_paths('hook')
    curve = T.starts.truth_curve('hook')
    def missing_entry(entry, initial, real, contrast, runner):
        T.write(runner/'configuration.json', dict(initial=T.curve_record(T.starts.resize(initial, 192))))
        T.write(runner/'checkpoint.json', {})
        return (dict(final_curve=None, final_contrast=None, stages=[], outcome='NUMERICAL_FAILURE',
                     detail='initial state is not solver-ready', physics={}, fit_and_localization_seconds=0),
                T.starts.policy(entry))
    monkeypatch.setattr(T.starts, 'one_fit', missing_entry)
    monkeypatch.setattr(T.starts, 'revision', lambda: 'test')
    monkeypatch.setattr(T.subprocess, 'run', lambda *args, **kwargs: SimpleNamespace(stdout='GPU status'))
    slot = tmp_path/'moves/hook/shift-1'
    record = T.fit_slot(tmp_path, slot, 'hook', 'shift-1', curve, 13.3, truth, data, ())
    assert not record['usable'] and record['reading'] == 'no usable state'
    assert record['start_area_error'] <= .05 and record['area_error'] is None
    runner = slot/'attempt-001/runner'
    assert sorted(p.name for p in runner.iterdir()) == ['configuration.json']
    assert (runner.parent/'gpu_before_fit.txt').is_file()
