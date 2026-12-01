"""Neutral one-transmitter inputs from the released SingleTX-EISP CYLINDER test archive, and the locked split.

An input file holds the observation of transmitter 0 and the acquisition, nothing else: no truth,
no other transmitter, no label. Every method reads the same arrays. The split is a rule on indices
alone. Schema, conventions and split are fixed in
docs/iterations/recover_multiple_interfaces/06_reconstruct_single_view/plan_inputs_baselines_scoring.md.
"""
import argparse
import hashlib
import json
import pickle
from pathlib import Path

import numpy as np

ARCHIVE = Path.home()/'Gau-Gal/data/singletx/cylinder/cylinder_test.pkl'
ARCHIVE_SHA256 = '060e9d779ec8b6ebfd299c54cf9204148cdd9f5c43b71c6b43cdc55c5b1e5cd6'
ARCHIVE_SOURCE = 'https://drive.google.com/file/d/1Lqp7uqJ5Dix-6tAFecIHwV0d7dVHeIem/view, member data/test/cylinder/cylinder_test.pkl'
INPUT_SCHEMA, OUTPUT_SCHEMA = 'singletx-observation/1', 'singletx-reconstruction/1'
TRANSMITTER = 0
RECEIVERS, RING_RADIUS_M = 32, 3.0
SALT = 'SingleTX-EISP/CYLINDER/test/{index}/recover_multiple_interfaces/06'
# Cases named or opened with their truth in earlier work: the development set.
NAMED = (2, 3, 8, 81, 353, 448, 542, 543, 864, 887, 1008)
# Never evaluation or reserve: the named cases, and indices 0-99, which earlier studies flagged one by one.
QUARANTINE = tuple(sorted(set(range(100)) | set(NAMED)))
SIZES = dict(evaluation=24, reserve=24, development_fresh=5)


def split(count=1200, quarantine=QUARANTINE):
    """The locked split: a fixed order of indices by hash, with quarantined cases kept for development."""
    order = sorted(range(count), key=lambda i: hashlib.sha256(SALT.format(index=i).encode()).hexdigest())
    fresh = [i for i in order if i not in set(quarantine)]
    a, b = SIZES['evaluation'], SIZES['evaluation']+SIZES['reserve']
    return dict(development=sorted(NAMED)+fresh[b:b+SIZES['development_fresh']],
                evaluation=fresh[:a], reserve=fresh[a:b])


def case_id(index):
    return f'c{index:04d}'


def load_archive(path=ARCHIVE):
    """The verified archive. It is a pickle, so it is opened only if its hash is the recorded one."""
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != ARCHIVE_SHA256:
        raise ValueError(f'{path}: sha256 {digest} is not the recorded archive.')
    with Path(path).open('rb') as handle:
        return pickle.load(handle)


def acquisition(archive):
    """Everything about the measurement that does not depend on the scene."""
    data, params = archive['data'], archive['params']
    k = 2*np.pi/float(params['lam_0'])
    angle = 2*np.pi*np.arange(RECEIVERS)/RECEIVERS
    receivers = RING_RADIUS_M*np.c_[np.cos(angle), np.sin(angle)]
    sources = np.asarray(data['xy_t'], float)[[TRANSMITTER]]
    x, y = np.asarray(data['x_dom'], float), np.asarray(data['y_dom'], float)
    if not (np.allclose(x, x[:1]) and np.allclose(y, y[:, :1])):
        raise ValueError('The grid is not a product of one x vector and one y vector.')
    return dict(
        sources_m=sources, receivers_m=receivers, wavenumber_per_m=k, frequency_hz=0.4e9, wave_speed_m_per_s=3.0e8,
        incident_strength=1j*k*float(params['eta_0']), background_relative_permittivity=1.0,
        grid_x_m=x[0].copy(), grid_y_m=y[:, 0].copy(),
        sampling_box_m=np.array([[x.min(), y.min()], [x.max(), y.max()]]),
        dataset_relative_permittivity_range=np.array([1.0, float(params['Ep_l'])]))


def export(indices, output, archive=None):
    """Write one input file per case and a manifest with their hashes. Returns the manifest."""
    archive = archive or load_archive()
    data, shared = archive['data'], acquisition(archive)
    output.mkdir(parents=True, exist_ok=True)
    files = {}
    for index in indices:
        scattered = (data['E_s_real'][index, :, TRANSMITTER]+1j*data['E_s_imag'][index, :, TRANSMITTER]).astype(complex)
        path = output/f'{case_id(index)}.npz'
        np.savez(path, schema=INPUT_SCHEMA, case_id=case_id(index), dataset='SingleTX-EISP CYLINDER test, released clean field',
                 release_sha256=ARCHIVE_SHA256, transmitter_index=TRANSMITTER, scattered=scattered,
                 time_convention='exp(-i w t)',
                 incident_convention='incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)',
                 grid_axis_order='relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); '
                                 'grid_x_m ascends, grid_y_m descends',
                 noise=json.dumps(dict(kind='none', level=0.0, note='the released clean scattered field, unchanged')),
                 **shared)
        files[case_id(index)] = dict(index=int(index), file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                     scattered_norm=float(np.linalg.norm(scattered)))
    return dict(schema=INPUT_SCHEMA, archive=str(ARCHIVE), archive_sha256=ARCHIVE_SHA256, archive_source=ARCHIVE_SOURCE,
                transmitter_index=TRANSMITTER, cases=files)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', required=True, choices=('development', 'evaluation', 'reserve'))
    parser.add_argument('--output', type=Path, required=True)
    arguments = parser.parse_args()
    locked = split()
    manifest = export(locked[arguments.set], arguments.output/arguments.set)
    manifest.update(set=arguments.set, split=dict(rule=SALT, named=list(NAMED), quarantine='indices 0-99 and the named cases', sizes=SIZES,
                                                  indices={name: locked[name] for name in locked}))
    (arguments.output/f'{arguments.set}_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(f'{arguments.set}: {len(manifest["cases"])} input files in {arguments.output/arguments.set}')
