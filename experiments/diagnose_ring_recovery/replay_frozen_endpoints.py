"""Check fitted rasters and replay the eight held-back rows of each frozen Activity 15 scene."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from bem_inverse import RegionScene, single_view
from bem_inverse.continuation.geometry import signed_area
from bem_inverse.io import digest, read, write
from experiments.diagnose_ring_recovery.fit_hypothesis import training_replay
from experiments.reconstruct_single_view.run import read_observation
from gpr_bem_kress.multicomponent import (
    MultiComponentAssemblyConfig, _component_pair_clearance, _required_pair_clearance,
)


def check_frozen_scene(root, entry):
    assert digest(root / entry['map']) == entry['map_sha256']
    assert digest(root / entry['result']) == entry['result_sha256']
    result = read(root / entry['result'])
    encoded = json.dumps(result['scene'], sort_keys=True, separators=(',', ':'), allow_nan=False)
    assert sha256(encoded.encode()).hexdigest() == entry['scene_sha256']
    return result


def dimensions(scene):
    shapes = []
    for interface in scene.interfaces:
        curve = interface.curve
        center = curve.coefficients[curve.band]
        area = signed_area(curve.coefficients)
        shapes.append(dict(interface=interface.id, inside=interface.inside, outside=interface.outside,
                           fourier_modes=curve.modes, zero_mode_center_xy_m=[center.real, center.imag],
                           enclosed_area_m2=area, equal_area_radius_m=np.sqrt(area/np.pi)))
    return shapes


def clearance(scene):
    parts = scene.nodes(64).components
    if len(parts) == 1:
        return None
    outer, inner = parts
    distance, intersects, nested = _component_pair_clearance(outer, inner)
    required = _required_pair_clearance(outer, inner, MultiComponentAssemblyConfig())
    return dict(nodes_per_interface=64, distance_m=distance, required_m=required,
                slack_m=distance-required, intersects=intersects, nested=nested)


def trial_summary(trajectory, result):
    trials = trajectory['trials']
    accepted = [row for row in trials if row['status'] == 'accepted']
    assert len(accepted) == result['accepted_moves']
    reasons = Counter(row['reason'] for row in trials if row['status'] == 'rejected')
    refusals = Counter(row['reason'] for row in trials if row['status'] == 'rejected'
                       and row['residual_status'] == 'not_evaluated')
    low, high = result['settings']['material_bounds']
    hits = {}
    for key in result['settings']['free_materials']:
        hits[key] = {}
        for label, value in [('lower', low), ('upper', high)]:
            hits[key][label] = dict(
                attempted=sum(row['scene']['materials'][key] == value for row in trials),
                accepted=sum(row['scene']['materials'][key] == value for row in accepted),
                endpoint=result['scene']['materials'][key] == value)
    return dict(trials=len(trials), accepted=len(accepted), rejection_reasons=dict(reasons),
                unevaluated_geometry_refusals=dict(refusals),
                incomplete=sum(row['residual_status'] == 'incomplete' for row in trials),
                exact_physical_bound_hits=hits)


def replay(root, release, entry, result):
    case = entry['case']
    scene = RegionScene.from_record(result['scene'])
    with np.load(release['cases'][case]['file'], allow_pickle=False) as archive:
        case_id, native, _, background, x, y = read_observation(archive)
    assert case_id == case
    raster = single_view.rasterize_scene(scene, x, y, background)
    with np.load(root / entry['map'], allow_pickle=False) as archive:
        saved = archive['relative_permittivity']
        assert np.array_equal(saved, raster)
    folder = (root / entry['result']).parent
    trajectory = read(folder / 'trajectory/result.json')
    checks = dict(map_sha256=entry['map_sha256'], scene_sha256=entry['scene_sha256'],
                  raster_exactly_reproduced=True, shape=list(raster.shape),
                  raster_f64le_sha256=sha256(raster.astype('<f8').tobytes()).hexdigest(),
                  interfaces=dimensions(scene), materials=dict(scene.materials),
                  clearance=clearance(scene), trial_history=trial_summary(trajectory, result))
    write(folder / 'endpoint_checks.json', checks)
    rows = release['held_back_receivers']
    assert rows == [3, 7, 11, 15, 19, 23, 27, 31] and not set(rows).intersection(result['training_rows'])
    subset = single_view._subset(native, *single_view._native_data(native), np.array(rows))
    record = training_replay(scene, subset)
    observed = subset.scattered.ravel()
    write(folder / 'held_back.json', dict(case=case, topology=entry['topology'],
          solver='nodal_kress', nodes_per_interface=64, receiver_rows=rows, transmitter_index=0,
          input_sha256=entry['input_sha256'], map_sha256=entry['map_sha256'], scene_sha256=entry['scene_sha256'],
          measured_real=observed.real, measured_imag=observed.imag, **record))


def main(root):
    frozen = read(root / 'method_endpoint_freeze.json')
    assert digest(root / 'release_manifest.json') == frozen['release_sha256']
    release = read(root / 'release_manifest.json')
    for case in release['cases'].values():
        assert digest(case['file']) == case['sha256']
    prepared = []
    for entry in frozen['entries']:
        result = check_frozen_scene(root, entry)
        folder = (root / entry['result']).parent
        if (folder / 'held_back.json').exists():
            raise FileExistsError(f'Held-back replay already recorded in {folder}')
        prepared.append((entry, result))
    for entry, result in prepared:
        replay(root, release, entry, result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_root', type=Path)
    main(parser.parse_args().run_root)
