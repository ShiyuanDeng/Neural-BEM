"""Finite changes of a body: cut, extend and open, for the rule of plan 02.

After ``em_sensing/inversion/shapes.py`` of the FDTD repository (its clip, its piecewise affine stretch and
its opening), scaled to the body and with one size each. Two things are not from there: a changed outline
goes back to Fourier coefficients at the band of the fit's end state, by resampling at equal arc length; and
the permittivity moves so that area times contrast stays the same, clipped to the valid range.

- Cut: the cap of depth 0.4 of the body's extent is removed at its far end in one of four directions.
- Extend: that far end moves outward by 0.4 of the extent. The push falls linearly to nothing at 0.48 of the
  extent behind the end (the FDTD code's limit), so the rest of the body stays.
- Open: erode, then dilate, by 0.3 of the mean radius; the largest part is kept.

A change is judged as stored, because that outline is what a refit starts from. It is skipped if it moves
less than 1% of the area (symmetric difference), leaves less than half of it, or is not valid.
"""
from dataclasses import dataclass

import numpy as np
import shapely

from . import line_scene as S

DEPTH, REACH, OPENING = 0.4, 0.48, 0.3
SMALLEST_MOVE, SMALLEST_LEFT = 0.01, 0.5
DIRECTIONS = dict(right=(1., 0.), left=(-1., 0.), deeper=(0., 1.), nearer=(0., -1.))    # x along the line, y the depth
SAMPLES = 512


@dataclass(frozen=True, eq=False)
class Change:
    kind: str                    # cut, extend or open
    direction: object            # a name of DIRECTIONS; None for open
    skipped: object              # None, or why the change is not used
    state: object = None         # the changed state as stored; None if there is no single outline
    moved: float = float('nan')  # symmetric difference over the old area
    area_ratio: float = float('nan')

    def record(self):
        return dict(kind=self.kind, direction=self.direction, skipped=self.skipped, moved=self.moved,
                    area_ratio=self.area_ratio, state=None if self.state is None else self.state.record())


def polygon(state):
    z = state.points(SAMPLES)
    return shapely.Polygon(np.column_stack((z.real, z.imag)))


def cut(points, direction):
    """The body without the cap of depth 0.4 of its extent; it may fall into several parts."""
    along = points@direction
    line, across = along.max()-DEPTH*np.ptp(along), np.array([-direction[1], direction[0]])
    size = 10*np.ptp(points, axis=0).max()
    edge = line*direction+(points@across).mean()*across
    keep = shapely.Polygon([edge-size*across, edge+size*across, edge+size*(across-direction), edge-size*(across+direction)])
    return shapely.Polygon(points).intersection(keep)


def extend(points, direction):
    along = points@direction
    extent = np.ptp(along)
    push = np.maximum(0, 1-(along.max()-along)/(REACH*extent))*DEPTH*extent
    return shapely.Polygon(points+push[:, None]*direction)


def opened(points, mean_radius):
    eroded = shapely.Polygon(points).buffer(-OPENING*mean_radius, quad_segs=32)
    if eroded.geom_type == 'MultiPolygon':
        eroded = max(eroded.geoms, key=lambda part: part.area)
    return eroded.buffer(OPENING*mean_radius, quad_segs=32)


def to_coefficients(outline, band):
    """Fourier coefficients c_-band..c_band of an outline sampled at equal arc length, anticlockwise."""
    ring = np.asarray(outline.exterior.coords)@[1, 1j]
    if not outline.exterior.is_ccw:
        ring = ring[::-1]
    length = np.r_[0, np.cumsum(np.abs(np.diff(ring)))]
    at = length[-1]*np.arange(SAMPLES)/SAMPLES
    z = np.interp(at, length, ring.real)+1j*np.interp(at, length, ring.imag)
    return (np.fft.fft(z)/SAMPLES)[np.arange(-band, band+1)]


def same_strength(permittivity, area_ratio):
    """The permittivity at which area times contrast is unchanged, clipped to the valid range."""
    background = S.BACKGROUND_PERMITTIVITY
    return float(np.clip(background+(permittivity-background)/area_ratio, *S.FIT_PERMITTIVITY))


def judge(kind, direction, outline, state, before):
    if outline.is_empty or outline.geom_type != 'Polygon':
        return Change(kind, direction, 'nothing left' if outline.is_empty else 'falls into parts')
    if not outline.is_valid:
        return Change(kind, direction, 'crosses itself')
    coefficients = to_coefficients(outline, len(state.coefficients)//2)
    ratio = S.State(coefficients, state.permittivity).area/state.area
    if not ratio > 0:
        return Change(kind, direction, 'not anticlockwise')
    changed = S.State(coefficients, same_strength(state.permittivity, ratio))
    problem = S.state_problem(changed)
    if problem:
        return Change(kind, direction, problem, changed, area_ratio=ratio)
    moved = polygon(changed).symmetric_difference(before).area/before.area
    skipped = ('moves less than 1% of the area' if moved < SMALLEST_MOVE else
               'leaves less than half of the area' if ratio < SMALLEST_LEFT else None)
    return Change(kind, direction, skipped, changed, moved, ratio)


def finite_changes(state):
    """The nine changes of a valid state, each with its skip reason."""
    if not S.valid(state):
        raise ValueError('Finite changes start from a valid state.')
    before = polygon(state)
    points = shapely.get_coordinates(before)[:-1]
    changes = [judge(kind, name, function(points, np.array(direction)), state, before)
               for kind, function in (('cut', cut), ('extend', extend)) for name, direction in DIRECTIONS.items()]
    return changes+[judge('open', None, opened(points, np.sqrt(before.area/np.pi)), state, before)]
