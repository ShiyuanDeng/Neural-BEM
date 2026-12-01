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
NOISE_SEED = 20261201
RELEASE_NOISE_CODE = 'SingleTX-EISP dataset.py, the loop under "add noise to each image" (file sha256 8344133ac3ad0e12...)'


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


def noisy(block, index, level):
    """Transmitter 0's row with the release's noise, frozen by a seed. Returns the row and its record.

    The release adds, to the real and to the imaginary part of every entry of a scene's 32 x 16 block,
    Gaussian noise of standard deviation level * rms(|block|) / sqrt(2). It draws afresh at each load;
    here the draw is fixed by (NOISE_SEED, index) and only transmitter 0's column is kept."""
    std = level*float(np.sqrt(np.mean(np.abs(block)**2)))/np.sqrt(2)
    draw = np.random.default_rng([NOISE_SEED, int(index)]).standard_normal((2,)+block.shape)
    row = block[:, TRANSMITTER]+std*(draw[0, :, TRANSMITTER]+1j*draw[1, :, TRANSMITTER])
    return row, dict(kind='additive complex Gaussian, the release\'s definition', level=level, per_component_std=std,
                     scale='level * rms of the clean scattered field over all 32 receivers and 16 transmitters of the scene / sqrt(2)',
                     seed=[NOISE_SEED, int(index)], generator='numpy default_rng, standard_normal((2, 32, 16)), column 0 kept',
                     release_code=RELEASE_NOISE_CODE,
                     differs_from_release='the release draws new noise at every load; this array is drawn once and stored')


def export(indices, output, archive=None, noise_level=0.0):
    """Write one input file per case and a manifest with their hashes. Returns the manifest."""
    archive = archive or load_archive()
    data, shared = archive['data'], acquisition(archive)
    output.mkdir(parents=True, exist_ok=True)
    files = {}
    for index in indices:
        block = (data['E_s_real'][index]+1j*data['E_s_imag'][index]).astype(complex)      # the scene's clean 32 x 16 field
        scattered, noise = block[:, TRANSMITTER], dict(kind='none', level=0.0, note='the released clean scattered field, unchanged')
        if noise_level > 0:
            scattered, noise = noisy(block, index, noise_level)
        path = output/f'{case_id(index)}.npz'
        np.savez(path, schema=INPUT_SCHEMA, case_id=case_id(index),
                 dataset='SingleTX-EISP CYLINDER test, released clean field'+(', noise added' if noise_level > 0 else ''),
                 release_sha256=ARCHIVE_SHA256, transmitter_index=TRANSMITTER, scattered=scattered,
                 time_convention='exp(-i w t)',
                 incident_convention='incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)',
                 grid_axis_order='relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); '
                                 'grid_x_m ascends, grid_y_m descends',
                 noise=json.dumps(noise),
                 **shared)
        files[case_id(index)] = dict(index=int(index), file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                     scattered_norm=float(np.linalg.norm(scattered)))
    return dict(schema=INPUT_SCHEMA, archive=str(ARCHIVE), archive_sha256=ARCHIVE_SHA256, archive_source=ARCHIVE_SOURCE,
                transmitter_index=TRANSMITTER, noise_level=noise_level, cases=files)


def export_truth(indices, output, archive=None):
    """Scoring-only files for development cases: the truth map and the clean field of all transmitters.

    No reconstruction may open this folder. Evaluation and reserve truth is never exported here."""
    locked = split()
    if set(indices) - set(locked['development']):
        raise PermissionError('Truth is exported for development cases only.')
    archive = archive or load_archive()
    data = archive['data']
    output.mkdir(parents=True, exist_ok=True)
    for index in indices:
        np.savez(output/f'{case_id(index)}.npz', case_id=case_id(index), release_sha256=ARCHIVE_SHA256,
                 relative_permittivity=np.asarray(data['epsilon_gt'][index], float),
                 scattered_all_transmitters=(data['E_s_real'][index]+1j*data['E_s_imag'][index]).astype(complex),
                 sources_m=np.asarray(data['xy_t'], float))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', required=True, choices=('development', 'evaluation', 'reserve'))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--noise-level', type=float, default=0.0, help='0 for the clean row; 0.05 for the paired noisy condition')
    parser.add_argument('--truth', action='store_true', help='also write scoring-only truth files (development only)')
    arguments = parser.parse_args()
    locked = split()
    name = arguments.set+(f'_noise{round(100*arguments.noise_level):02d}' if arguments.noise_level > 0 else '')
    manifest = export(locked[arguments.set], arguments.output/name, noise_level=arguments.noise_level)
    if arguments.truth:
        export_truth(locked[arguments.set], arguments.output.parent/'truth_scoring_only'/arguments.set)
    manifest.update(set=arguments.set, split=dict(rule=SALT, named=list(NAMED), quarantine='indices 0-99 and the named cases', sizes=SIZES,
                                                  indices={name: locked[name] for name in locked}))
    (arguments.output/f'{name}_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(f'{name}: {len(manifest["cases"])} input files in {arguments.output/name}')
