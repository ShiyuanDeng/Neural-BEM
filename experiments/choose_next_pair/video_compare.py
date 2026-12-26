"""Side by side on one shape: the pick rule and the fixed layouts, from the three pairs they share to six.

Owner: coordinator. It draws the files of ``video_sample`` (the second with ``--fixed``) and solves nothing.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_compare 1282 --note "..." --work <folder> [--stills 1 5 12]

The fixed layouts are the arm ``layout:free`` of the confirmation run: for each number of pairs its own best set, so pairs
move from one count to the next. The rule keeps its pairs and adds one.
"""
import argparse
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from . import scene as S
from . import video as V
from .figure import AMBER, FIGURES, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE
from .run_round import OUT
from .video import RAMP, clean, curve, ease, plt

INTRO, STEP, END = 3.5, 6.0, 5.0
PLACE, SEND, LEARN = 0.9, 1.1, 1.2
RULE_LINE, FIXED_LINE = '#2a78d6', '#52514e'
COUNTS = (3, 4, 5, 6)


class Arm:
    """One side: for each number of pairs its pairs, guess, map, error and unsure area."""

    def __init__(self, seed, fixed):
        note = json.loads((OUT/'video'/f"{'fixed' if fixed else 'shapes'}_{seed}.json").read_text())
        kept = np.load(OUT/'video'/f"{'fixed' if fixed else 'shapes'}_{seed}.npz")
        self.fixed, self.truth = fixed, S.state(kept['truth'])
        self.layouts = note['layouts'] if fixed else [note['pairs'][:n] for n in COUNTS]
        self.answers, q = (note['answers'], kept['q']) if fixed else (note['answers'][2:], kept['q'][2:])
        axis = np.linspace(-V.HALF, V.HALF, V.CELLS)
        points = np.stack(np.meshgrid(axis, axis), -1).reshape(-1, 2)
        self.maps = np.array([np.mean([V.Story.covers(one, points) for one in step], 0) for step in q]).reshape(-1, V.CELLS, V.CELLS)
        cell = (axis[1]-axis[0])**2
        self.unsure = [float(((m > .05) & (m < .95)).sum()*cell/self.truth.area) for m in self.maps]
        self.error = [a['area_error'] for a in self.answers]


def side(figure, arm, left, at, inside):
    """One arm: ring, close-up and the two numbers. ``at``: index of the step, ``inside``: seconds into it."""
    first = at == 0
    placed, sent = (1., 1.) if first else (ease(inside/PLACE), float(np.clip((inside-PLACE)/SEND, 0, 1)))
    learned = 1. if first else ease((inside-PLACE-SEND)/LEARN)
    old, new = max(at-1, 0), at
    shown = (1-learned)*arm.maps[old]+learned*arm.maps[new]
    guess = S.state((1-learned)*np.array(arm.answers[old]['q'])+learned*np.array(arm.answers[new]['q']))
    before, now = [tuple(p) for p in arm.layouts[old]], [tuple(p) for p in arm.layouts[new]]
    added, gone = [p for p in now if p not in before], [p for p in before if p not in now]

    figure.text(left, .845, 'Fixed layout' if arm.fixed else 'Our rule', fontsize=23, fontweight='bold', color=INK)
    if first:
        says = 'three pairs, the same on both sides'
    elif arm.fixed:
        moved = f'{len(gone)} pairs moved, ' if len(gone) > 1 else '1 pair moved, ' if gone else ''
        says = f'the set planned in advance for {len(now)} pairs' if not gone else f'the set planned for {len(now)} pairs: {moved}{len(added)-len(gone)} added'
    else:
        says = 'keeps its pairs, adds the one it expects to tell most'
    figure.text(left, .815, says, fontsize=14.5, color=MUTED)

    ring = figure.add_axes([left-.008, .372, .24, .4267])
    ring.set_xlim(-33, 33), ring.set_ylim(-33, 33), ring.set_aspect('equal'), clean(ring), ring.patch.set_alpha(0)
    disc = plt.Circle((0, 0), 26.5, color=RAMP(0.), lw=0, zorder=1)
    ring.add_patch(disc)
    extent = [-100*V.HALF, 100*V.HALF]*2
    ring.imshow(shown, extent=extent, origin='lower', cmap=RAMP, vmin=0, vmax=1, zorder=2, interpolation='bilinear', clip_path=disc)
    ring.set_xlim(-33, 33), ring.set_ylim(-33, 33)
    ring.add_patch(plt.Circle((0, 0), V.RING, fill=False, ec=SPINE, lw=1.3, zorder=1))
    spots = 100*S.positions()
    ring.plot(*spots.T, 'o', ms=2.4, color=SPINE, zorder=2)
    ring.plot(*curve(arm.truth), color='white', lw=1.3, ls=(0, (4, 3)), zorder=4)
    ring.plot(*curve(guess), color=AMBER, lw=1.9, zorder=5)
    middle = np.array([arm.truth.coefficients[3].real, arm.truth.coefficients[3].imag])*100
    ring.add_patch(plt.Rectangle(middle-5, 10, 10, fill=False, ec='#9cc7f2', lw=1, alpha=.6, zorder=3))
    for pairs, size, fade, edge in ((gone, .7, 1-placed, SURFACE), ([p for p in now if p not in added], .7, 1, SURFACE), (added, .5+.5*placed, placed, INK)):
        if fade > 0:
            for i, j in pairs:
                ring.plot(*spots[i], 'o', ms=13*size, color=ORANGE, mec=edge, mew=1.6, alpha=fade, zorder=7)
                ring.plot(*spots[j], 's', ms=12*size, color=GREEN, mec=edge, mew=1.6, alpha=fade, zorder=7)
    if added and 0 < sent < 1:                                       # the waves of the new pairs: out to the guess so far, back to the receiver
        aim = 100*np.array(arm.answers[old]['q'][:2])
        for i, j in added:
            a, b = (spots[i], aim) if sent < .5 else (aim, spots[j])
            head = a+(2*sent if sent < .5 else 2*sent-1)*(b-a)
            if sent >= .5:
                ring.plot([spots[i][0], aim[0]], [spots[i][1], aim[1]], color=ORANGE, lw=2.2, alpha=.35, zorder=6)
            ring.plot([a[0], head[0]], [a[1], head[1]], color=ORANGE if sent < .5 else GREEN, lw=2.2, solid_capstyle='round', zorder=6)

    near = figure.add_axes([left+.24, .4, .21, .3733])
    clean(near)
    near.imshow(shown, extent=extent, origin='lower', cmap=RAMP, vmin=0, vmax=1, interpolation='bilinear')
    near.plot(*curve(arm.truth), color='white', lw=2.4, ls=(0, (4, 3)))
    near.plot(*curve(arm.truth), color=INK, lw=2.4, ls=(3.5, (3, 4)), alpha=.75)
    near.plot(*curve(guess), color=AMBER, lw=3.2)
    near.set_xlim(middle[0]-5, middle[0]+5), near.set_ylim(middle[1]-5, middle[1]+5)
    near.plot([middle[0]-4.6, middle[0]-3.6], [middle[1]-4.6]*2, color='white', lw=3)
    near.text(middle[0]-3.4, middle[1]-4.62, '1 cm', color='white', fontsize=12, va='center')
    return at-1+learned


def chart(axis, title, detail, arms, name, reach, ticks, limits):
    axis.set_facecolor(SURFACE)
    for edge in ('top', 'right', 'left'):
        axis.spines[edge].set_visible(False)
    axis.spines['bottom'].set_color(SPINE)
    axis.set_xlim(2.75, 7.05), axis.set_ylim(*limits)
    axis.set_xticks(COUNTS), axis.set_yticks(ticks), axis.set_yticklabels([f'{100*v:.0f}%' for v in ticks])
    axis.grid(axis='y', color=SPINE, lw=.8, alpha=.6), axis.set_axisbelow(True)
    axis.tick_params(colors=MUTED, labelsize=12, length=0)
    axis.set_xlabel('sensor pairs used', fontsize=12, color=MUTED)
    axis.text(0, 1.21, title, transform=axis.transAxes, fontsize=15, fontweight='bold', color=INK)
    axis.text(0, 1.08, detail, transform=axis.transAxes, fontsize=12, color=MUTED)
    whole, ends = int(reach+1e-9), []
    for arm in arms:
        values, colour = getattr(arm, name), FIXED_LINE if arm.fixed else RULE_LINE
        x, y = [3+k for k in range(whole+1)], values[:whole+1]
        if reach > whole+1e-9:
            x, y = x+[3+reach], y+[values[whole]+(reach-whole)*(values[whole+1]-values[whole])]
        axis.plot(x, y, color=colour, lw=2.2, ls=(0, (5, 2)) if arm.fixed else '-', zorder=3)
        axis.plot(x[:whole+1], y[:whole+1], 's' if arm.fixed else 'o', color=colour, ms=8, mec=SURFACE, mew=2, zorder=4)
        ends.append([y[-1], x[-1], f"{'fixed' if arm.fixed else 'rule'} {100*values[whole]:.0f}%"])
    ends.sort()
    apart = .13*(limits[1]-limits[0])
    low, high = ends[0][0], ends[1][0]
    if high-low < apart:
        low, high = (low+high-apart)/2, (low+high+apart)/2
    if whole == 0 and reach == 0:                                    # one common point
        axis.text(3.12, ends[0][0], f"both {ends[0][2].split()[1]}", fontsize=13, fontweight='bold', color=INK, va='center')
        return
    for height, (_, x, words) in zip((low, high), ends):
        axis.text(x+.12, height, words, fontsize=13, fontweight='bold', color=INK, va='center')


def frame(figure, arms, note, t):
    figure.clear()
    since = t-INTRO
    at = 0 if since < 0 else min(3, int(since/STEP)+1)
    inside = 0. if at == 0 else min(since-(at-1)*STEP, STEP)
    figure.text(.035, .945, 'Our rule against a fixed layout, on the same shape', fontsize=27, fontweight='bold', color=INK)
    figure.text(.035, .903, f'{at+3} sensor pairs on each side', fontsize=18, color=MUTED)
    reach = [side(figure, arm, left, at, inside) for arm, left in zip(arms, (.035, .52))][0]
    reach = max(reach, 0.)
    chart(figure.add_axes([.065, .105, .25, .165]), 'Error of the guess', 'wrong area, as a share of the true area', arms, 'error', reach, (0, .05, .1, .15), (0, .165))
    chart(figure.add_axes([.385, .105, .25, .165]), 'Area still unsure', 'as a share of the true area', arms, 'unsure', reach, (0, .2, .4, .6), (0, 1.12*max(max(a.unsure) for a in arms)))
    key = figure.add_axes([.69, .1, .29, .23]); clean(key); key.patch.set_alpha(0); key.set_xlim(0, 29), key.set_ylim(0, 23)
    key.plot([.3, 2.7], [21, 21], color=AMBER, lw=4), key.text(3.6, 21, 'our guess', fontsize=14, va='center', color=INK)
    key.plot([.3, 2.7], [17.6, 17.6], color=INK, lw=2.4, ls=(0, (4, 3))), key.text(3.6, 17.6, 'true shape', fontsize=14, va='center', color=INK)
    key.plot([14.5], [21], 'o', ms=11, color=ORANGE), key.text(15.8, 21, 'transmitter', fontsize=14, va='center', color=INK)
    key.plot([14.5], [17.6], 's', ms=10, color=GREEN), key.text(15.8, 17.6, 'receiver', fontsize=14, va='center', color=INK)
    bar = figure.add_axes([.693, .225, .2, .02]); clean(bar); bar.imshow(np.linspace(0, 1, 256)[None], aspect='auto', cmap=RAMP)
    for x, words, ha in ((0, 'surely outside', 'left'), (.5, 'unsure', 'center'), (1, 'surely inside', 'right')):
        figure.text(.693+.2*x, .2, words, fontsize=12.5, color=MUTED, ha=ha, va='center')
    for row, line in enumerate(note.split('|')):
        figure.text(.693, .155-.026*row, line, fontsize=14, color=INK, fontweight='bold' if row == 0 else 'normal')
    figure.text(.035, .02, f'Simulated data with noise, test shape {arms[0].seed}. Pairs and guesses from the saved test run. Unsure: 5% to 95% of 200 refits with fresh noise cover the point. '
                'The fixed sets are the best of those tried on other shapes.', fontsize=11.5, color=MUTED)


def render(work):
    arms, note, frames, path, still = work
    figure = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(V.FPS), '-i', '-',
                                                '-c:v', 'libx264', '-crf', '20', '-threads', '1', '-pix_fmt', 'yuv420p', str(path)], stdin=subprocess.PIPE)
    for number in frames:
        frame(figure, arms, note, number/V.FPS)
        if still:
            figure.savefig(path/f'still_{number/V.FPS:05.1f}.png', facecolor=SURFACE)
        else:
            figure.canvas.draw()
            pipe.stdin.write(np.asarray(figure.canvas.buffer_rgba()).tobytes())
    if pipe:
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError('ffmpeg failed.')
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('seed', type=int)
    parser.add_argument('--note', default='', help='lines for the corner, split by |; the first is bold')
    parser.add_argument('--work', required=True)
    parser.add_argument('--workers', type=int, default=12)
    parser.add_argument('--stills', nargs='*', type=float)
    args = parser.parse_args()
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    arms = [Arm(args.seed, False), Arm(args.seed, True)]
    arms[0].seed = args.seed
    for arm in arms:
        print('fixed' if arm.fixed else 'rule', 'error', np.round(arm.error, 3), 'unsure', np.round(arm.unsure, 2))
    if args.stills:
        jobs = [(arms, args.note, [round(t*V.FPS)], work, True) for t in args.stills]
    else:
        parts = np.array_split(np.arange(round((INTRO+3*STEP+END)*V.FPS)), args.workers)
        jobs = [(arms, args.note, part.tolist(), work/f'part_{k:02d}.mp4', False) for k, part in enumerate(parts)]
    with ProcessPoolExecutor(args.workers) as pool:
        done = list(pool.map(render, jobs))
    if not args.stills:
        (work/'parts.txt').write_text(''.join(f"file '{Path(p).resolve()}'\n" for p in done))
        out = FIGURES/'rule_against_fixed_layout.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(work/'parts.txt'), '-c', 'copy', '-movflags', '+faststart', str(out)], check=True)
        print(out)


if __name__ == '__main__':
    main()
