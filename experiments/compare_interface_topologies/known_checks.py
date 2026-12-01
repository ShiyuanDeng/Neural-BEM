"""Endpoint and model-reduction checks on training views of the known scenes.

The caller supplies the training observations and the public nodal forward call.
All distance checks use metres. Only one body, two siblings or a host with one
child are compared here. A reduced model always keeps the surviving fitted curves.
"""
from dataclasses import replace
from itertools import combinations

import numpy as np

from bem_inverse import b5_residual
from bem_inverse.continuation.geometry import grid_size, signed_area
from bem_inverse.region_fit import _layout
from bem_inverse.stage_types import BackendConfig
from gpr_bem_kress.multicomponent import (MultiComponentKressSolveConfig,
                                          _component_pair_clearance, _required_pair_clearance,
                                          _validate_exterior_points)
from ordered_boundary import OrderedBoundary2D


WEAK_LOG_JUMP = .01
SMALL_RADIUS_M = .002
MAX_VIEW_CHANGE = .001
ACTIVE_MARGIN_M = .0001


def _family(scene):
    if scene is None:
        return 'background'
    outer_count = sum(i.outside == scene.exterior for i in scene.interfaces)
    if len(scene.interfaces) == 1 and outer_count == 1:
        return 'disk'
    if len(scene.interfaces) == 2:
        return {1: 'nested', 2: 'siblings'}[outer_count]
    raise ValueError('Expected one fitted body, two siblings or two nested interfaces.')


def _geometry(scene, resolution, unit, origin_m, bounds_m, observations):
    boundary = scene.nodes(resolution)
    settings = MultiComponentKressSolveConfig()
    box_slack = None
    if bounds_m is not None:
        (xmin, ymin), (xmax, ymax) = np.asarray(bounds_m, float)
        slack = []
        for interface in scene.interfaces:
            points = origin_m + unit * interface.curve.values(grid_size(interface.curve.band))
            slack.extend((min(points.real)-xmin, xmax-max(points.real),
                          min(points.imag)-ymin, ymax-max(points.imag)))
        box_slack = float(min(slack))
    pairs = []
    for first, second in combinations(boundary.components, 2):
        distance, _, _ = _component_pair_clearance(first, second)
        required = _required_pair_clearance(first, second, settings.assembly)
        pairs.append(dict(interfaces=[first.component_id, second.component_id],
                          distance_m=unit*distance, required_m=unit*required,
                          slack_m=unit*(distance-required)))

    exposed = OrderedBoundary2D(tuple(c for c, i in zip(boundary.components, scene.interfaces)
                                       if i.outside == scene.exterior))
    required = settings.field_point_clearance(exposed)
    antennas = {}
    for name in ('sources', 'receivers'):
        points = np.unique(np.concatenate([getattr(o.acquisition, name) for o in observations]), axis=0)
        distance = _validate_exterior_points(points, exposed, name=name, minimum_clearance=required)
        antennas[name] = dict(distance_m=unit*distance, required_m=unit*required,
                              slack_m=unit*(distance-required))
    slacks = [row['slack_m'] for row in pairs] + [row['slack_m'] for row in antennas.values()]
    if box_slack is not None:
        slacks.append(box_slack)
    return dict(within_bounds=bool(min(slacks) > ACTIVE_MARGIN_M), active_margin_m=ACTIVE_MARGIN_M,
                box_slack_m=box_slack, interface_pairs=pairs, exterior_antennas=antennas)


def _fields(scene, observations, forward, resolution):
    if scene is None:
        return [np.zeros(o.scattered.size, complex) for o in observations]
    fields = [np.asarray(forward(scene, o, contrast=None, resolution=resolution).prediction).reshape(-1)
              for o in observations]
    if any(f.size != o.scattered.size or not np.isfinite(f).all() for f, o in zip(fields, observations)):
        raise ValueError('Training predictions must be finite and have all measured rows.')
    return fields


def _view_changes(full, reduced, observations, source_ids):
    changes = []
    for original, other, obs in zip(full, reduced, observations):
        acq = obs.acquisition
        if acq.mask is None:
            counts = np.ones(len(acq.sources), int) if acq.paired else np.full(len(acq.sources), len(acq.receivers))
        else:
            counts = acq.mask.sum(axis=1)
        measured = obs.scattered.reshape(-1)
        offset = 0
        for source, count in zip(source_ids, counts):
            if count:
                rows = slice(offset, offset+count)
                norm = np.linalg.norm(measured[rows])
                if norm == 0 or not np.isfinite(norm):
                    raise ValueError('A training view has no finite nonzero reference norm.')
                change = np.linalg.norm(original[rows]-other[rows])/norm
                if not np.isfinite(change):
                    raise ValueError('Nonfinite reduction error on a training view.')
                changes.append(dict(frequency_hz=float(obs.frequency_hz), source_id=int(source),
                                    relative_change=float(change)))
            offset += count
        if offset != measured.size:
            raise ValueError('Training source counts do not match measured rows.')
    return changes


def _without(scene, ids):
    # Merge each removed inside region into its outside, promoting any surviving
    # children to their nearest remaining parent. This also handles a transparent host.
    removed = {i.inside: i.outside for i in scene.interfaces if i.id in ids}
    remaining = []
    for interface in scene.interfaces:
        if interface.id not in ids:
            outside = interface.outside
            while outside in removed:
                outside = removed[outside]
            remaining.append(replace(interface, outside=outside))
    if not remaining:
        return None
    regions = {key: material for key, material in scene.regions.items() if key not in removed}
    return replace(scene, interfaces=tuple(remaining), regions=regions,
                   materials={key: scene.materials[key] for key in set(regions.values())})


def _collapse(scene, full, observations, source_ids, forward, resolution, unit):
    qualified = []
    flags = []
    for interface in scene.interfaces:
        inside = scene.materials[scene.regions[interface.inside]]
        outside = scene.materials[scene.regions[interface.outside]]
        jump = abs(np.log(inside)-np.log(outside))
        radius = unit*np.sqrt(signed_area(interface.curve.coefficients)/np.pi)
        flagged = bool(jump <= WEAK_LOG_JUMP or radius <= SMALL_RADIUS_M)
        flags.append(dict(interface=interface.id, abs_log_jump=float(jump), equal_area_radius_m=float(radius),
                          tested_for_removal=flagged))
        if flagged:
            qualified.append(interface.id)

    attempts = []
    selected = None
    for size in range(len(qualified), 0, -1):
        for ids in combinations(qualified, size):
            reduced = _without(scene, ids)
            reduced_fields = _fields(reduced, observations, forward, resolution)
            changes = _view_changes(full, reduced_fields, observations, source_ids)
            worst = max(row['relative_change'] for row in changes)
            row = dict(removed=list(ids), family=_family(reduced), per_view=changes,
                       maximum_relative_change=worst, passes=bool(worst <= MAX_VIEW_CHANGE))
            attempts.append(row)
            if row['passes'] and (selected is None or worst < selected['maximum_relative_change']):
                selected = row
        if selected is not None:
            break
    return dict(flags=flags, attempts=attempts, removed=[] if selected is None else selected['removed'],
                effective_family=_family(scene) if selected is None else selected['family'],
                weak_log_jump=WEAK_LOG_JUMP, small_radius_m=SMALL_RADIUS_M, view_change_limit=MAX_VIEW_CHANGE)


def check_endpoint(*, family, result, initial, observations, source_ids, forward, resolution, length_unit_m,
                   origin_m=0j, bounds_m=None, noise_floor=0.):
    """Check a frozen endpoint using only the common training data and their geometry.

    `noise_floor` is the declared relative training noise level, zero for noiseless data.
    The floor in B5 loss is half its square.
    Each proposed reduction must pass independently for every frequency and source.
    """
    report = dict(eligible=False, reasons=[], fit_ok=False, bounds_ok=False, stop_reason=result.stop_reason,
                  effective_family=family, training=None, geometry=None, collapse=None)
    if result.stop_reason != 'completed':
        report['reasons'].append('incomplete_fit')
    observations = tuple(observations)
    source_ids = tuple(source_ids)
    try:
        if not observations or not np.isfinite(noise_floor) or noise_floor < 0:
            raise ValueError('Expected training observations and a nonnegative finite noise floor.')
        if (len(set(source_ids)) != len(source_ids)
                or any(len(o.acquisition.sources) != len(source_ids) for o in observations)):
            raise ValueError('Every training source needs its unique acquisition ID.')
        scene = result.scene
        if _family(initial) != family or _family(scene) != family:
            raise ValueError('The initial and fitted interfaces must match the requested family.')
        if not result.accepted or result.accepted[-1]['scene'] != scene.to_record():
            report['reasons'].append('missing_or_mismatched_last_accepted_scene')
        layout = _layout(observations, BackendConfig().residual_floor)
        start = _fields(initial, observations, forward, resolution)
        first = b5_residual.evaluate_blocks(initial, start, (), layout).loss
        full = _fields(scene, observations, forward, resolution)
        last = b5_residual.evaluate_blocks(scene, full, (), layout).loss
        if not np.isfinite([first, last]).all():
            raise ValueError('Nonfinite common training loss.')
        floor = .5*noise_floor**2
        tolerance = 64*np.finfo(float).eps*max(first, last)
        report['training'] = dict(initial_loss=first, final_loss=last, loss_floor=floor,
                                  improvement_tolerance=tolerance)
        if not (first-last > tolerance or max(first, last) <= floor):
            report['reasons'].append('no_training_loss_improvement')
        report['fit_ok'] = not report['reasons']
        geometry = _geometry(scene, resolution, length_unit_m, origin_m, bounds_m, observations)
        report.update(geometry=geometry, bounds_ok=geometry['within_bounds'])
        if not report['bounds_ok']:
            report['reasons'].append('active_geometry_bound')
        if not report['reasons']:
            collapse = _collapse(scene, full, observations, source_ids, forward, resolution, length_unit_m)
            report.update(collapse=collapse, effective_family=collapse['effective_family'])
            if collapse['effective_family'] == 'background':
                report['reasons'].append('reduced_to_background_outside_declared_families')
            report['eligible'] = not report['reasons']
    except (ValueError, FloatingPointError, np.linalg.LinAlgError) as error:
        report['reasons'].append(str(error))
    return report
