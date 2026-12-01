"""Made-up scenes on the native SingleTX-EISP acquisition: a solid cylinder, two cylinders, and two air cavities.

`build` writes one source file, kept outside the checkout until the method maps are frozen, and the
neutral inputs: transmitter 0's row per case, clean and with stored 5% noise, under random case names.
Geometry, checks and blinding are fixed in
docs/iterations/recover_multiple_interfaces/13_score_topology_cases/plan.md.
"""
import argparse
import hashlib
import json
import os
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'results/multiple_interfaces/2026-12-01_score_topology_cases'
for folder in ('reconstruct_single_view', 'single_view_development_baselines', 'predict_separated_rods', 'verify_nested_forward'):
    sys.path.insert(0, str(HERE.parent/folder))
sys.path.insert(0, str(HERE))
import neutral_inputs as N  # noqa: E402
import topology as T  # noqa: E402

MATERIAL = 1.30
HOST = dict(centre=(-.20, .15), radius=.45)
CAVITY_RADIUS = .20
SCENES = dict(
    solid=dict(discs=[HOST], cavity=None),
    two_cylinders=dict(discs=[dict(centre=(-.40, .25), radius=.25), dict(centre=(.40, -.25), radius=.25)], cavity=None),
    cavity_centred=dict(discs=[HOST], cavity=dict(centre=HOST['centre'], radius=CAVITY_RADIUS)),
    cavity_offset=dict(discs=[HOST], cavity=dict(centre=(-.193, .300), radius=CAVITY_RADIUS)))
NUMBERS = (1301, 1302, 1303, 1304)
CONDITIONS = dict(clean=0., noise05=.05)
SOURCE_SCHEMA = 'singletx-manufactured-source/1'
LOCK_SHA256 = 'e543af4a42d4601b70d1a84780984128900922fb2b28b182acadd7a49931907c'


def disc(x, y, centre, radius):
    return np.hypot(x-centre[0], y-centre[1]) <= radius


def raster(scene, x, y):
    """Truth map and cavity mask on the grid nodes. A pixel is material when its node lies inside a disc."""
    material = np.zeros(x.shape, bool)
    for d in scene['discs']:
        material |= disc(x, y, **d)
    cavity = disc(x, y, **scene['cavity']) if scene['cavity'] else np.zeros(x.shape, bool)
    return np.where(material & ~cavity, MATERIAL, 1.), cavity


def check_raster(name, truth, cavity):
    described = T.describe_truth(truth)
    expected = dict(solid=(1, []), two_cylinders=(2, []), cavity_centred=(1, [int(cavity.sum())]),
                    cavity_offset=(1, [int(cavity.sum())]))[name]
    if (described['objects'], described['enclosed_background_pixels']) != expected:
        raise ValueError(f'{name}: the raster has {described["objects"]} objects and holes '
                         f'{described["enclosed_background_pixels"]}, expected {expected}.')
    if cavity.any() and not np.array_equal(T.holes(truth > 1.)[0], cavity):
        raise ValueError(f'{name}: the hole of the raster is not the cavity.')


def exact_series(scene, k, sources, receivers, strength):
    """Field of the smooth circles, (32, 16), from the independent series of activities 02 and 03."""
    if scene['cavity']:
        import nested_cylinder_series as series
        host = scene['discs'][0]
        field = series.scattered_field(host['centre'], host['radius'], MATERIAL, scene['cavity']['centre'],
                                       scene['cavity']['radius'], 1., k, sources, receivers)
    else:
        import cylinder_series as series
        field = series.scattered_field([d['centre'] for d in scene['discs']], [d['radius'] for d in scene['discs']],
                                       [MATERIAL]*len(scene['discs']), k, sources, receivers)
    return strength*np.asarray(field).T


def relative(a, b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build(sealed):
    if ROOT in sealed.resolve().parents or sealed.exists() or (RUN/'release_manifest.json').exists():
        raise SystemExit('The source file must be new and outside the checkout, and no release may exist yet.')
    from classical_geometry import NativeOperator, mom
    archive = N.load_archive()
    shared, sources = N.acquisition(archive), np.asarray(archive['data']['xy_t'], float)
    del archive
    operator = NativeOperator(shared, sources)
    x, y, k = operator.x, operator.y, float(shared['wavenumber_per_m'])
    names = list(SCENES)
    secrets.SystemRandom().shuffle(names)
    cases = {}
    for number, name in zip(NUMBERS, names):
        scene = SCENES[name]
        truth, cavity = raster(scene, x, y)
        check_raster(name, truth, cavity)
        block = operator.predict(truth-1.)[1]
        dense = mom.simulate(truth, x_grid=x, y_grid=y, tx_xy=sources, rx_xy=shared['receivers_m'],
                             frequency_ghz=float(shared['frequency_hz'])/1e9).E_scattered
        smooth = exact_series(scene, k, sources, shared['receivers_m'], complex(shared['incident_strength']))
        checks = dict(dense_release_style_solve=relative(block, dense), limit=1e-5,
                      smooth_circles_exact_series_all=relative(block, smooth),
                      smooth_circles_exact_series_transmitter0=relative(block[:, 0], smooth[:, 0]))
        if not checks['dense_release_style_solve'] <= checks['limit']:
            raise ValueError(f'{name}: the pixel solve and the dense solve differ by {checks["dense_release_style_solve"]:.3g}.')
        cases[f'm{number}'] = dict(scene=name, geometry=scene, noise_seed=[N.NOISE_SEED, number], checks=checks,
                                   material_pixels=int((truth > 1.).sum()), cavity_pixels=int(cavity.sum()),
                                   relative_permittivity=truth.tolist(), scattered_real=block.real.tolist(),
                                   scattered_imag=block.imag.tolist())
    source = dict(schema=SOURCE_SCHEMA, salt=secrets.token_hex(16), built_utc=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                  note='Made-up scenes. Not part of any release. Truth and all 16 transmitters: scoring only.',
                  forward='pixel forward model of the release (NativeOperator, FFT with GMRES to 1e-9), all 16 transmitters',
                  material_relative_permittivity=MATERIAL, acquisition_release_sha256=N.ARCHIVE_SHA256,
                  builder_sha256=sha(__file__), cases=cases)
    sealed.parent.mkdir(parents=True, exist_ok=True)
    sealed.write_text(json.dumps(source)+'\n')
    digest = sha(sealed)
    manifest = dict(schema=N.INPUT_SCHEMA, kind='manufactured scenes on the native acquisition; case names carry no meaning',
                    source_sha256=digest, method_lock_sha256=LOCK_SHA256, transmitter_index=N.TRANSMITTER,
                    output_root=str((RUN/'cases').relative_to(ROOT)), conditions={})
    for condition, level in CONDITIONS.items():
        folder = RUN/'inputs'/condition
        folder.mkdir(parents=True, exist_ok=False)
        files = {}
        for case, record in cases.items():
            block = np.array(record['scattered_real'])+1j*np.array(record['scattered_imag'])
            scattered, noise = block[:, N.TRANSMITTER], dict(kind='none', level=0.0, note='the clean simulated field, unchanged')
            if level > 0:
                scattered, noise = N.noisy(block, int(case[1:]), level)
            path = folder/f'{case}.npz'
            np.savez(path, schema=N.INPUT_SCHEMA, case_id=case,
                     dataset='manufactured scene on the native SingleTX-EISP CYLINDER acquisition, simulated clean field'
                             + (', noise added' if level > 0 else ''),
                     release_sha256=digest, transmitter_index=N.TRANSMITTER, scattered=scattered,
                     time_convention='exp(-i w t)',
                     incident_convention='incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)',
                     grid_axis_order='relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); '
                                     'grid_x_m ascends, grid_y_m descends',
                     noise=json.dumps(noise), **shared)
            files[case] = dict(file=str(path.relative_to(ROOT)), sha256=sha(path))
        manifest['conditions'][condition] = dict(noise_level=level, cases=files)
    (RUN/'release_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    worst = max(c['checks']['dense_release_style_solve'] for c in cases.values())
    gaps = sorted(round(c['checks']['smooth_circles_exact_series_transmitter0'], 4) for c in cases.values())
    print(f'source sha256 {digest}\nmanifest sha256 {sha(RUN/"release_manifest.json")}')
    print(f'dense check, worst of four: {worst:.3g}; gap to smooth circles, transmitter 0, sorted: {gaps}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('build',))
    parser.add_argument('--sealed', type=Path, required=True, help='new source file, outside the checkout')
    build(parser.parse_args().sealed)
