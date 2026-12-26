"""The video of the pick rule at work: the sensor pairs, the guessed shape and what is still unsure, pair by pair.

Owner: coordinator. It draws the files of ``video_sample`` and solves nothing.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video 1282:"A typical shape" 1488:"A harder shape" --workers 12
    ... --stills 5 30 58        only those seconds, as PNG files, to look at the layout
"""
import argparse
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.path import Path as Outline

from . import scene as S
from .figure import AMBER, FIGURES, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE
from .run_round import OUT

RAMP = LinearSegmentedColormap.from_list('sure', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
FPS, INTRO, STEP, END = 24, 2.5, 4.4, 2.6                   # seconds
PLACE, SEND, LEARN = 0.6, 0.9, 1.0                           # the parts of a step; the rest is a hold
HALF, CELLS = 0.26, 521                                      # the map: 1 mm cells
DETAIL = 0.075
RING = 100*S.RING_RADIUS
ease = lambda x: (lambda t: t*t*(3-2*t))(float(np.clip(x, 0, 1)))


class Story:
    def __init__(self, seed, name):
        note = json.loads((OUT/'video'/f'shapes_{seed}.json').read_text())
        kept = np.load(OUT/'video'/f'shapes_{seed}.npz')
        self.seed, self.name, self.pairs, self.answers = seed, name, note['pairs'], note['answers']
        self.truth, self.q = S.state(kept['truth']), kept['q']
        cache = OUT/'video'/f'maps_{seed}.npy'
        if cache.exists() and cache.stat().st_mtime > (OUT/'video'/f'shapes_{seed}.npz').stat().st_mtime:
            self.maps = np.load(cache)
        else:
            axis = np.linspace(-HALF, HALF, CELLS)
            points = np.stack(np.meshgrid(axis, axis), -1).reshape(-1, 2)
            self.maps = np.array([np.mean([self.covers(q, points) for q in step], 0) for step in self.q]).reshape(-1, CELLS, CELLS)
            np.save(cache, self.maps)
        cell = (2*HALF/(CELLS-1))**2
        self.unsure = [float(((m > .05) & (m < .95)).sum()*cell/self.truth.area) for m in self.maps]
        self.error = [a['area_error'] for a in self.answers]
        self.permittivity = [np.exp(np.percentile(step[:, -1], [5, 95])) for step in self.q]
        self.length = INTRO+len(self.pairs)*STEP+END

    @staticmethod
    def covers(q, points):
        z = S.state(q).points(96)
        out = np.zeros(len(points), bool)
        near = np.flatnonzero((points[:, 0] >= z.real.min()) & (points[:, 0] <= z.real.max()) & (points[:, 1] >= z.imag.min()) & (points[:, 1] <= z.imag.max()))
        out[near] = Outline(np.column_stack((z.real, z.imag))).contains_points(points[near])
        return out


def curve(state):
    z = 100*state.points(240)
    return np.r_[z.real, z.real[0]], np.r_[z.imag, z.imag[0]]


def clean(axis):
    axis.set_xticks([]), axis.set_yticks([])
    for side in axis.spines.values():
        side.set_visible(False)


def small_chart(axis, title, detail, values, shown, form):
    axis.set_facecolor(SURFACE)
    for side in ('top', 'right', 'left'):
        axis.spines[side].set_visible(False)
    axis.spines['bottom'].set_color(SPINE)
    axis.set_xlim(.3, len(values)+.6), axis.set_yscale('log'), axis.set_ylim(.6*min(values), 2.2*max(values))
    axis.set_xticks(range(1, len(values)+1))
    ticks = [v for v in (.03, .1, .3, 1, 3, 10, 30) if .6*min(values) < v < 2.2*max(values)]
    axis.set_yticks(ticks), axis.set_yticklabels([f'{100*v:.0f}%' for v in ticks]), axis.minorticks_off()
    axis.grid(axis='y', color=SPINE, lw=.8, alpha=.6), axis.set_axisbelow(True)
    axis.tick_params(colors=MUTED, labelsize=12, length=0)
    axis.set_xlabel('sensor pairs used', fontsize=12, color=MUTED)
    axis.text(0, 1.27, title, transform=axis.transAxes, fontsize=15, fontweight='bold', color=INK)
    axis.text(0, 1.13, detail, transform=axis.transAxes, fontsize=12, color=MUTED)
    if shown > 0:
        whole = int(shown)
        x, y = list(range(1, whole+1)), list(values[:whole])
        if shown > whole and whole >= 1:
            x.append(shown), y.append(values[whole-1]+(shown-whole)*(values[whole]-values[whole-1]))
        if whole >= 1:
            axis.plot(x, y, color='#2a78d6', lw=2, solid_capstyle='round', clip_on=False)
            axis.plot(x[:whole], y[:whole], 'o', color='#2a78d6', ms=8, mec=SURFACE, mew=2, clip_on=False, zorder=3)
            axis.annotate(form(values[whole-1]), (whole, values[whole-1]), (0, 10), textcoords='offset points', ha='center', fontsize=13, fontweight='bold', color=INK)


def frame(figure, story, t):
    figure.clear()
    count = len(story.pairs)
    since = t-INTRO
    n = 0 if since < 0 else min(count, int(since/STEP)+1)            # the pair of this step
    inside = min(since-(n-1)*STEP, STEP) if n else 0.
    if since >= count*STEP:
        inside = STEP
    placed, sent = ease(inside/PLACE), np.clip((inside-PLACE)/SEND, 0, 1)
    learned = ease((inside-PLACE-SEND)/LEARN)
    final = since >= count*STEP

    if n == 0:
        shown_map, guess = np.zeros((CELLS, CELLS)), None
    else:
        before = story.maps[n-2] if n > 1 else np.zeros((CELLS, CELLS))
        shown_map = (1-learned)*before+learned*story.maps[n-1]
        now, last = np.array(story.answers[n-1]['q']), np.array(story.answers[n-2]['q']) if n > 1 else None
        guess = (S.state(now) if last is None else S.state((1-learned)*last+learned*now)) if n > 1 or learned > 0 else None

    # --- the header
    figure.text(.035, .945, story.name, fontsize=27, fontweight='bold', color=INK)
    if n == 0:
        says = 'A hidden object, seen only by sensor pairs on a ring'
    elif final:
        worse = story.error[-1] > story.error[-2]
        says = 'After six pairs: here the last pair made the guess worse' if worse else 'After six pairs: three fixed, then three chosen by the rule'
    elif n <= 3:
        says = f'Pair {n} of {count}: fixed start position'
    else:
        says = f'Pair {n} of {count}: chosen by the rule from what it knows so far'
    figure.text(.035, .902, says, fontsize=18, color=MUTED)

    # --- the ring
    ring = figure.add_axes([.02, .075, .46, .8178])
    ring.set_xlim(-35, 35), ring.set_ylim(-35, 35), ring.set_aspect('equal'), clean(ring)
    ring.set_facecolor(SURFACE)
    disc = plt.Circle((0, 0), 26.5, color=RAMP(0.), lw=0, zorder=1)
    ring.add_patch(disc)
    extent = [-100*HALF, 100*HALF]*2
    ring.imshow(shown_map, extent=extent, origin='lower', cmap=RAMP, vmin=0, vmax=1, zorder=2, interpolation='bilinear', clip_path=disc)
    ring.set_xlim(-35, 35), ring.set_ylim(-35, 35)
    ring.add_patch(plt.Circle((0, 0), RING, fill=False, ec=SPINE, lw=1.5, zorder=1))
    spots = 100*S.positions()
    ring.plot(*spots.T, 'o', ms=3.5, color=SPINE, zorder=2)
    ring.plot(*curve(story.truth), color='white', lw=1.6, ls=(0, (4, 3)), zorder=4)
    if guess is not None:
        ring.plot(*curve(guess), color=AMBER, lw=2.4, alpha=learned if n == 1 else 1, zorder=5)
    corner = np.array([story.truth.coefficients[3].real, story.truth.coefficients[3].imag])*100-100*DETAIL
    ring.add_patch(plt.Rectangle(corner, 200*DETAIL, 200*DETAIL, fill=False, ec='#9cc7f2', lw=1, alpha=.6, zorder=3))
    for k, (i, j) in enumerate(story.pairs[:n], 1):
        newest = k == n and not final
        size, fade = (.55+.45*placed, placed) if newest else (.72, 1)
        for index, colour, marker in ((i, ORANGE, 'o'), (j, GREEN, 's')):
            ring.plot(*spots[index], marker, ms=17*size, color=colour, mec=INK if newest else SURFACE, mew=2, alpha=fade, zorder=7)
        side = S.angle(i)+S.angle((j-i+36) % 72-36)/2
        ring.text(33.6*np.cos(side), 33.6*np.sin(side), str(k), ha='center', va='center', fontsize=17, fontweight='bold' if newest else 'normal',
                  color=INK if newest else MUTED, alpha=fade, zorder=8)
    if n and 0 < sent < 1:                                           # the wave: out to the body, back to the receiver
        q = np.array(story.answers[max(n-2, 0)]['q']) if n > 1 else np.zeros(10)
        aim, (i, j) = 100*q[:2], story.pairs[n-1]                    # towards the guess so far (the middle at first)
        a, b = (spots[i], aim) if sent < .5 else (aim, spots[j])
        part = 2*sent if sent < .5 else 2*sent-1
        head = a+part*(b-a)
        ring.plot([a[0], head[0]], [a[1], head[1]], color=ORANGE if sent < .5 else GREEN, lw=3, solid_capstyle='round', zorder=6)
        if sent >= .5:
            ring.plot([spots[i][0], aim[0]], [spots[i][1], aim[1]], color=ORANGE, lw=3, alpha=.35, zorder=6)
    ring.plot([-34], [-32.2], 'o', ms=11, color=ORANGE), ring.text(-32.6, -32.2, 'transmitter', fontsize=13, color=INK, va='center')
    ring.plot([-34], [-34.4], 's', ms=10, color=GREEN), ring.text(-32.6, -34.4, 'receiver', fontsize=13, color=INK, va='center')
    ring.text(34.8, -34.4, 'ring radius 30 cm', fontsize=13, color=MUTED, ha='right', va='center')

    # --- the detail
    near = figure.add_axes([.5, .395, .28, .4978])
    clean(near)
    near.set_facecolor(RAMP(0.))
    centre = story.truth.coefficients[3]*100
    near.imshow(shown_map, extent=extent, origin='lower', cmap=RAMP, vmin=0, vmax=1, interpolation='bilinear')
    near.plot(*curve(story.truth), color='white', lw=2.4, ls=(0, (4, 3)))
    near.plot(*curve(story.truth), color=INK, lw=2.4, ls=(3.5, (3, 4)), alpha=.75)
    if guess is not None:
        near.plot(*curve(guess), color=AMBER, lw=3.4, alpha=learned if n == 1 else 1)
    near.set_xlim(centre.real-100*DETAIL, centre.real+100*DETAIL), near.set_ylim(centre.imag-100*DETAIL, centre.imag+100*DETAIL)
    x0, y0 = centre.real-100*DETAIL+.6, centre.imag-100*DETAIL+.6
    near.plot([x0, x0+2], [y0, y0], color='white', lw=3), near.text(x0+1, y0+.25, '2 cm', color='white', fontsize=12, ha='center')

    # --- the key and the numbers, right of the detail
    left = .797
    figure.text(.5, .905, 'Close-up of the marked square', fontsize=14, color=MUTED)
    figure.text(left, .868, 'Lines', fontsize=17, fontweight='bold', color=INK)
    key = figure.add_axes([left, .775, .16, .075]); clean(key); key.set_xlim(0, 1), key.set_ylim(0, 1); key.patch.set_alpha(0)
    key.plot([0, .17], [.78, .78], color=AMBER, lw=4), key.text(.22, .78, 'our guess', fontsize=14, va='center', color=INK)
    key.plot([0, .17], [.2, .2], color=INK, lw=2.4, ls=(0, (4, 3))), key.text(.22, .2, 'true shape (hidden from us)', fontsize=14, va='center', color=INK)
    figure.text(left, .728, 'How sure we are', fontsize=17, fontweight='bold', color=INK)
    bar = figure.add_axes([left, .685, .14, .022]); clean(bar)
    bar.imshow(np.linspace(0, 1, 256)[None], aspect='auto', cmap=RAMP)
    for at, words, side in ((0, 'surely\noutside', 'left'), (.5, 'unsure', 'center'), (1, 'surely\ninside', 'right')):
        figure.text(left+.14*at, .676, words, fontsize=12.5, color=MUTED, ha=side, va='top')
    done = n if learned >= .5 else n-1
    figure.text(left, .57, 'Material (permittivity)', fontsize=17, fontweight='bold', color=INK)
    lines = [('true', f'{story.truth.permittivity:.1f}')]
    if done >= 1:
        low, high = story.permittivity[done-1]
        lines = [('our guess', f"{np.exp(story.answers[done-1]['q'][-1]):.1f}"), ('refits, 90%', f'{low:.1f} to {high:.1f}')]+lines
    for row, (word, value) in enumerate(lines):
        figure.text(left, .532-.034*row, word, fontsize=14, color=MUTED)
        figure.text(left+.14, .532-.034*row, value, fontsize=14, color=INK, ha='right')

    # --- the two charts
    shown = 0 if n == 0 else (n-1+learned if n > 1 else float(learned >= .5))
    small_chart(figure.add_axes([.53, .115, .19, .165]), 'Error of the guess', 'wrong area, as a share of the true area', story.error, shown, lambda v: f'{100*v:.0f}%')
    small_chart(figure.add_axes([.785, .115, .19, .165]), 'Area still unsure', 'as a share of the true area', story.unsure, shown, lambda v: f'{100*v:.0f}%')
    figure.text(.035, .022, f'Simulated data with noise, test shape {story.seed}. Unsure: 5% to 95% of 200 refits with fresh noise on the same data cover the point. '
                'Pairs and guesses from the saved test run; guesses 1 and 2 fitted for this video.', fontsize=11.5, color=MUTED)


def render(work):
    stories, frames, path, still = work
    stories = [Story(*s) for s in stories]
    figure = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                                                '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-threads', '1', '-pix_fmt', 'yuv420p', str(path)], stdin=subprocess.PIPE)
    for number in frames:
        t, own = number/FPS, 0
        while own < len(stories)-1 and t >= stories[own].length:
            t, own = t-stories[own].length, own+1
        frame(figure, stories[own], t)
        if still:
            figure.savefig(path/f'still_{number/FPS:05.1f}.png', facecolor=SURFACE)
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
    parser.add_argument('shapes', nargs='+', help='seed:title')
    parser.add_argument('--workers', type=int, default=12)
    parser.add_argument('--stills', nargs='*', type=float)
    parser.add_argument('--work', required=True, help='a folder for the parts and the stills')
    args = parser.parse_args()
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    stories = [(int(s.partition(':')[0]), s.partition(':')[2]) for s in args.shapes]
    with ProcessPoolExecutor(len(stories)) as pool:                              # the maps, once
        lengths = list(pool.map(length, stories))
    if args.stills:
        jobs = [(stories, [round(t*FPS)], work, True) for t in args.stills]
    else:
        parts = np.array_split(np.arange(round(sum(lengths)*FPS)), args.workers)
        jobs = [(stories, part.tolist(), work/f'part_{k:02d}.mp4', False) for k, part in enumerate(parts)]
    with ProcessPoolExecutor(args.workers) as pool:
        done = list(pool.map(render, jobs))
    if not args.stills:
        (work/'parts.txt').write_text(''.join(f"file '{Path(p).resolve()}'\n" for p in done))
        out = FIGURES/'next_pair_step_by_step.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(work/'parts.txt'), '-c', 'copy', '-movflags', '+faststart', str(out)], check=True)
        print(out, f'{sum(lengths):.0f} s')


def length(story):
    return Story(*story).length


if __name__ == '__main__':
    main()
