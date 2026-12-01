"""Three exact circular models, each containing the one before it: disk, centred_core, offset_core.

Free numbers, in order. Lengths are in mm; the core radius and offsets are fractions of the disk
radius, so the core always lies inside the disk:
    disk          centre x, centre y, radius, permittivity
    centred_core  the disk, plus core radius / disk radius and core permittivity
    offset_core   the centred core, plus core offset x and y / disk radius
Predictions come from the independent series of activities 02 (one rod) and 03 (core in a host),
for unit line sources and time factor exp(-i w t). Bounds, starts and the collapse limit are fixed in
docs/iterations/recover_multiple_interfaces/05_compare_held_out_views/plan_measured_circular_models.md.
No measured or published target value appears here.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from experiments.predict_separated_rods import cylinder_series as rods  # noqa: E402
from experiments.verify_nested_forward import nested_cylinder_series as nested  # noqa: E402

MODELS = ('disk', 'centred_core', 'offset_core')
EXTENDS = dict(disk=None, centred_core='disk', offset_core='centred_core')
_DISK = ('centre_x_mm', 'centre_y_mm', 'radius_mm', 'permittivity')
_CORE = ('core_radius_fraction', 'core_permittivity')
_OFFSET = ('core_offset_x_fraction', 'core_offset_y_fraction')
PARAMETERS = dict(disk=_DISK, centred_core=_DISK+_CORE, offset_core=_DISK+_CORE+_OFFSET)
BOUNDS = dict(centre_x_mm=(-45., 45.), centre_y_mm=(-45., 45.), radius_mm=(8., 55.), permittivity=(1., 6.),
              core_radius_fraction=(.10, .60), core_permittivity=(1., 6.),
              core_offset_x_fraction=(-.20, .20), core_offset_y_fraction=(-.20, .20))
CENTRED_START = dict(centre_x_mm=0., centre_y_mm=0., radius_mm=30., permittivity=2.)
CORE_START_FRACTION = .35
BOUND_MARGIN = .01      # a free number closer than this fraction of its range to a bound fails bounds_ok
COLLAPSE = .01          # a change of the training prediction below this is a collapse

_tables = [0]


def tables_evaluated():
    """Series tables computed so far in this process (one per call of ``predict``)."""
    return _tables[0]


def bounds(model):
    """Lower and upper bounds of the model's free numbers, as two arrays."""
    low, high = zip(*(BOUNDS[name] for name in PARAMETERS[model]))
    return np.array(low), np.array(high)


def vector(model, values):
    """The free numbers of a model, in order, from a {name: value} record."""
    return np.array([values[name] for name in PARAMETERS[model]], float)


def named(model, x):
    return {name: float(value) for name, value in zip(PARAMETERS[model], x)}


def circles(model, x):
    """The circles in metres: centre, radius, permittivity and, with a core, core_centre,
    core_radius, core_permittivity."""
    x = np.asarray(x, float)
    centre, radius = x[:2]*1e-3, x[2]*1e-3
    out = dict(centre=centre, radius=radius, permittivity=x[3])
    if model != 'disk':
        offset = x[6:8] if model == 'offset_core' else np.zeros(2)
        out.update(core_centre=centre+offset*radius, core_radius=x[4]*radius, core_permittivity=x[5])
    return out


def predict(model, x, rows):
    """Scattered field of the model on a row selection: one series table for the selected sources.

    A core made of the host material is allowed: the nested series then returns the plain disk."""
    c = circles(model, x)
    if model == 'disk':
        table = rods.scattered_field([c['centre']], [c['radius']], [c['permittivity']], rows.wavenumber,
                                     rows.sources, rows.receivers)
    else:
        table = nested.scattered_field(c['centre'], c['radius'], c['permittivity'], c['core_centre'],
                                       c['core_radius'], c['core_permittivity'], rows.wavenumber,
                                       rows.sources, rows.receivers)
    _tables[0] += 1
    return table[rows.source_index, rows.receiver_index]


def start_of(model, fitted_simpler=None):
    """The one start of a model: disk from the centre; a core model from the fitted model it extends,
    with a core of the host's material (centred_core) or a zero offset (offset_core)."""
    if model == 'disk':
        return vector('disk', CENTRED_START)
    simpler = np.asarray(fitted_simpler, float)
    if len(simpler) != len(PARAMETERS[EXTENDS[model]]):
        raise ValueError(f'{model} starts from a fitted {EXTENDS[model]}.')
    extra = [CORE_START_FRACTION, simpler[3]] if model == 'centred_core' else [0., 0.]
    return np.concatenate([simpler, extra])


def bound_margins(model, x):
    """Distance of each free number from its nearest bound, as a fraction of its range."""
    low, high = bounds(model)
    x = np.asarray(x, float)
    return np.minimum(x-low, high-x)/(high-low)


def collapse(model, x, rows):
    """How much the prediction on the rows changes, relative to its own norm, when the core is given
    the host material (core_as_host) and when the core is centred (core_centred). None where the
    model has no such part."""
    x = np.asarray(x, float)
    out = dict(core_as_host=None, core_centred=None)
    if model == 'disk':
        return out
    own = predict(model, x, rows)

    def change(other):
        return float(np.linalg.norm(other-own)/np.linalg.norm(own))
    filled = x.copy()
    filled[5] = x[3]
    out['core_as_host'] = change(predict(model, filled, rows))
    if model == 'offset_core':
        out['core_centred'] = change(predict('centred_core', x[:6], rows))
    return out


def effective_family(model, changes):
    """The simplest family the endpoint is indistinguishable from on the training rows."""
    if changes['core_as_host'] is not None and changes['core_as_host'] < COLLAPSE:
        return 'disk'
    if changes['core_centred'] is not None and changes['core_centred'] < COLLAPSE:
        return 'centred_core'
    return model
