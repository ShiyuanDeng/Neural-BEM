"""The scene of the space-time Fourier shape experiments: materials, bodies, sensing settings, noise.

Source: docs/iterations/assess_space_time_fourier_shapes/source_experiment_instructions.md, sections
0.2 to 0.5. This is not the TG-002 ring: the settings need a line of antennas above the body (an
exception to the TG-002 rule for this investigation, by the user's instructions).

Units. Every length is in units of the body's mean radius a = 0.30 m, so the wavenumbers below are
k_e a. The solver only needs lengths and wavenumbers in one unit.

Truth. A body is star-shaped about a centre: z(phi) = centre + r(phi) exp(i phi), with r a short
cosine series in the polar angle phi. Such a curve is an exact finite Fourier curve in phi (r's
harmonic n feeds modes 1+n and 1-n), so ``body_1`` and ``body_2`` return exact coefficients, not a fit.

Readings of the prose that the toy ``scenes.py`` must confirm (it is not on this machine yet):
transmitters sit at the stated positions and each receiver 0.3 a further along +x; the 12 positions of
setting B and the 8 antennas of setting A are equally spaced from -5.5 a to +5.5 a, ends included; a
pass of B runs left to right and the next one back; the fixed pair of D has its transmitter at x = 0.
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
NOISE_DRAWS = 6
NOISE_ENTROPY = 20261221                                      # fixed before any run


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

    def acquisition(self):
        """Antennas in the body's own frame, where the solver works (a rigid move changes no field)."""
        def own(points):
            z = (points[:, 0]+1j*points[:, 1]-self.offset)*np.exp(-1j*self.angle)
            return np.column_stack((z.real, z.imag))
        return PointSourceAcquisition(own(self.sources), own(self.receivers), paired=self.paired)

    @property
    def traces(self):
        return len(self.sources) if self.paired else len(self.sources)*len(self.receivers)


@dataclass(frozen=True)
class Setting:
    name: str
    key: int                       # fixed number of the setting in the noise seeds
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
    return Setting('A', 0, body_1, tuple(Frame(f, t, sources, receivers, False) for f, t in enumerate(_times(24))), 0.9)


def setting_b(positions=12, passes=4):
    """48 frames; one pair, 12 positions, 4 passes back and forth, one trace per frame."""
    x = np.linspace(-LINE_HALF_WIDTH, LINE_HALF_WIDTH, positions)
    frames = []
    for f, t in enumerate(_times(positions*passes)):
        scan, step = divmod(f, positions)
        frames.append(Frame(f, t, *_on_line(x[step] if scan % 2 == 0 else x[positions-1-step]), True))
    return Setting('B', 1, body_1, tuple(frames), 0.9)


def setting_c(turns):
    """40 frames; 3 fixed pairs; body 2 passes from x = -6 a to +6 a and turns ``turns`` times. Pose given."""
    sources, receivers = _on_line([-0.8, 0.0, 0.8])
    frames = tuple(Frame(f, t, sources, receivers, True, offset=complex(-6+12*t, 0), angle=2*np.pi*turns*t)
                   for f, t in enumerate(_times(40)))
    return Setting(f'C_turns{turns:g}', 2+int(turns), body_2, frames, 1.0)


def setting_d():
    """24 frames; one fixed pair straight above the body; nothing moves (the control)."""
    sources, receivers = _on_line(0.0)
    return Setting('D', 9, body_1, tuple(Frame(f, t, sources, receivers, True) for f, t in enumerate(_times(24))), 0.9)


def pass_of(frame, positions=12):
    """Scan pass of a setting-B frame."""
    return frame.index//positions


def noise_sigma(clean, fraction):
    """Noise level of each frequency: ``fraction`` of the rms scattered field over all frames and traces.

    ``clean`` has axes (frame, frequency, trace). The level is the rms size of the complex noise, so
    its real and imaginary parts each have standard deviation sigma/sqrt(2).
    """
    return fraction*np.sqrt(np.mean(np.abs(clean)**2, axis=(0, 2)))


def noise_draw(shape, setting, fraction, draw):
    """Unit complex Gaussian noise (mean square 1) for one setting, noise level and draw."""
    key = (setting.key, int(round(1e4*fraction)), int(draw))
    rng = np.random.default_rng(np.random.SeedSequence(NOISE_ENTROPY, spawn_key=key))
    return (rng.standard_normal(shape)+1j*rng.standard_normal(shape))/np.sqrt(2)


def noisy(clean, setting, fraction, draw):
    """Noisy data and the per-frequency noise level."""
    sigma = noise_sigma(clean, fraction)
    return clean+sigma[None, :, None]*noise_draw(clean.shape, setting, fraction, draw), sigma
