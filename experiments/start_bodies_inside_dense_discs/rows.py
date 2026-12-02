"""Activity 42: the two open sets of rows, read from committed files of activities 38 and 40.

development: the 360 rows of activity 38 (seed 20261202). check: the 360 rows of activity 40
(seed 20261240), used once and never to choose. Inputs and maps come from the committed tarballs.
Rules: docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/plan.md.
"""
import csv
import functools
import io
import tarfile

import numpy as np

from experiments.test_off_distribution_cylinders import scenes as SC

RESULTS = SC.ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-02_start_bodies_inside_dense_discs"
PLAN = "docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/plan.md"
SETS = {"development": RESULTS/"2026-12-02_test_off_distribution_cylinders", "check": RESULTS/"2026-12-02_retest_look_ahead_fit_blind"}
GROUPS = dict(SC.GROUPS)                         # group -> (permittivity shift, noise level)
DENSE = ("eps_plus_1.0", "eps_plus_2.0")
TRANSMITTER = np.array([3., 0.])


@functools.lru_cache(None)
def _members(path):
    with tarfile.open(path) as tar:
        return {m.name: tar.extractfile(m).read() for m in tar if m.isfile()}


def input_bytes(which, group, sid):
    return _members(SETS[which]/"inputs.tar.gz")[f"inputs/{group}/{sid}.npz"]


def saved_map(which, method, group, sid):
    name = "prediction.npz" if method == "fit" else "map.npz"
    with np.load(io.BytesIO(_members(SETS[which]/"maps.tar.gz")[f"maps/{method}/{group}/{sid}/{name}"]), allow_pickle=False) as z:
        return z["relative_permittivity"].astype(float)


def saved_record(which, method, group, sid):
    import json
    name = "result.json" if method == "fit" else "record.json"
    return json.loads(_members(SETS[which]/"records.tar.gz")[f"maps/{method}/{group}/{sid}/{name}"])


@functools.lru_cache(None)
def scenes(which):
    """scene id -> the drawn discs of a geometry."""
    return {SC.scene_id(s["geometry"]): s for s in SC.read_json(SETS[which]/"truth_scoring_only/scenes.json")["scenes"]}


def discs(which, group, sid):
    """The true discs of a row, strongest first (contrast times area, as activity 39 ordered them): (centre, radius, permittivity)."""
    scene, shift = scenes(which)[sid], GROUPS[group][0]
    found = [(np.array(c, float), float(r), float(e)+shift) for c, r, e in zip(scene["centres_m"], scene["radii_m"], scene["relative_permittivity"])]
    return sorted(found, key=lambda d: -(d[2]-1.)*d[1]**2)


@functools.lru_cache(None)
def truth(which, group, sid):
    return SC.truth_map(scenes(which)[sid], GROUPS[group][0], SC.acquisition())


def every_row(which, groups=None):
    return [(g, s) for g in (groups or GROUPS) for s in sorted(scenes(which))]


@functools.lru_cache(None)
def scored(which):
    """(method, group, scene) -> the saved scores of the main rows of a set."""
    with (SETS[which]/"scores/per_row.csv").open() as handle:
        return {(r["method"], r["group"], r["scene"]): r for r in csv.DictReader(handle) if r["variant"] == "main"}


def observation(which, group, sid):
    """The row as the fit reads it: the observation, the box, the background, the grid axes and the material bound."""
    from experiments.reconstruct_single_view.run import read_observation
    with np.load(io.BytesIO(input_bytes(which, group, sid)), allow_pickle=False) as archive:
        _, obs, bounds, background, x, y = read_observation(archive)
        material_bounds = tuple(float(v) for v in archive["dataset_relative_permittivity_range"])
    return obs, np.asarray(bounds, float), float(background), x, y, material_bounds


def fitting_rows(obs):
    """The 24 receivers a body is fitted on and the 8 held out, as the committed fit splits them."""
    from bem_inverse import single_view as SV
    acq, receivers, data = SV._native_data(obs)
    index = np.arange(len(data))
    return SV._subset(obs, acq, receivers, data, index[index % 4 != 3]), SV._subset(obs, acq, receivers, data, index[index % 4 == 3])


def birth_grid(obs, bounds):
    """The 49 x 49 sites, the wavelength and the birth radius of the committed fit."""
    wavelength = 2*np.pi/float(obs.wavenumber)
    radius = min(wavelength/5, min(bounds[1]-bounds[0])/10)
    grid = np.stack(np.meshgrid(*[np.linspace(low, high, 49) for low, high in zip(*bounds)]), axis=-1).reshape(-1, 2)
    return grid, wavelength, radius
