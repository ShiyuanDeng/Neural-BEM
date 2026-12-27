"""Shared projection and sole eligible fixed-A refit."""
import math

import numpy as np

from experiments.quantify_shape_uncertainty import family
from experiments.tell_missed_from_ambiguous import line_scene
from experiments.test_one_refit_after_a_failed_search import arms as prior

ARMS = ('default', 'hybrid', 'material_fallback')
FALLBACK_PERMITTIVITY = 8.0


def project(endpoint):
    state = line_scene.State.from_record(endpoint['state'])
    q, gap = family.nearest(state, family.A)
    permittivity = float(np.exp(q[-1]))
    lower, upper = line_scene.FIT_PERMITTIVITY
    trigger = permittivity < lower or permittivity > upper
    projected = dict(q=q.tolist(), gap_m=gap, permittivity=permittivity,
                     material_trigger=trigger, decision='projection ready')
    if trigger:
        projected.update(decision='invalid A start', problem=family.problem(q, family.A))
    return projected


def next_fit(default, projection):
    """Return the only refit phase, if the shared phases left CPU time."""
    remaining = prior.CAP - default['cpu_seconds'] - projection['cpu_seconds']
    if projection['status'] != 'done' or remaining <= 0:
        return None, remaining
    name = 'fallback' if projection['value']['material_trigger'] else 'rescue'
    return name, remaining


def fit_projected(case, projection, name):
    q = list(projection['q'])
    if name == 'fallback':
        q[-1] = math.log(FALLBACK_PERMITTIVITY)
    return prior.family_fit(case, q)
