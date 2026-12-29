"""The ring scene: one body in a uniform background, one transmitter and one receiver free on a circle.

Owner: investigator-pairs. Brief: docs/iterations/choose_measurements_actively/brief_next_sensor_pair.md.

Lengths are metres and a point is z = x + i y. The ring has its centre at 0 and radius 0.30 m (TG-002's ring).
The original tables use a grid of ``ANGLES`` angles. A table pair is (i, j): transmitter at angle i, receiver at angle j, i < j.
The old tables select each reciprocal field once and exclude i = j. Independent exposures can repeat a field.
For scattered readings at arbitrary angles, including the same site, use ``AnglePairs`` in degrees instead.

A shape and a fitted state are E2's ``State`` (outline coefficients c_-K..c_K and the permittivity). A fit works in
the 10 numbers q of family C of quantify_shape_uncertainty: x0, y0, r, Re/Im c_-1, Re/Im c_-2, Re/Im c_2, log permittivity.

The original random truths use E2's distribution (band-2 outlines, mean radius 0.02 to 0.04 m), with the centre
drawn in a disc of ``CENTRE_RADIUS`` around the ring's centre. Fits and candidates have no upper contrast limit.
Family C holds every band-2 outline, so the truth lies in the fit's family. Family A (no c_2) does not hold it: cutting
c_2 from the truth of seed 0 leaves an area error of 0.15 and moves the table by 2 noise sizes (26 December 2026).

Tables have the axes (frequency, i, j) and are complex scattered fields. Data of a pair list have the axes
(frequency, pair), as E2's ``Case.data``.
"""
import os

import numpy as np
import shapely

from experiments.quantify_shape_uncertainty import family as F
from experiments.tell_missed_from_ambiguous import line_scene as L

State = L.State
FAMILY = F.C
NUMBERS = F.size(FAMILY)                                  # 10
BACKGROUND_PERMITTIVITY = L.BACKGROUND_PERMITTIVITY       # 4
FREQUENCIES_HZ = L.FREQUENCIES_HZ                         # 0.4 to 1.2 GHz, five
RING_RADIUS = 0.30
ANGLES = 72                                               # 5 degree grid
LENGTH = 0.05                                             # the solver's length unit in metres, as TG-002

# The setting of a whole process, from NEXT_PAIR_SETTING. 'as now' is the job's. Another one is a separate case with
# its own clean tables, runs and fixed layout; it is never pooled with 'as now'.
SETTINGS = {'as now': 0.10, 'further out': 0.17}          # truth centres: uniform in a disc of this radius
SETTING = os.environ.get('NEXT_PAIR_SETTING', 'as now')
SETTING_TAG = SETTING.replace(' ', '_')
CENTRE_RADIUS = SETTINGS[SETTING]                         # starts and the start grid use the same disc
RADIUS = L.RADIUS                                         # mean radius 0.02 to 0.04 m, E2's
PERMITTIVITY = (5.0, 15.0)                                # truth: 1.25 to 3.75 times the background
MIN_PERMITTIVITY = 4.2                                   # minimum contrast 1.05
START_PERMITTIVITY = (MIN_PERMITTIVITY, 16.0)             # random starts and prior scale only
REACH = 0.22                                              # no outline point farther from the ring's centre
CHECK_POINTS = L.CHECK_POINTS

# Blocks of seeds. A confirmation block is opened once, with the rule frozen and committed first.
DEVELOPMENT, CONFIRMATION_1, CONFIRMATION_2 = range(0, 1000), range(1000, 2000), range(2000, 3000)


def angle(index):
    return 2*np.pi*np.asarray(index)/ANGLES


def positions(index=None):
    """Antenna positions (n, 2) in metres at the angle indices; all of them by default."""
    t = angle(np.arange(ANGLES) if index is None else index)
    return RING_RADIUS*np.column_stack((np.cos(t), np.sin(t)))


def canonical_degrees(pairs):
    """Unordered pairs in degrees, wrapped round the ring. Equal angles are a single scattered reading."""
    degrees = np.asarray(pairs, float)
    if degrees.ndim != 2 or degrees.shape[1] != 2 or not len(degrees) or not np.isfinite(degrees).all():
        raise ValueError('Expected a nonempty array of finite Tx and Rx angles in degrees, shape (n, 2).')
    return np.sort(degrees % 360., axis=1)


class AnglePairs:
    """Measured pairs at real angles, distinct from integer indices into the old tables."""

    def __init__(self, degrees, *, repeated=False):
        # The default guards unique design lists. Independent exposures retain
        # every row, even when the canonical clean field is the same.
        self.degrees = canonical_degrees(degrees)
        if not repeated and len(np.unique(self.degrees, axis=0)) != len(self.degrees):
            raise ValueError('List each pair once or request repeated exposures.')
        self.degrees.setflags(write=False)

    def positions(self):
        """Complex Tx and Rx coordinates in metres, one row per pair."""
        return RING_RADIUS*np.exp(1j*np.deg2rad(self.degrees))


def all_pairs(step=1):
    """Every pair (i, j), i < j, of the angles 0, step, 2 step, ...: an int array (n, 2)."""
    own = np.arange(0, ANGLES, step)
    i, j = np.meshgrid(own, own, indexing='ij')
    return np.column_stack((i[i < j], j[i < j]))


def check_pairs(pairs):
    pairs = np.asarray(pairs, int).reshape(-1, 2)
    if not ((0 <= pairs).all() and (pairs < ANGLES).all() and (pairs[:, 0] < pairs[:, 1]).all()):
        raise ValueError(f'A pair is (i, j) with 0 <= i < j < {ANGLES}.')
    if len({tuple(p) for p in pairs.tolist()}) != len(pairs):
        raise ValueError('A pair is measured once.')
    return pairs


def separation(pairs):
    """The angle between transmitter and receiver in grid steps, 1 to ANGLES/2."""
    d = np.abs(np.diff(np.asarray(pairs).reshape(-1, 2), axis=1))[:, 0]
    return np.minimum(d, ANGLES-d)


def rows(values):
    """Real rows of complex values: real parts, then imaginary parts, each flattened in the values' own order."""
    values = np.asarray(values)
    return np.concatenate((values.real.ravel(), values.imag.ravel()))


def wavenumber(frequency_hz):
    return L.wavenumber(frequency_hz)


def state(q):
    return F.state(q, FAMILY)


def numbers(stored):
    """q of the family outline cut from a stored state (the orders outside the family are left out)."""
    return F.cut(stored, FAMILY)


def outline_problem(now):
    """Why an outline is not allowed on the ring, or None."""
    if not np.isfinite(now.coefficients).all():
        return 'not finite'
    z = now.points(CHECK_POINTS)
    if now.area <= 0:
        return 'not anticlockwise'
    if not shapely.is_valid(shapely.Polygon(np.column_stack((z.real, z.imag)))):
        return 'crosses itself'
    if np.abs(z).max() > REACH:
        return 'too near the ring'
    return None


def state_problem(now):
    """Why a state is not valid, or None: the outline test, then the permittivity range."""
    reason = outline_problem(now)
    if reason is None and (not np.isfinite(now.permittivity) or now.permittivity < MIN_PERMITTIVITY):
        return 'permittivity out of range'
    return reason


def problem(q):
    """Why q is not allowed, or None: r must be positive, then ``state_problem``."""
    if not q[2] > 0:
        return 'radius not positive'
    with np.errstate(over='ignore'):  # state_problem rejects a nonfinite permittivity
        now = state(q)
    return state_problem(now)


def draw_truth(seed):
    """The truth of one seed: E2's shape draw, centre uniform in the disc, permittivity uniform in its range."""
    generator = np.random.default_rng([20261226, 1, seed])
    for _ in range(10000):
        centre = CENTRE_RADIUS*np.sqrt(generator.uniform())*np.exp(2j*np.pi*generator.uniform())
        radius, permittivity = generator.uniform(*RADIUS), generator.uniform(*PERMITTIVITY)
        size = radius*np.sqrt(generator.uniform(size=3))*(L.ELLIPSE_FRACTION, L.SECOND_FRACTION, L.SECOND_FRACTION)
        c = size*np.exp(2j*np.pi*generator.uniform(size=3))
        now = State([c[1], c[0], centre, radius, c[2]], permittivity)
        if outline_problem(now) is None:
            return now
    raise RuntimeError('No allowed truth in 10000 draws.')


def draw_starts(seed, count):
    """Random starts q, (count, 10): circles with the centre in the truth's disc, E2's radius range, permittivity
    log-uniform over START_PERMITTIVITY. They read the seed only, never the truth."""
    generator = np.random.default_rng([20261226, 3, seed])
    centre = CENTRE_RADIUS*np.sqrt(generator.uniform(size=count))*np.exp(2j*np.pi*generator.uniform(size=count))
    q = np.zeros((count, NUMBERS))
    q[:, 0], q[:, 1], q[:, 2] = centre.real, centre.imag, generator.uniform(*RADIUS, size=count)
    q[:, -1] = generator.uniform(*np.log(START_PERMITTIVITY), size=count)
    return q


def grid_starts(spacing=0.015, radius=0.03, permittivities=(6., 11.)):
    """A dense, fixed bank of starts for data with separate minima (one high frequency): circles of one radius with the
    centre on a square grid of that spacing inside the truth's disc, once for each permittivity. It reads nothing."""
    steps = np.arange(-CENTRE_RADIUS, CENTRE_RADIUS+spacing/2, spacing)
    x, y = (g.ravel() for g in np.meshgrid(steps, steps))
    inside = np.hypot(x, y) <= CENTRE_RADIUS
    q = np.zeros((inside.sum()*len(permittivities), NUMBERS))
    q[:, 0], q[:, 1], q[:, 2] = np.tile(x[inside], len(permittivities)), np.tile(y[inside], len(permittivities)), radius
    q[:, -1] = np.repeat(np.log(permittivities), inside.sum())
    return q
