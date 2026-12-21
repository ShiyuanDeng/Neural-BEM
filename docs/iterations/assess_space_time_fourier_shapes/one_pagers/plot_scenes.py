"""Scene sketches for E1 (setting B), E4 (setting D) and E2 (setting A), in metres.

Left: the cross-section with its distances. Right: space and time, the body's outline stacked by frame time,
with the antennas that record each frame. The model is two-dimensional: everything is uniform along the
third axis, so the third axis drawn here is time.

Geometry only, from experiments/fit_space_time_shapes/scene.py (instructions, sections 0.2 to 0.4).
No solve and no record is read.

    PYTHONPATH=solvers:. ~/miniconda3/envs/EMNerf/bin/python \
        docs/iterations/assess_space_time_fourier_shapes/one_pagers/plot_scenes.py
"""
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.fit_space_time_shapes import scene as S  # noqa: E402

OUT = Path(__file__).resolve().parent/'img'
A = S.A_METRES
H, W, OFF = S.LINE_HEIGHT*A, S.LINE_HALF_WIDTH*A, S.RECEIVER_OFFSET*A
INK, MUT, SPINE, SURF = '#0b0b0b', '#52514e', '#c9c8c2', '#fcfcfb'
GREEN, ORANGE = '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('ramp', ['#9cc7f2', '#2a78d6', '#123a6b'])
FREQ = [S.frequency_hz(k)/1e6 for k in S.WAVENUMBERS]
LAMBDA = [2*np.pi*A/k for k in S.WAVENUMBERS]

CASES = [
    dict(key='B', exp='E1', noise='5% noise, six noise draws',
         title='E1 · setting B: one antenna pair scans the line in four passes while the body grows'),
    dict(key='D', exp='E4', noise='5% noise, six noise draws',
         title='E4 · setting D, the control: one antenna pair stays fixed above the body'),
    dict(key='A', exp='E2', noise='noise 5, 10, 30, 60 and 100%',
         title='E2 · setting A: eight fixed antennas, every transmitter with every receiver'),
]


def outline(setting, frame, count=400):
    z = frame.offset+np.exp(1j*frame.angle)*setting.truth(frame).values(count)
    return np.append(z, z[0])*A


def centre(t):
    """Body 1's centre (instructions 0.3), in metres."""
    return complex(-0.3+0.15*t, -0.1+0.25*t)*A


def dim(ax, p, q, text, side=(0, 0), ha='center', va='center', color=MUT, size=10.5):
    """A double arrow from p to q with a label at its middle plus ``side``."""
    ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle='<->', color=color, lw=1, shrinkA=0, shrinkB=0))
    m = ((p[0]+q[0])/2+side[0], (p[1]+q[1])/2+side[1])
    ax.text(*m, text, ha=ha, va=va, color=INK, fontsize=size)


def cross_section(ax, case, setting):
    frames = setting.frames
    f0, f1 = frames[0], frames[-1]
    tx = np.unique(np.concatenate([f.sources for f in frames]), axis=0)*A
    rx = np.unique(np.concatenate([f.receivers for f in frames]), axis=0)*A

    if len(tx) > 1:
        ax.plot([-W, W+OFF], [H, H], color=SPINE, lw=1, ls=(0, (4, 3)), zorder=1)
    for i, j in enumerate(np.linspace(0, len(frames)-1, 7).round().astype(int)):
        z = outline(setting, frames[j])
        ax.plot(z.real, z.imag, color=RAMP(i/6), lw=0.8, alpha=0.6, zorder=2)
    z0, z1 = outline(setting, f0), outline(setting, f1)
    ax.fill(z1.real, z1.imag, color='#ecebe8', zorder=1)
    ax.plot(z0.real, z0.imag, color=RAMP(0.0), lw=2.2, zorder=3)
    ax.plot(z1.real, z1.imag, color=RAMP(1.0), lw=2.2, zorder=3)
    c0, c1 = centre(f0.time), centre(f1.time)
    ax.annotate('', xy=(c1.real, c1.imag), xytext=(c0.real, c0.imag),
                arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.2, mutation_scale=10), zorder=4)
    ax.plot([0], [0], marker='+', color=MUT, ms=8, zorder=4)

    ax.plot(tx[:, 0], tx[:, 1], 'v', color=ORANGE, ms=8, zorder=5, label='transmitter')
    ax.plot(rx[:, 0], rx[:, 1], 'o', color=GREEN, ms=4.5, zorder=5, label='receiver')

    # body labels
    r0, r1 = (0.75+0.35*f0.time)*A, (0.75+0.35*f1.time)*A
    ax.annotate(f'first frame (t = {f0.time:.2f})\nmean radius {r0:.2f} m', xy=(z0.real[150], z0.imag[150]),
                xytext=(-1.62, -0.33), color=RAMP(0.15), fontsize=10.5, ha='left', va='center',
                arrowprops=dict(arrowstyle='-', color=RAMP(0.15), lw=0.8))
    ax.annotate(f'last frame (t = {f1.time:.2f})\nmean radius {r1:.2f} m', xy=(z1.real[340], z1.imag[340]),
                xytext=(0.62, -0.33), color=RAMP(1.0), fontsize=10.5, ha='left', va='center',
                arrowprops=dict(arrowstyle='-', color=RAMP(1.0), lw=0.8))
    ax.annotate(f'centre drifts {abs(c1-c0):.2f} m', xy=((c0.real+c1.real)/2, (c0.imag+c1.imag)/2),
                xytext=(-0.62, 0.17), ha='right', va='center', fontsize=9.5, color=INK,
                arrowprops=dict(arrowstyle='-', color=MUT, lw=0.8))

    # distances
    dim(ax, (-1.86, 0), (-1.86, H), f'{H:.2f} m (3.2 a)\nabove the\norigin (+)', side=(0.03, 0), ha='left')
    ax.plot([-1.9, 0], [0, 0], color=SPINE, lw=0.8, ls=':', zorder=0)
    top = z1.imag.argmax()
    gx = z1.real[top]+0.14
    dim(ax, (gx, z1.imag[top]), (gx, H), f'gap {H-z1.imag.max():.2f} m at the last frame\n'
        f'({H-z0.imag.max():.2f} m at the first)', side=(-0.04, -0.02), ha='right')
    ax.plot([z1.real[top], gx+0.03], [z1.imag[top]]*2, color=SPINE, lw=0.8, ls=':')
    if len(tx) > 1:
        dim(ax, (-W, H+0.2), (W, H+0.2), f'{2*W:.2f} m (11 a) from the first to the last transmitter',
            side=(0, 0.075))
        for x in (-W, W):
            ax.plot([x, x], [H+0.04, H+0.24], color=SPINE, lw=0.8)
        dx = tx[1, 0]-tx[0, 0]
        dim(ax, (tx[0, 0], H-0.12), (tx[1, 0], H-0.12), f'{dx:.2f} m', side=(0, -0.07))
    ax.annotate(f'receiver {OFF:.2f} m (0.3 a)\nright of its transmitter', xy=(rx[-1, 0], rx[-1, 1]-0.02),
                xytext=(1.0 if len(tx) > 1 else 0.55, H-0.24), fontsize=9.5, color=INK, ha='left', va='center',
                arrowprops=dict(arrowstyle='-', color=MUT, lw=0.8))

    # wavelengths, to scale
    y = -0.6
    ax.text(-W, y+0.09, 'wavelength in the background, to scale', fontsize=9.5, color=MUT, va='bottom')
    for i, (lam, f) in enumerate(zip(LAMBDA, FREQ)):
        yy = y-0.075*i
        ax.plot([-W, -W+lam], [yy, yy], color=RAMP(0.3+0.35*i), lw=3, solid_capstyle='butt')
        ax.text(-W+lam+0.04, yy, f'{lam:.2f} m at {f:.0f} MHz', fontsize=9.5, color=INK, va='center')

    ax.set_xlim(-1.98, 2.02)
    ax.set_ylim(-0.86, 1.3)
    ax.set_aspect('equal')
    ax.set_xlabel('x (m)', color=MUT)
    ax.set_ylabel('y (m)', color=MUT)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(SPINE)
    ax.tick_params(colors=MUT, labelsize=9.5)
    ax.legend(loc='lower right', bbox_to_anchor=(0.96, 0.0), frameon=False, fontsize=9.5, handletextpad=0.3)


def space_time(ax, case, setting):
    frames = setting.frames
    for i, j in enumerate(np.linspace(0, len(frames)-1, 9).round().astype(int)):
        z = outline(setting, frames[j])
        ax.plot(z.real, z.imag, frames[j].time, color=RAMP(i/8), lw=1.6 if i in (0, 8) else 1.0)
    t = np.array([f.time for f in frames])
    tx = np.array([f.sources[:, 0] for f in frames])*A
    rx = np.array([f.receivers[:, 0] for f in frames])*A
    if case['key'] == 'B':
        ax.plot(tx[:, 0], np.full(len(t), H), t, color=ORANGE, lw=1.2, marker='v', ms=3.5)
        for p in range(4):
            ax.text(-W-0.15, H, (p+0.5)/4, f'pass {p+1}', fontsize=9, color=MUT, ha='right')
    else:
        for x in tx[0]:
            ax.plot([x, x], [H, H], [0, 1], color=ORANGE, lw=1.6)
        for x in rx[0]:
            ax.plot([x, x], [H, H], [0, 1], color=GREEN, lw=1.0)
    ax.plot([-W, W+OFF], [H, H], [0, 0], color=SPINE, lw=1, ls=(0, (4, 3)))
    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-0.5, 1.1)
    ax.set_zlim(0, 1)
    ax.set_box_aspect((3.6, 1.6, 2.4), zoom=0.88)
    ax.view_init(elev=18, azim=-62)
    ax.set_xlabel('x (m)', color=MUT, labelpad=2)
    ax.set_ylabel('y (m)', color=MUT, labelpad=2)
    ax.set_zlabel(f'time t ({len(frames)} frames)', color=MUT, labelpad=2)
    ax.tick_params(colors=MUT, labelsize=8.5, pad=0)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_pane_color((1, 1, 1, 0))
        axis._axinfo['grid']['color'] = '#e4e3de'
    ax.set_yticks([0, 1])
    ax.set_zticks([0, 0.5, 1])


def record_line(case, setting):
    f = setting.frames[0]
    n = f.traces*len(S.WAVENUMBERS)
    if case['key'] == 'B':
        what = 'One frame: the pair at one of 12 positions, 1 trace at 3 frequencies = 3 complex numbers.'
    elif case['key'] == 'D':
        what = 'One frame: the same pair every time, 1 trace at 3 frequencies = 3 complex numbers.'
    else:
        what = f'One frame: 8 transmitters by 8 receivers = {f.traces} traces at 3 frequencies = {n} complex numbers.'
    return what


def draw(case):
    setting = S.SETTINGS[case['key']]()
    fig = plt.figure(figsize=(13.333, 6.9), dpi=200, facecolor=SURF)
    fig.text(0.04, 0.955, case['title'], fontsize=15.5, fontweight='bold', color=INK, va='top')
    fig.text(0.04, 0.905,
             f"{len(setting.frames)} frames over the time window t = 0 to 1 (no physical duration is set); "
             f"{case['noise']}.", fontsize=10.5, color=MUT, va='top')
    fig.text(0.04, 0.874, record_line(case, setting), fontsize=10.5, color=MUT, va='top')
    fig.text(0.04, 0.843,
             'Materials: background relative permittivity 6, lossless and unbounded (no ground surface); '
             'the body is air-filled (permittivity 1). Unit length a = 0.30 m.',
             fontsize=10.5, color=MUT, va='top')
    ax = fig.add_axes([0.065, 0.08, 0.545, 0.72], facecolor=SURF)
    cross_section(ax, case, setting)
    ax.set_title('Cross-section, in metres', loc='left', fontsize=11.5, color=INK, pad=4)
    ax3 = fig.add_axes([0.6, 0.05, 0.38, 0.76], projection='3d')
    ax3.set_facecolor((0, 0, 0, 0))
    space_time(ax3, case, setting)
    fig.text(0.63, 0.78, 'Space and time: outlines stacked by frame time,\nwith the antennas that record each frame',
             fontsize=11.5, color=INK, va='top')
    fig.text(0.04, 0.018,
             'The model is 2-D: a cross-section, uniform along the third axis; the 3-D view uses time as its third '
             'axis. Geometry from experiments/fit_space_time_shapes/scene.py; no solve.', fontsize=9, color=MUT)
    OUT.mkdir(exist_ok=True)
    path = OUT/f"scene_{case['exp']}_{case['key']}.png"
    fig.savefig(path, facecolor=SURF)
    plt.close(fig)
    print(path)


if __name__ == '__main__':
    for case in CASES:
        draw(case)
