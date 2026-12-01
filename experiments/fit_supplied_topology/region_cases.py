"""Shared pieces of the independent checks: layouts, exact reference fields and scene builders.

Truth and scoring live here, in ``experiments/``. The solver is reached only through its public
entry. See docs/iterations/recover_multiple_interfaces/04_fit_supplied_topology/plan_independent_checks.md.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'verify_nested_forward'), str(HERE.parent/'predict_separated_rods'),
                str(HERE.parent/'bem_on_baseline_data')]
from csi_runtime import ROOT, provenance, peak_memory_gib  # noqa: E402,F401  first: pins BLAS threads before numpy loads

import json  # noqa: E402
import subprocess  # noqa: E402

import numpy as np  # noqa: E402

import csi_data as D  # noqa: E402
import cylinder_series as rods  # noqa: E402
import nested_cylinder_series as nested  # noqa: E402
import run_nested_forward as layout_2005  # noqa: E402
import run_two_rods as layout_2001  # noqa: E402

SCENES = HERE/'scenes.json'
ORDER_STEP = 8


def relative(a, b):
    return float(np.linalg.norm(np.asarray(a)-np.asarray(b))/np.linalg.norm(b))


def load_spec():
    return json.loads(SCENES.read_text())


def layouts():
    """Masks and antenna positions in metres, as checked in activities 02 and 03."""
    mask_2001, _, digest_2001 = D.read_table(layout_2001.TABLE)
    mask_2005, _, digest_2005, check, tx_2005, rx_2005 = layout_2005.read_layout(layout_2005.TABLE)
    if digest_2001 != layout_2001.TABLE_SHA256 or digest_2005 != layout_2005.TABLE_SHA256 or not check['passes']:
        raise ValueError('A layout table is not the declared file.')
    return {'2001': dict(mask=mask_2001, tx=D.source_positions_m(), rx=D.receiver_positions_m(),
                         table=str(layout_2001.TABLE), sha256=digest_2001),
            '2005': dict(mask=mask_2005, tx=tx_2005, rx=rx_2005, table=str(layout_2005.TABLE), sha256=digest_2005)}


def wavenumber(ghz):
    return 2*np.pi*ghz*1e9/D.C0


def geometry(scene, which):
    """Centres (M, 2) and radii (M,) in metres for ``which`` in ('truth', 'start')."""
    centres = np.array([i[which]['centre_mm'] for i in scene['interfaces']])*1e-3
    radii = np.array([i[which]['radius_mm'] for i in scene['interfaces']])*1e-3
    return centres, radii


def exact_field(scene, centres, radii, materials, k, layout, regions=None):
    """Exact series field on the masked rows, for circles at these centres and radii."""
    regions = regions or scene['regions']
    interfaces = scene['interfaces']
    eps = [materials[regions[i['inside']]] for i in interfaces]
    outer = [n for n, i in enumerate(interfaces) if i['outside'] == scene['exterior']]
    if len(outer) == len(interfaces):
        order = rods.default_order(k, radii, np.array(eps))+ORDER_STEP
        table = rods.scattered_field(centres, radii, eps, k, layout['tx'], layout['rx'], order=order)
    elif len(interfaces) == 2 and len(outer) == 1:
        host, core = outer[0], 1-outer[0]
        order = nested.default_order(k, radii[host], eps[host], radii[core], eps[core])+ORDER_STEP
        table = nested.scattered_field(centres[host], radii[host], eps[host], centres[core], radii[core], eps[core],
                                       k, layout['tx'], layout['rx'], order=order)
    else:
        raise ValueError('The exact series cover separate rods, or one core in one host.')
    return table[layout['mask']]


def public_entry():
    import bem_inverse
    from bem_inverse import (Execution, FourierCurve, Observation, PointSourceAcquisition, RegionInterface, RegionScene,
                             make_backend)
    context, forward = make_backend('nodal_kress', Execution(device='cpu'))
    return dict(module=str(Path(bem_inverse.__file__).resolve()), bem_inverse=bem_inverse, context=context, forward=forward,
                Execution=Execution, FourierCurve=FourierCurve, Observation=Observation,
                PointSourceAcquisition=PointSourceAcquisition, RegionInterface=RegionInterface, RegionScene=RegionScene)


def region_scene(entry, scene, centres, radii, materials, length, regions=None):
    regions = regions or scene['regions']
    used = {name: float(materials[name]) for name in dict.fromkeys(regions.values())}
    return entry['RegionScene'](
        interfaces=tuple(entry['RegionInterface'](i['id'], entry['FourierCurve'].circle(r/length, complex(*c)/length),
                                                  inside=i['inside'], outside=i['outside'])
                         for i, c, r in zip(scene['interfaces'], centres, radii)),
        regions=dict(regions), materials=used, exterior=scene['exterior'])


def acquisition(entry, layout, length):
    return entry['PointSourceAcquisition'](layout['tx']/length, layout['rx']/length, paired=False, mask=layout['mask'])


def repository_state():
    def run(*args):
        return subprocess.run(args, capture_output=True, text=True, cwd=ROOT).stdout.strip()
    return dict(commit=run('git', 'rev-parse', 'HEAD'), branch=run('git', 'branch', '--show-current'),
                solvers_uncommitted=run('git', 'status', '--porcelain', '--', 'solvers').splitlines(),
                last_solver_commit=run('git', 'log', '-1', '--format=%H', '--', 'solvers'))
