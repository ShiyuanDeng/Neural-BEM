"""The simulated line-array scene of E2: antennas, bodies, traces and the seeded truth distribution.

Source: docs/iterations/choose_measurements_actively/source_experiment_instructions.md (E2) and
brief_builder_opus.md. Outside TG-002 by the user's written instructions.

Lengths are metres and a point is z = x + i y, with y the depth below the antenna line (y = 0).
Free space: background permittivity 4, one body with one permittivity. The object numbers q are a
``State``: the band-2 Fourier coefficients c_-2..c_2 of the outline and the permittivity.
"""
from dataclasses import dataclass

import numpy as np
import shapely

LIGHT_SPEED = 299792458.0
BACKGROUND_PERMITTIVITY = 4.0
FREQUENCIES_HZ = (0.4e9, 0.6e9, 0.8e9, 1.0e9, 1.2e9)
BAND = 2                                                  # shape modes: c_-2..c_2

# 21 transmitters on the line, and 20 receivers at the midpoints between them.
TRANSMITTER_X = np.linspace(-0.30, 0.30, 21)
RECEIVER_X = (TRANSMITTER_X[:-1]+TRANSMITTER_X[1:])/2

# A trace is (transmitter index, receiver index), at all five frequencies. In every layout the
# receiver sits 0.045 m from its transmitter, towards the middle, and the layout is its own mirror image.
LAYOUTS = {
    'few': ((8, 9), (12, 10)),
    'middle': ((3, 4), (9, 10), (11, 9), (17, 15)),       # four traces of 'many'
    'many': ((0, 1), (3, 4), (6, 7), (9, 10), (11, 9), (14, 12), (17, 15), (20, 18)),
}

# Ranges shared by the truth distribution and the random starts.
CENTRE_X, CENTRE_Y, RADIUS, PERMITTIVITY = (-0.10, 0.10), (0.08, 0.16), (0.02, 0.04), (5.0, 16.0)
# Truth shapes only: c_-1 is drawn uniformly in a disc of radius 0.35 of the mean radius (an ellipse
# with axis ratio down to 0.48), c_-2 and c_2 in discs of radius 0.15 of it.
ELLIPSE_FRACTION, SECOND_FRACTION = 0.35, 0.15
MINIMUM_DEPTH = 0.02                                      # no outline comes nearer to the line
FIT_PERMITTIVITY = (4.2, 60.0)                            # an end state outside this is not valid
CHECK_POINTS = 512                                        # self-crossing test (the rules ask for 256 or more)


@dataclass(frozen=True, eq=False)
class State:
    """The object numbers q: outline coefficients c_-K..c_K in metres, and the permittivity."""
    coefficients: np.ndarray
    permittivity: float

    def __post_init__(self):
        c = np.array(self.coefficients, complex)
        c.setflags(write=False)
        object.__setattr__(self, 'coefficients', c)
        object.__setattr__(self, 'permittivity', float(self.permittivity))

    @classmethod
    def circle(cls, centre, radius, permittivity):
        return cls([0, 0, centre, radius, 0], permittivity)

    @property
    def area(self):
        """Signed area in square metres, exact from the coefficients."""
        band = len(self.coefficients)//2
        return float(np.pi*np.sum(np.arange(-band, band+1)*np.abs(self.coefficients)**2))

    def points(self, count=CHECK_POINTS):
        band = len(self.coefficients)//2
        t = 2*np.pi*np.arange(count)/count
        return np.exp(1j*np.outer(t, np.arange(-band, band+1)))@self.coefficients

    def record(self):
        return dict(real=self.coefficients.real.tolist(), imag=self.coefficients.imag.tolist(),
                    permittivity=self.permittivity)

    @classmethod
    def from_record(cls, record):
        return cls(np.array(record['real'])+1j*np.array(record['imag']), record['permittivity'])


def outline_problem(state):
    """Why an outline is not allowed (crosses itself, wrong way round, too near the line), or None."""
    if not np.isfinite(state.coefficients).all():
        return 'not finite'
    z = state.points()
    if state.area <= 0:
        return 'not anticlockwise'
    if not shapely.is_valid(shapely.Polygon(np.column_stack((z.real, z.imag)))):
        return 'crosses itself'
    if z.imag.min() < MINIMUM_DEPTH:
        return 'too near the antenna line'
    return None


def state_problem(state):
    """Why an end state is not valid, or None: the outline test, then the permittivity range."""
    reason = outline_problem(state)
    if reason is None and not FIT_PERMITTIVITY[0] <= state.permittivity <= FIT_PERMITTIVITY[1]:
        return 'permittivity out of range'
    return reason


def valid(state):
    return state_problem(state) is None


def draw_circle(generator):
    """Centre, mean radius and permittivity, each uniform over its range: x, y, radius, permittivity."""
    x, y, radius, permittivity = (generator.uniform(*limits) for limits in (CENTRE_X, CENTRE_Y, RADIUS, PERMITTIVITY))
    return complex(x, y), radius, permittivity


def draw_truth(seed):
    """The truth of one seed, redrawn until its outline is allowed. Returns (state, rejected draws)."""
    generator = np.random.default_rng([20261223, 1, seed])
    for rejected in range(10000):
        centre, radius, permittivity = draw_circle(generator)
        size = radius*np.sqrt(generator.uniform(size=3))*(ELLIPSE_FRACTION, SECOND_FRACTION, SECOND_FRACTION)
        c = size*np.exp(2j*np.pi*generator.uniform(size=3))
        state = State([c[1], c[0], centre, radius, c[2]], permittivity)
        if outline_problem(state) is None:
            return state, rejected
    raise RuntimeError('No allowed truth in 10000 draws.')


def check_traces(traces):
    traces = tuple((int(t), int(r)) for t, r in traces)
    if not traces or not all(0 <= t < len(TRANSMITTER_X) and 0 <= r < len(RECEIVER_X) for t, r in traces):
        raise ValueError('A trace is (transmitter index 0-20, receiver index 0-19).')
    return traces


def antennas(traces):
    """Transmitter and receiver positions of the traces, each (trace, 2), in metres."""
    t, r = np.array(check_traces(traces)).T
    return (np.column_stack((TRANSMITTER_X[t], np.zeros(len(t)))), np.column_stack((RECEIVER_X[r], np.zeros(len(r)))))


def wavenumber(frequency_hz):
    """Background wavenumber in rad/m."""
    return 2*np.pi*frequency_hz*np.sqrt(BACKGROUND_PERMITTIVITY)/LIGHT_SPEED
