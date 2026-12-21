"""The scene of the space-time Fourier shape experiments: materials, bodies and sensing settings.

Source: docs/iterations/assess_space_time_fourier_shapes/source_experiment_instructions.md, sections
0.2 to 0.5. This is not the TG-002 ring: the settings need a line of antennas above the body (an
exception to the TG-002 rule for this investigation, by the user's instructions).

Units. Every length is in units of the body's mean radius a = 0.30 m, so the wavenumbers below are
k_e a. The solver only needs lengths and wavenumbers in one unit.

Truth. A body is star-shaped about a centre: z(phi) = centre + r(phi) exp(i phi), with r a short
cosine series in the polar angle phi. Such a curve is an exact finite Fourier curve in phi (r's
harmonic n feeds modes 1+n and 1-n), so ``body_1`` and ``body_2`` return exact coefficients, not a fit.

Antennas. The positions and the pass order are those of the toy ``scenes.py`` (``frames_A`` to
``frames_D``): equally spaced from -5.5 a to +5.5 a, ends included; a pass of B runs left to right and
the next one back; the pair of D is straight above the origin. The toy is a far-field stand-in with the
transmitter and receiver in one direction. Here each transmitter sits at the toy's position and its
receiver 0.3 a further along +x, as the instructions say for the solver.

Noise is not here: it follows the toy's ``Problem`` class, ported in ``methods.py``.
"""
from dataclasses import dataclass

import numpy as np

from bem_inverse import FourierCurve, PointSourceAcquisition

A_METRES = 0.30
BACKGROUND_PERMITTIVITY, BODY_PERMITTIVITY = 6.0, 1.0
CONTRAST = BODY_PERMITTIVITY/BACKGROUND_PERMITTIVITY          # k_i^2/k_e^2: an air-filled body
WAVENUMBERS = (1.5, 3.0, 4.5)                                 # k_e a
LIGHT_SPEED = 299792458.0
LINE_HEIGHT, LINE_HALF_WIDTH, RECEIVER_OFFSET = 3.2, 5.5, 0.3


def frequency_hz(wavenumber):
    """Frequency of k_e a in the background (97.4, 194.8 and 292.2 MHz)."""
    return wavenumber/A_METRES*LIGHT_SPEED/(2*np.pi*np.sqrt(BACKGROUND_PERMITTIVITY))


def star_curve(centre, mean_radius, harmonics):
    """Exact Fourier curve of centre + r(phi) exp(i phi), r = mean_radius + sum A cos(n phi + beta).

    ``harmonics`` lists (n, A, beta). The band is 1 + the largest n.
    """
    band = 1+max(n for n, _, _ in harmonics)
    c = np.zeros(2*band+1, complex)
    c[band], c[band+1] = centre, mean_radius
    for n, amplitude, phase in harmonics:
        c[band+1+n] += amplitude/2*np.exp(1j*phase)
        c[band+1-n] += amplitude/2*np.exp(-1j*phase)
    return FourierCurve(c)


def body_1(t):
    """Grows, changes shape and drifts (settings A, B and D)."""
    return star_curve(complex(-0.3+0.15*t, -0.1+0.25*t), 0.75+0.35*t,
                      [(2, 0.10+0.20*t, -0.4), (3, 0.12*np.sin(np.pi*t), 1.0)])


def body_2(t):
    """Pulses twice in the window, in its own frame, centred on the origin (setting C)."""
    return star_curve(0j, 1.0, [(2, 0.22, 0.0), (3, 0.15*np.cos(4*np.pi*t), 0.5),
                                (2, 0.10*np.sin(4*np.pi*t), 1.2), (4, 0.08*t, 0.0)])


@dataclass(frozen=True)
class Frame:
    """What one frame records. A given pose places the body: lab point = offset + exp(i angle) body point."""
    index: int
    time: float
    sources: np.ndarray            # (n, 2) transmitters in the lab
    receivers: np.ndarray          # (n, 2) receivers in the lab
    paired: bool                   # True: transmitter i with receiver i only; False: every one with every one
    offset: complex = 0j
    angle: float = 0.0

    @property
    def signature(self):
        """Identifies the antennas as the body sees them: frames with one signature record the same thing."""
        acquisition = self.acquisition()
        return acquisition.sources.tobytes()+acquisition.receivers.tobytes()+bytes([self.paired])

    def acquisition(self):
        """Antennas in the body's own frame, where the solver works (a rigid move changes no field)."""
        def own(points):
            z = (points[:, 0]+1j*points[:, 1]-self.offset)*np.exp(-1j*self.angle)
            return np.column_stack((z.real, z.imag))
        return PointSourceAcquisition(own(self.sources), own(self.receivers), paired=self.paired)

    @property
    def traces(self):
        return len(self.sources) if self.paired else len(self.sources)*len(self.receivers)

    @property
    def t(self):
        """The toy's name for the frame's time."""
        return self.time


@dataclass(frozen=True)
class Setting:
    name: str
    body: object                   # t -> exact FourierCurve in the body's own frame
    frames: tuple
    start_radius: float            # the start circle, at the origin of the body's own frame

    def truth(self, frame):
        return self.body(frame.time)

    def start(self):
        return FourierCurve.circle(self.start_radius)


def _on_line(x):
    x = np.atleast_1d(np.asarray(x, float))
    return (np.column_stack((x, np.full(len(x), LINE_HEIGHT))),
            np.column_stack((x+RECEIVER_OFFSET, np.full(len(x), LINE_HEIGHT))))


def _times(count):
    return (np.arange(count)+0.5)/count


def setting_a():
    """24 frames; 8 fixed antennas on the line, every transmitter with every receiver."""
    sources, receivers = _on_line(np.linspace(-LINE_HALF_WIDTH, LINE_HALF_WIDTH, 8))
    return Setting('A', body_1, tuple(Frame(f, t, sources, receivers, False) for f, t in enumerate(_times(24))), 0.9)


def setting_b(positions=12, passes=4):
    """48 frames; one pair, 12 positions, 4 passes back and forth, one trace per frame."""
    x = np.linspace(-LINE_HALF_WIDTH, LINE_HALF_WIDTH, positions)
    frames = []
    for f, t in enumerate(_times(positions*passes)):
        scan, step = divmod(f, positions)
        frames.append(Frame(f, t, *_on_line(x[step] if scan % 2 == 0 else x[positions-1-step]), True))
    return Setting('B', body_1, tuple(frames), 0.9)


def setting_c(turns):
    """40 frames; 3 fixed pairs; body 2 passes from x = -6 a to +6 a and turns ``turns`` times. Pose given."""
    sources, receivers = _on_line([-0.8, 0.0, 0.8])
    frames = tuple(Frame(f, t, sources, receivers, True, offset=complex(-6+12*t, 0), angle=2*np.pi*turns*t)
                   for f, t in enumerate(_times(40)))
    return Setting(f'C_turns{turns:g}', body_2, frames, 1.0)


def setting_d():
    """24 frames; one fixed pair straight above the body; nothing moves (the control)."""
    sources, receivers = _on_line(0.0)
    return Setting('D', body_1, tuple(Frame(f, t, sources, receivers, True) for f, t in enumerate(_times(24))), 0.9)


SETTINGS = {'A': setting_a, 'B': setting_b, 'C_turns0': lambda: setting_c(0), 'C_turns1': lambda: setting_c(1),
            'D': setting_d}


def pass_of(frame, positions=12):
    """Scan pass of a setting-B frame."""
    return frame.index//positions
