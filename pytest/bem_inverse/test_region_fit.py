"""Public fit, rejection and accepted-state restart for supplied topologies."""
from dataclasses import replace
import json

import numpy as np
import pytest

from bem_inverse import (Execution, FourierCurve, Observation, PointSourceAcquisition,
                         RegionInterface, RegionScene, fit_regions, make_backend)


CPU = Execution(device='cpu', frequency_threads=1)
NODES = 48
UNIT = .05
ORIGIN = .35+.80j


def coated(outer_radius=.78, core_radius=.23, core_center=0j, shell=2., inclusion=2.):
    # Inner first, so insertion order differs from exterior-to-interior order.
    return RegionScene(
        (RegionInterface('inner', FourierCurve.circle(core_radius, core_center), 'core', 'host'),
         RegionInterface('outer', FourierCurve.circle(outer_radius), 'host', 'bath')),
        regions={'bath': 'air', 'host': 'shell', 'core': 'inclusion'},
        materials={'air': 1., 'shell': shell, 'inclusion': inclusion}, exterior='bath')


def measured(target, frequencies=(1.6, 2.3)):
    _, forward = make_backend('nodal_kress', CPU)
    angles = 2*np.pi*np.arange(8)/8
    ring = 2.7*np.column_stack((np.cos(angles), np.sin(angles)))
    tx = [0, 3, 5]
    observations = []
    for index, k in enumerate(frequencies):
        mask = np.ones((len(tx), len(ring)), dtype=bool)
        mask[np.arange(len(tx)), tx] = False
        mask[0, 1:2+index] = False
        acq = PointSourceAcquisition(ring[tx], ring, strength=.7-.4j, paired=False, mask=mask)
        obs = Observation(k, acq, np.ones(acq.data_shape), 1.e9*k)
        fields = forward(target, obs, contrast=None, resolution=NODES).prediction
        observations.append(replace(obs, scattered=fields))
    return tuple(observations)


def options(start, observations):
    return dict(initial=start, observations=observations, free_interfaces=None,
                free_materials=('inclusion',), update_modes={'outer': 2, 'inner': 1},
                resolution=NODES, length_unit_m=UNIT, origin_m=ORIGIN,
                bounds_m=((.28, .73), (.42, .87)), execution=CPU,
                max_iterations=2, max_seconds=60., max_work=1000)


def read(path):
    return json.loads(path.read_text())


def without_times(value):
    """Wall times can differ between two identical CPU trajectories."""
    if isinstance(value, dict):
        return {k: without_times(v) for k, v in value.items()
                if k != 'seconds' and not k.endswith('_seconds')}
    if isinstance(value, (tuple, list)):
        return [without_times(item) for item in value]
    return value


def interface_curve(record, name):
    scene = RegionScene.from_record(record)
    return next(interface.curve for interface in scene.interfaces if interface.id == name)


def test_joint_fit_round_trips_complete_scenes_and_measured_residuals(tmp_path):
    start = coated(inclusion=2.4)
    initial_record = start.to_record()
    observations = measured(coated(outer_radius=.805, core_radius=.25, core_center=.025-.015j,
                                   inclusion=2.55))
    args = options(start, observations)
    result = fit_regions(**args, output=tmp_path)
    saved = read(tmp_path/'result.json')
    endpoint = result.scene.to_record()
    assert saved['scene'] == result.accepted[-1]['scene'] == endpoint
    assert saved['accepted'] == result.accepted
    assert saved['trials'] == result.trials
    assert [s['update_modes'] for s in result.stages] == [{'outer': 1, 'inner': 1},
                                                          {'outer': 2, 'inner': 1}]
    assert [s['frequencies_hz'] for s in result.stages] == [[observations[0].frequency_hz],
                                                             [o.frequency_hz for o in observations]]
    assert start.to_record() == initial_record
    assert endpoint['materials']['shell'] == initial_record['materials']['shell']
    assert endpoint['materials']['air'] == initial_record['materials']['air']
    assert endpoint['materials']['inclusion'] != initial_record['materials']['inclusion']
    assert endpoint['exterior'] == start.exterior and endpoint['regions'] == dict(start.regions)
    for at_start, fitted in zip(start.interfaces, result.scene.interfaces):
        assert (fitted.id, fitted.inside, fitted.outside) == (at_start.id, at_start.inside, at_start.outside)
        assert np.max(np.abs(fitted.curve.values(64) - at_start.curve.values(64))) > 1e-7

    _, forward = make_backend('nodal_kress', CPU)
    restored = RegionScene.from_record(saved['accepted'][-1]['scene'])
    assert restored.to_record() == endpoint
    for nodes in (NODES, NODES+16):
        original = forward(result.scene, observations[0], contrast=None, resolution=nodes)
        replay = forward(restored, observations[0], contrast=None, resolution=nodes)
        np.testing.assert_array_equal(replay.prediction, original.prediction)
    # The public record has its own coefficient arrays and material map.
    detached_record = restored.to_record()
    detached_record['materials']['shell'] = 99.
    detached_record['interfaces'][0]['coefficients']['real'][0] += 42.
    assert restored.to_record() == saved['scene']

    by_frequency = {o.frequency_hz: o for o in observations}
    for row in result.accepted:
        state = RegionScene.from_record(row['scene'])
        relative = []
        for frequency in row['frequencies_hz']:
            obs = by_frequency[frequency]
            predicted = forward(state, obs, contrast=None, resolution=NODES).prediction
            relative.append(np.linalg.norm(predicted-obs.scattered)/np.linalg.norm(obs.scattered))
        np.testing.assert_allclose(row['relative_residuals'], relative, rtol=2e-11, atol=1e-13)


@pytest.mark.parametrize('pause_moves', [1, 2], ids=['after-material-move', 'at-stage-boundary'])
def test_resume_preserves_a_zero_jump_transition_and_remaining_stage(tmp_path, pause_moves):
    start = coated()
    target = coated(core_radius=.265, core_center=.022+.017j, inclusion=2.65)
    args = options(start, measured(target))
    # Only the named inner boundary may change. Start with a vanishing material jump.
    args.update(free_interfaces=('inner',), update_modes={'inner': 2})
    full = fit_regions(**args)
    paused = fit_regions(**args, pause_after=pause_moves, output=tmp_path/'pause')
    moves = [row for row in paused.accepted if row['status'] == 'accepted']
    assert len(moves) == pause_moves and paused.stop_reason == 'paused'
    assert paused.scene.materials['inclusion'] != start.materials['inclusion']
    np.testing.assert_allclose(interface_curve(moves[0]['scene'], 'inner').values(64),
                               start.interfaces[0].curve.values(64), atol=1e-14, rtol=0)
    if pause_moves == 1:
        assert paused.checkpoint['stage_index'] == 0 and paused.checkpoint['curvature'] is not None
        assert [label[0] for label in paused.checkpoint['labels']] == ['inner']*3 + ['inclusion']
    else:
        assert paused.checkpoint['stage_index'] == 1 and paused.checkpoint['curvature'] is None
    checkpoint_file = tmp_path/'pause'/'checkpoint.json'
    assert read(checkpoint_file) == paused.checkpoint
    resumed = fit_regions(**args, resume=checkpoint_file, output=tmp_path/'resume')
    assert resumed.scene.to_record() == full.scene.to_record()
    assert without_times(resumed.accepted) == without_times(full.accepted)
    assert without_times(resumed.trials) == without_times(full.trials)
    assert without_times(resumed.stages) == without_times(full.stages)
    assert without_times(resumed.work) == without_times(full.work)
    assert len({row['stage'] for row in resumed.accepted}) >= 2
    assert np.max(np.abs(resumed.scene.interfaces[0].curve.values(64)
                         - start.interfaces[0].curve.values(64))) > 1e-7
    np.testing.assert_allclose(resumed.scene.interfaces[1].curve.values(64),
                               start.interfaces[1].curve.values(64), atol=1e-14, rtol=0)
    changed = list(args['observations'])
    changed[0] = replace(changed[0], scattered=changed[0].scattered * 1.001)
    for override in (dict(observations=tuple(changed)), dict(free_materials=('shell',)),
                     dict(origin_m=ORIGIN+.001j), dict(material_bounds=(1., 3.))):
        with pytest.raises(ValueError):
            fit_regions(**{**args, **override}, resume=paused.checkpoint)


def test_refusal_and_higher_loss_retry_start_from_the_same_scene(monkeypatch):
    from bem_inverse.region_fit import c9_lm

    start = coated(inclusion=1.65)
    observations = measured(coated(outer_radius=.75, shell=1.9, inclusion=1.65), frequencies=(1.2,))
    args = options(start, observations)
    args.update(free_interfaces=('outer',), free_materials=('shell',), update_modes=1, max_iterations=1,
                bounds_m=((.28, .73), (ORIGIN.real+UNIT*.78+.0008, .87)))
    propose = c9_lm.solve_proposal
    damping_attempts = []

    def oversized_first_step(g, hessian, metric, damping):
        damping_attempts.append(damping)
        if len(damping_attempts) == 1:
            step = np.zeros_like(g)
            step[0] = .01     # Outward constant slider motion in metres.
            step[-1] = .12    # Increase shell permittivity too.
            return step
        return propose(g, hessian, metric, damping)

    monkeypatch.setattr(c9_lm, 'solve_proposal', oversized_first_step)
    result = fit_regions(**args)
    before = result.accepted[0]
    first, second = result.trials[:2]
    assert first['status'] == 'rejected' and first['residual_status'] == 'not_evaluated'
    assert first['relative_residuals'] is None and first['reason']
    assert first['work']['work_units'] == second['work']['work_units']
    assert first['scene']['materials']['shell'] > start.materials['shell']
    wall = interface_curve(first['scene'], 'outer')
    assert ORIGIN.real + UNIT*wall.values(64).real.max() > args['bounds_m'][1][0]
    # Geometry and material are both backtracked from the same accepted scene.
    fraction = second['step_length']/first['step_length']
    base_wall = interface_curve(before['scene'], 'outer').values(64)
    second_wall = interface_curve(second['scene'], 'outer').values(64)
    np.testing.assert_allclose(second_wall-base_wall, fraction*(wall.values(64)-base_wall), atol=1e-12)
    eps0 = start.materials['shell']
    assert np.log(second['scene']['materials']['shell']/eps0) == pytest.approx(
        fraction*np.log(first['scene']['materials']['shell']/eps0))
    uphill = next(row for row in result.trials if row['status'] == 'rejected'
                  and row['residual_status'] == 'evaluated' and row['loss'] > before['loss'])
    _, forward = make_backend('nodal_kress', CPU)
    obs, = observations
    actual = forward(RegionScene.from_record(uphill['scene']), obs, None, NODES).prediction
    expected_residual = np.linalg.norm(actual-obs.scattered)/np.linalg.norm(obs.scattered)
    assert uphill['relative_residuals'] == pytest.approx([expected_residual])
    assert len(damping_attempts) >= 2 and damping_attempts[1] > damping_attempts[0]
    assert result.trials[-1]['status'] == 'accepted'
    assert result.trials[-1]['loss'] < before['loss']
    assert result.scene.to_record() == result.trials[-1]['scene']
    assert len([row for row in result.accepted if row['status'] == 'accepted']) == 1


def test_shared_material_only_fit_and_quota_between_acceptance_and_linearization(tmp_path):
    start = coated()
    start = replace(start, regions={**start.regions, 'core': 'shell'}, materials={'air': 1., 'shell': 2.})
    target = replace(start, materials={'air': 1., 'shell': 2.55})
    args = options(start, measured(target, frequencies=(1.6,)))
    args.update(free_interfaces=(), update_modes={}, free_materials=('shell',), max_iterations=3)
    full = fit_regions(**args)
    assert full.scene.materials['shell'] > start.materials['shell']
    assert full.scene.to_record()['interfaces'] == start.to_record()['interfaces']
    assert full.scene.regions['core'] == full.scene.regions['host'] == 'shell'
    assert not full.work['reciprocal_batches']
    assert full.work['solves']['full_real:material_derivative/shell'] == sum(
        row['status'] == 'accepted' for row in full.accepted)
    first_move = next(row for row in full.accepted if row['status'] == 'accepted')
    limited = fit_regions(**{**args, 'max_work': first_move['work']['work_units']}, output=tmp_path)
    assert limited.stop_reason == 'TRIAL_SOLVE_CAP'
    assert limited.scene.to_record() == first_move['scene'] == limited.accepted[-1]['scene']
    assert limited.work['work_units'] == first_move['work']['work_units']
    assert limited.checkpoint['scene'] == full.accepted[0]['scene']
    assert read(tmp_path/'checkpoint.json')['scene'] == limited.checkpoint['scene']
    assert read(tmp_path/'result.json')['scene'] == first_move['scene']


def test_invalid_free_coordinates_and_physical_bounds_are_refused_before_fitting():
    start = coated(inclusion=2.5)
    args = options(start, measured(start, frequencies=(1.6,)))
    for override in (
        dict(free_interfaces=('ghost',)), dict(free_interfaces=('outer','outer')),
        dict(free_materials=('air',)), dict(free_materials=('shell','shell')),
        dict(free_materials=('undeclared',)), dict(update_modes={'outer': 1}),
        dict(bounds_m=((.3, .76), (.34, .81))),
    ):
        with pytest.raises(ValueError):
            fit_regions(**{**args, **override})

    for invalid in ((0., 3.), (-1., 3.), (2., 2.), (3., 2.), (1., np.inf), (np.nan, 3.),
                    (True, 3.), (1., 3j), (2.,), ((1., 3.),), (1., 2.), (3., 4.)):
        with pytest.raises(ValueError, match='material_bounds'):
            fit_regions(**args, material_bounds=invalid)


@pytest.mark.parametrize(('radius', 'target_value', 'limit'), [(.805, 2.65, 2.04), (.75, 1.6, 1.96)])
def test_shapes_keep_fitting_after_material_hits_limit(monkeypatch, radius, target_value, limit):
    from bem_inverse.forward_solvers import nodal_kress

    start = coated()  # The inner interface starts transparent. Fixed air is outside the box.
    target = coated(outer_radius=radius, inclusion=target_value)
    args = options(start, measured(target, frequencies=(1.6,)))
    args.update(update_modes=0, max_iterations=2, material_bounds=(1.96, 2.04))
    predict = nodal_kress.predict_regions

    def check_every_solve(scene, *args, **kwargs):
        assert 1.96 <= scene.materials['inclusion'] <= 2.04
        assert scene.materials['air'] == 1. and scene.materials['shell'] == 2.
        return predict(scene, *args, **kwargs)

    monkeypatch.setattr(nodal_kress, 'predict_regions', check_every_solve)
    result = fit_regions(**args)
    initial, hit, next_move = result.accepted
    assert all(1.96 <= row['scene']['materials']['inclusion'] <= 2.04 for row in result.trials)
    assert hit['scene']['materials']['inclusion'] == next_move['scene']['materials']['inclusion'] == limit
    assert next_move['loss'] < hit['loss'] < initial['loss']
    np.testing.assert_array_equal(interface_curve(initial['scene'], 'inner').coefficients,
                                  interface_curve(hit['scene'], 'inner').coefficients)
    assert np.max(np.abs(interface_curve(next_move['scene'], 'inner').values(64)
                         - interface_curve(hit['scene'], 'inner').values(64))) > 1e-5


def test_material_only_fit_stops_at_limit_and_resumes_with_same_bounds(tmp_path):
    start = coated()
    args = options(start, measured(coated(inclusion=2.6), frequencies=(1.6,)))
    args.update(free_interfaces=(), update_modes={}, max_iterations=3)
    bounds = (1.9, 2.04)
    full = fit_regions(**args, material_bounds=bounds)
    assert full.scene.materials['inclusion'] == bounds[1]
    assert full.stages[-1]['reason'] == 'gradient_tolerance'
    assert len(full.trials) == 1
    paused = fit_regions(**args, material_bounds=bounds, pause_after=1, output=tmp_path)
    assert paused.stop_reason == 'paused' and paused.checkpoint['curvature'] is not None
    assert read(tmp_path/'configuration.json')['material_bounds'] == list(bounds)
    resumed = fit_regions(**args, material_bounds=list(bounds), resume=tmp_path/'checkpoint.json')
    assert without_times(resumed.accepted) == without_times(full.accepted)
    assert without_times(resumed.work) == without_times(full.work)
    for other in (None, (1.9, 2.05)):
        with pytest.raises(ValueError, match='checkpoint does not match'):
            fit_regions(**args, material_bounds=other, resume=paused.checkpoint)


def test_blocked_material_reverses_coupled_shape_direction():
    from bem_inverse.region_fit import _solve_proposal

    # With the material at its upper limit, clipping the unconstrained proposal
    # would leave an uphill shape step. Re-solving gives a descending shape step.
    curvature = np.array([[2., 1.], [1., 2.]])
    gradient = np.array([-1., -4.])
    metric = np.eye(2)
    bounds = ([-np.inf, -.25], [np.inf, 0.])
    unconstrained = _solve_proposal(gradient, curvature, metric, .1, None)
    assert unconstrained[0] < 0 and unconstrained[1] > 0
    constrained = _solve_proposal(gradient, curvature, metric, .1, bounds)
    np.testing.assert_allclose(constrained, [1/2.1, 0.], atol=1e-14)


def test_inactive_physical_bounds_preserve_legacy_trajectory_at_log_step_cap():
    from bem_inverse.material import MaterialUnknown

    start = coated()
    target = coated(outer_radius=.805, inclusion=3.9)
    args = options(start, measured(target, frequencies=(1.6,)))
    args.update(update_modes=0, max_iterations=2)
    legacy = fit_regions(**args)
    bounded = fit_regions(**args, material_bounds=(.01, 100.))
    material = legacy.accepted[1]['scene']['materials']['inclusion']
    assert np.log(material / start.materials['inclusion']) == pytest.approx(MaterialUnknown().log_step_bound)
    assert without_times(bounded.trials) == without_times(legacy.trials)
    assert without_times(bounded.accepted) == without_times(legacy.accepted)
    assert without_times(bounded.work) == without_times(legacy.work)


def test_restart_rejects_changed_saved_work(tmp_path):
    start = coated()
    args = options(start, measured(coated(inclusion=2.25), frequencies=(1.6,)))
    args.update(free_interfaces=(), update_modes={})
    paused = fit_regions(**args, pause_after=0, output=tmp_path)
    assert paused.stop_reason == 'paused'
    path = tmp_path/'checkpoint.json'
    checkpoint = read(path)
    checkpoint['work']['work_units'] -= 1
    path.write_text(json.dumps(checkpoint))
    with pytest.raises(ValueError, match='changed region fit checkpoint'):
        fit_regions(**args, resume=path)


def test_failed_candidate_forward_keeps_accepted_scene_and_records_failed_work(monkeypatch, tmp_path):
    from bem_inverse import region_fit

    start = coated()
    args = options(start, measured(coated(inclusion=2.25), frequencies=(1.6,)))
    args.update(free_interfaces=(), update_modes={})
    context, forward = make_backend('nodal_kress', CPU)
    attempted = []

    def fail_candidate(scene, observation, contrast, resolution):
        attempted.append(scene.to_record())
        if len(attempted) == 2:
            raise ValueError('Injected candidate forward failure')
        return forward(scene, observation, contrast, resolution)

    monkeypatch.setattr(region_fit, 'make_backend', lambda *args: (context, fail_candidate))
    result = fit_regions(**args, output=tmp_path)
    base, candidate = attempted
    assert base == start.to_record() and candidate != base
    assert result.stop_reason == 'NUMERICAL_FAILURE'
    assert [row['scene'] for row in result.accepted] == [base]
    assert result.scene.to_record() == result.checkpoint['scene'] == base
    failed, = result.trials
    assert failed['scene'] == candidate and failed['status'] == 'interrupted'
    assert failed['residual_status'] == 'incomplete' and failed['relative_residuals'] is None
    assert 'Injected candidate forward failure' in failed['reason']
    assert failed['work']['failed'] == result.work['failed'] == {'full_real:trial': 1}
    assert result.work['solves']['full_real:trial'] == 1
    saved = read(tmp_path/'result.json')
    assert saved['scene'] == base and saved['trials'] == [failed]
