"""Videos of ``even_ring``: one scene with noise, pair by pair; one arm alone, or the fixed ring and the rule side by side.

Owner: investigator-pairs. The design is the coordinator's ``video.py`` and ``video_compare.py``, copied and changed
only where the run differs: after each pair all pairs so far are fitted together from circles, and the places that are
fixed in advance are drawn faintly from the start. It draws the files of ``even_ring`` and solves nothing.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_even_ring fixed --work <folder> [--stills 1 5 12]
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_even_ring fixed rule --work <folder>     side by side
"""
import argparse
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from . import scene as S
from . import video as V
from .figure import AMBER, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE
from .run_round import OUT
from .video import CELLS, DETAIL, FPS, HALF, INTRO, RAMP, RING, STEP, END, PLACE, SEND, LEARN, clean, curve, ease, plt

FIGURES = Path('docs/iterations/choose_measurements_actively/04_compare_the_rule_with_an_even_fixed_ring/figures')
SEED, FAINT = 1282, .3
NAMES = {'fixed': 'Six evenly spaced sensor pairs that stay put', 'rule': 'Three fixed pairs, then three picked by our rule'}
SHORT = {'fixed': 'Fixed, evenly spaced', 'rule': 'Our rule'}
BLUE, GREY = '#2a78d6', '#52514e'
FOOT = ('Simulated data with noise, test shape {seed}. After each pair all pairs so far are fitted together, from {starts} circles; no fit starts from the answer before, '
        'and no measurement is dropped.\nUnsure: 5% to 95% of 200 refits with fresh noise cover the point; a refit starts from {refit_starts} circles. '
        'One scene is an example and no evidence about the average.')


class Story:
    """One arm: for each number of pairs its guess, the 200 refits and the map they make."""

    def __init__(self, arm, seed=SEED):
        folder, name = OUT/'even_ring', f'{arm}_{seed:04d}_with_noise'
        note, more = json.loads((folder/f'{name}.json').read_text()), json.loads((folder/f'{name}_refits.json').read_text())
        rows = note['rows']
        self.arm, self.seed, self.name, self.starts, self.refit_starts = arm, seed, NAMES[arm], note['starts']['all'], more['starts']
        self.pairs = [tuple(p) for p in rows[-1]['pairs']]
        self.planned = len(self.pairs) if arm == 'fixed' else 3              # places fixed in advance: drawn faintly from the start
        self.answers, self.truth, self.q = [r['answer'] for r in rows], S.state(np.array(note['truth'])), np.load(folder/f'{name}_refits.npz')['q']
        cache = folder/f'{name}_maps.npz'                                    # the maps, once (not committed: made from the refits)
        if cache.exists() and cache.stat().st_mtime > (folder/f'{name}_refits.npz').stat().st_mtime:
            kept = np.load(cache)
            self.maps, self.unsure, self.halves = kept['maps'], kept['unsure'].tolist(), kept['halves'].tolist()
        else:
            axis = np.linspace(-HALF, HALF, CELLS)
            points = np.stack(np.meshgrid(axis, axis), -1).reshape(-1, 2)
            covered = np.array([[V.Story.covers(q, points) for q in step] for step in self.q])      # (count, refit, cell)
            cell, half = (2*HALF/(CELLS-1))**2, covered.shape[1]//2
            unsure = lambda part: [float(((m > .05) & (m < .95)).sum()*cell/self.truth.area) for m in part.mean(1)]
            self.maps = covered.mean(1).reshape(-1, CELLS, CELLS)
            self.unsure, self.halves = unsure(covered), [unsure(covered[:, :half]), unsure(covered[:, half:])]
            np.savez_compressed(cache, maps=self.maps, unsure=self.unsure, halves=self.halves)
        self.error, self.misfit, self.line = [a['area_error'] for a in self.answers], [a['M'] for a in self.answers], [r['line95'] for r in rows]
        self.permittivity = [np.exp(np.percentile(step[:, -1], [5, 95])) for step in self.q]
        self.length = INTRO+len(self.pairs)*STEP+END


def small_chart(axis, title, detail, series, shown):
    """``series``: [(values, colour, dashes, label)], shares on a log axis as ``video.small_chart``; two series are named at their ends."""
    axis.set_facecolor(SURFACE)
    for side in ('top', 'right', 'left'):
        axis.spines[side].set_visible(False)
    axis.spines['bottom'].set_color(SPINE)
    count, two = len(series[0][0]), len(series) > 1
    low, high = .6*min(min(values) for values, *_ in series), 2.2*max(max(values) for values, *_ in series)
    axis.set_xlim(.3, count+(2.3 if two else .6)), axis.set_yscale('log'), axis.set_ylim(low, high)
    axis.set_xticks(range(1, count+1))
    ticks = [v for v in (.01, .03, .1, .3, 1, 3, 10, 30) if low < v < high]
    axis.set_yticks(ticks), axis.set_yticklabels([f'{100*v:.0f}%' for v in ticks]), axis.minorticks_off()
    axis.grid(axis='y', color=SPINE, lw=.8, alpha=.6), axis.set_axisbelow(True)
    axis.tick_params(colors=MUTED, labelsize=12, length=0)
    axis.set_xlabel('sensor pairs used', fontsize=12, color=MUTED)
    axis.text(0, 1.27, title, transform=axis.transAxes, fontsize=15, fontweight='bold', color=INK)
    axis.text(0, 1.13, detail, transform=axis.transAxes, fontsize=12, color=MUTED)
    whole, ends = int(shown), []
    if shown <= 0 or whole < 1:
        return
    for values, colour, dashes, label in series:
        x, y = list(range(1, whole+1)), list(values[:whole])
        if shown > whole:
            x.append(shown), y.append(values[whole-1]+(shown-whole)*(values[whole]-values[whole-1]))
        axis.plot(x, y, color=colour, lw=2, ls=dashes, solid_capstyle='round', clip_on=False, zorder=3)
        axis.plot(x[:whole], y[:whole], 's' if dashes != '-' else 'o', color=colour, ms=8, mec=SURFACE, mew=2, clip_on=False, zorder=4)
        ends.append([y[-1], x[-1], f'{label} {100*values[whole-1]:.0f}%'.strip(), values[whole-1]])
    if not two:
        axis.annotate(ends[0][2], (whole, ends[0][3]), (0, 10), textcoords='offset points', ha='center', fontsize=13, fontweight='bold', color=INK)
        return
    ends.sort()
    apart = (high/low)**.13                                              # the two names at least this far apart
    below, above = ends[0][0], ends[1][0]
    if above/below < apart:
        middle = np.sqrt(below*above)
        below, above = middle/np.sqrt(apart), middle*np.sqrt(apart)
    for height, (_, x, words, _) in zip((below, above), ends):
        axis.text(x+.15, height, words, fontsize=13, fontweight='bold', color=INK, va='center')


def moment(story, t):
    """Where the film is at second t: the pair of the step, the parts of the step, whether it is the end."""
    count, since = len(story.pairs), t-INTRO
    n = 0 if since < 0 else min(count, int(since/STEP)+1)
    inside = min(since-(n-1)*STEP, STEP) if n else 0.
    final = since >= count*STEP
    if final:
        inside = STEP
    return n, ease(inside/PLACE), float(np.clip((inside-PLACE)/SEND, 0, 1)), ease((inside-PLACE-SEND)/LEARN), final


def scene(story, n, learned):
    """The map and the guess that are shown while pair n is learned."""
    if n == 0:
        return np.zeros((CELLS, CELLS)), None
    before = story.maps[n-2] if n > 1 else np.zeros((CELLS, CELLS))
    now, last = np.array(story.answers[n-1]['q']), np.array(story.answers[n-2]['q']) if n > 1 else None
    guess = (S.state(now) if last is None else S.state((1-learned)*last+learned*now)) if n > 1 or learned > 0 else None
    return (1-learned)*before+learned*story.maps[n-1], guess


def ring_view(ring, story, n, placed, sent, learned, final, shown_map, guess, reach, big):
    """The ring with the map, the truth, the guess and the pairs: measured ones full, places fixed in advance faint."""
    scale = 1. if big else .72
    ring.set_xlim(-reach, reach), ring.set_ylim(-reach, reach), ring.set_aspect('equal'), clean(ring)
    ring.patch.set_alpha(0)
    disc = plt.Circle((0, 0), 26.5, color=RAMP(0.), lw=0, zorder=1)
    ring.add_patch(disc)
    extent = [-100*HALF, 100*HALF]*2
    ring.imshow(shown_map, extent=extent, origin='lower', cmap=RAMP, vmin=0, vmax=1, zorder=2, interpolation='bilinear', clip_path=disc)
    ring.set_xlim(-reach, reach), ring.set_ylim(-reach, reach)
    ring.add_patch(plt.Circle((0, 0), RING, fill=False, ec=SPINE, lw=1.5*scale, zorder=1))
    spots = 100*S.positions()
    ring.plot(*spots.T, 'o', ms=3.5*scale, color=SPINE, zorder=2)
    ring.plot(*curve(story.truth), color='white', lw=1.6*scale, ls=(0, (4, 3)), zorder=4)
    if guess is not None:
        ring.plot(*curve(guess), color=AMBER, lw=2.4*scale, alpha=learned if n == 1 else 1, zorder=5)
    middle = np.array([story.truth.coefficients[3].real, story.truth.coefficients[3].imag])*100
    ring.add_patch(plt.Rectangle(middle-100*DETAIL, 200*DETAIL, 200*DETAIL, fill=False, ec='#9cc7f2', lw=1, alpha=.6, zorder=3))
    for k, (i, j) in enumerate(story.pairs, 1):
        if k > n and k > story.planned:                                  # a pick that is not made yet
            continue
        newest, waiting = k == n and not final, k > n
        if waiting:
            size, fade = .72, FAINT
        elif newest:
            size, fade = .55+.45*placed, (FAINT+(1-FAINT)*placed if k <= story.planned else placed)
        else:
            size, fade = .72, 1
        for index, colour, marker in ((i, ORANGE, 'o'), (j, GREEN, 's')):
            ring.plot(*spots[index], marker, ms=17*size*scale, color=colour, mec=INK if newest else SURFACE, mew=2*scale, alpha=fade, zorder=7)
        side = S.angle(i)+S.angle((j-i+36) % 72-36)/2
        ring.text((reach-1.4)*np.cos(side), (reach-1.4)*np.sin(side), str(k), ha='center', va='center', fontsize=17*(1 if big else .8),
                  fontweight='bold' if newest else 'normal', color=INK if newest else MUTED, alpha=max(fade, .55), zorder=8)
    if n and 0 < sent < 1:                                               # the wave: out to the body, back to the receiver
        q = np.array(story.answers[max(n-2, 0)]['q']) if n > 1 else np.zeros(10)
        aim, (i, j) = 100*q[:2], story.pairs[n-1]                        # towards the guess so far (the middle at first)
        a, b = (spots[i], aim) if sent < .5 else (aim, spots[j])
        head = a+(2*sent if sent < .5 else 2*sent-1)*(b-a)
        ring.plot([a[0], head[0]], [a[1], head[1]], color=ORANGE if sent < .5 else GREEN, lw=3*scale, solid_capstyle='round', zorder=6)
        if sent >= .5:
            ring.plot([spots[i][0], aim[0]], [spots[i][1], aim[1]], color=ORANGE, lw=3*scale, alpha=.35, zorder=6)
    return middle, extent


def close_up(near, story, n, learned, shown_map, guess, middle, extent, big):
    clean(near)
    near.set_facecolor(RAMP(0.))
    near.imshow(shown_map, extent=extent, origin='lower', cmap=RAMP, vmin=0, vmax=1, interpolation='bilinear')
    near.plot(*curve(story.truth), color='white', lw=2.4, ls=(0, (4, 3)))
    near.plot(*curve(story.truth), color=INK, lw=2.4, ls=(3.5, (3, 4)), alpha=.75)
    if guess is not None:
        near.plot(*curve(guess), color=AMBER, lw=3.4 if big else 3, alpha=learned if n == 1 else 1)
    near.set_xlim(middle[0]-100*DETAIL, middle[0]+100*DETAIL), near.set_ylim(middle[1]-100*DETAIL, middle[1]+100*DETAIL)
    x0, y0 = middle[0]-100*DETAIL+.6, middle[1]-100*DETAIL+.6
    near.plot([x0, x0+2], [y0, y0], color='white', lw=3), near.text(x0+1, y0+.25, '2 cm', color='white', fontsize=12, ha='center')
    near.text(x0, middle[1]+100*DETAIL-.5, 'Close-up of the marked square', color='white', fontsize=13 if big else 11.5, va='top', alpha=.85)


def frame(figure, story, t):
    """One arm alone: the layout of ``video.frame``."""
    figure.clear()
    count = len(story.pairs)
    n, placed, sent, learned, final = moment(story, t)
    shown_map, guess = scene(story, n, learned)
    done = n if learned >= .5 else n-1

    figure.text(.035, .945, f'{story.name}, with noise', fontsize=27, fontweight='bold', color=INK)
    if n == 0:
        says = 'A hidden object, seen only by sensor pairs on a ring. ' + ('All six places are fixed in advance.' if story.arm == 'fixed' else 'Three places are fixed, three are picked.')
    elif final:
        says = 'After six pairs: nothing moved and no measurement was dropped.' if story.arm == 'fixed' else 'After six pairs: three fixed, then three picked by the rule. No measurement was dropped.'
    else:
        says = f"Pair {n} of {count}: {'a fixed place' if n <= story.planned else 'picked by the rule from the fit so far'}. " + ('It is fitted alone.' if n == 1 else f'All {n} measured pairs are fitted together.')
    figure.text(.035, .902, says, fontsize=18, color=MUTED)

    ring = figure.add_axes([.02, .075, .46, .8178])
    ring.set_facecolor(SURFACE)
    middle, extent = ring_view(ring, story, n, placed, sent, learned, final, shown_map, guess, 35, True)
    ring.plot([-34], [-32.2], 'o', ms=11, color=ORANGE), ring.text(-32.6, -32.2, 'transmitter', fontsize=13, color=INK, va='center')
    ring.plot([-34], [-34.4], 's', ms=10, color=GREEN), ring.text(-32.6, -34.4, 'receiver', fontsize=13, color=INK, va='center')
    ring.plot([-22.6], [-32.2], 'o', ms=11, color=ORANGE, alpha=FAINT), ring.plot([-21.2], [-32.2], 's', ms=10, color=GREEN, alpha=FAINT)
    ring.text(-19.8, -32.2, 'fixed place, not measured yet', fontsize=13, color=INK, va='center')
    ring.text(34.8, -34.4, 'ring radius 30 cm', fontsize=13, color=MUTED, ha='right', va='center')

    close_up(figure.add_axes([.5, .395, .28, .4978]), story, n, learned, shown_map, guess, middle, extent, True)

    left = .797
    figure.text(left, .868, 'Lines', fontsize=17, fontweight='bold', color=INK)
    key = figure.add_axes([left, .775, .16, .075]); clean(key); key.set_xlim(0, 1), key.set_ylim(0, 1); key.patch.set_alpha(0)
    key.plot([0, .17], [.78, .78], color=AMBER, lw=4), key.text(.22, .78, 'our guess', fontsize=14, va='center', color=INK)
    key.plot([0, .17], [.2, .2], color=INK, lw=2.4, ls=(0, (4, 3))), key.text(.22, .2, 'true shape (hidden from us)', fontsize=14, va='center', color=INK)
    figure.text(left, .728, 'How sure we are', fontsize=17, fontweight='bold', color=INK)
    bar = figure.add_axes([left, .685, .14, .022]); clean(bar)
    bar.imshow(np.linspace(0, 1, 256)[None], aspect='auto', cmap=RAMP)
    for at, words, side in ((0, 'surely\noutside', 'left'), (.5, 'unsure', 'center'), (1, 'surely\ninside', 'right')):
        figure.text(left+.14*at, .676, words, fontsize=12.5, color=MUTED, ha=side, va='top')
    figure.text(left, .585, 'Material (permittivity)', fontsize=17, fontweight='bold', color=INK)
    lines = [('true', f'{story.truth.permittivity:.1f}')]
    if done >= 1:
        low, high = story.permittivity[done-1]
        lines = [('our guess', f"{np.exp(story.answers[done-1]['q'][-1]):.1f}"), ('refits, 90%', f'{low:.1f} to {high:.1f}')]+lines
    for row, (word, value) in enumerate(lines):
        figure.text(left, .547-.034*row, word, fontsize=14, color=MUTED)
        figure.text(left+.14, .547-.034*row, value, fontsize=14, color=INK, ha='right')
    figure.text(left, .425, f'The fit, from {story.starts} circles', fontsize=17, fontweight='bold', color=INK)
    lines = [('pairs fitted together', str(done) if done >= 1 else '-'), ('misfit', f'{story.misfit[done-1]:.0f}' if done >= 1 else '-'),
             ('its 95% line', f'{story.line[done-1]:.0f}' if done >= 1 else '-')]
    for row, (word, value) in enumerate(lines):
        figure.text(left, .387-.034*row, word, fontsize=14, color=MUTED)
        figure.text(left+.14, .387-.034*row, value, fontsize=14, color=INK, ha='right')

    shown = 0 if n == 0 else (n-1+learned if n > 1 else float(learned >= .5))
    small_chart(figure.add_axes([.53, .1, .19, .14]), 'Error of the guess', 'wrong area, as a share of the true area', [(story.error, BLUE, '-', '')], shown)
    small_chart(figure.add_axes([.785, .1, .19, .14]), 'Area still unsure', 'as a share of the true area', [(story.unsure, BLUE, '-', '')], shown)
    figure.text(.035, .012, FOOT.format(seed=story.seed, starts=story.starts, refit_starts=story.refit_starts), fontsize=11.5, color=MUTED, linespacing=1.35)


def frame_pair(figure, stories, t):
    """Two arms side by side: the layout of ``video_compare.frame``."""
    figure.clear()
    first = stories[0]
    n, placed, sent, learned, final = moment(first, t)
    figure.text(.035, .945, 'Six fixed, evenly spaced pairs against our rule, on the same shape, with noise', fontsize=27, fontweight='bold', color=INK)
    if n == 0:
        says = 'A hidden object, seen only by sensor pairs on a ring. The first three pairs are the same on both sides.'
    elif final:
        says = 'After six pairs on each side. No measurement was dropped.'
    else:
        says = f"Pair {n} of 6 on each side{': the same fixed place' if n <= 3 else ': the next fixed place on the left, the pick of the rule on the right'}. All measured pairs are fitted together."
    figure.text(.035, .903, says, fontsize=18, color=MUTED)
    for story, left in zip(stories, (.035, .52)):
        shown_map, guess = scene(story, n, learned)
        figure.text(left, .845, SHORT[story.arm], fontsize=23, fontweight='bold', color=INK)
        words = 'all six places are fixed in advance; nothing moves' if story.arm == 'fixed' else 'three fixed places, then the pair it expects to tell most'
        figure.text(left, .815, words, fontsize=14.5, color=MUTED)
        ring = figure.add_axes([left-.008, .372, .24, .4267])
        middle, extent = ring_view(ring, story, n, placed, sent, learned, final, shown_map, guess, 34.5, False)
        close_up(figure.add_axes([left+.24, .4, .21, .3733]), story, n, learned, shown_map, guess, middle, extent, False)
    shown = 0 if n == 0 else (n-1+learned if n > 1 else float(learned >= .5))
    series = lambda name: [(getattr(story, name), GREY if story.arm == 'fixed' else BLUE, (0, (5, 2)) if story.arm == 'fixed' else '-', 'fixed' if story.arm == 'fixed' else 'rule')
                           for story in stories]
    small_chart(figure.add_axes([.065, .115, .25, .165]), 'Error of the guess', 'wrong area, as a share of the true area', series('error'), shown)
    small_chart(figure.add_axes([.385, .115, .25, .165]), 'Area still unsure', 'as a share of the true area', series('unsure'), shown)
    key = figure.add_axes([.69, .1, .29, .23]); clean(key); key.patch.set_alpha(0); key.set_xlim(0, 29), key.set_ylim(0, 23)
    key.plot([.3, 2.7], [21, 21], color=AMBER, lw=4), key.text(3.6, 21, 'our guess', fontsize=14, va='center', color=INK)
    key.plot([.3, 2.7], [17.6, 17.6], color=INK, lw=2.4, ls=(0, (4, 3))), key.text(3.6, 17.6, 'true shape', fontsize=14, va='center', color=INK)
    key.plot([14.5], [21], 'o', ms=11, color=ORANGE), key.text(15.8, 21, 'transmitter', fontsize=14, va='center', color=INK)
    key.plot([14.5], [17.6], 's', ms=10, color=GREEN), key.text(15.8, 17.6, 'receiver', fontsize=14, va='center', color=INK)
    key.plot([.9], [14.2], 'o', ms=11, color=ORANGE, alpha=FAINT), key.plot([2.2], [14.2], 's', ms=10, color=GREEN, alpha=FAINT)
    key.text(3.6, 14.2, 'fixed place, not measured yet', fontsize=14, va='center', color=INK)
    bar = figure.add_axes([.693, .2, .2, .02]); clean(bar); bar.imshow(np.linspace(0, 1, 256)[None], aspect='auto', cmap=RAMP)
    for x, words, ha in ((0, 'surely outside', 'left'), (.5, 'unsure', 'center'), (1, 'surely inside', 'right')):
        figure.text(.693+.2*x, .178, words, fontsize=12.5, color=MUTED, ha=ha, va='center')
    figure.text(.693, .135, 'One scene: an example,', fontsize=14, color=INK, fontweight='bold')
    figure.text(.693, .109, 'no evidence about the average.', fontsize=14, color=INK, fontweight='bold')
    figure.text(.035, .012, FOOT.format(seed=first.seed, starts=first.starts, refit_starts=first.refit_starts), fontsize=11.5, color=MUTED, linespacing=1.35)


def render(work):
    arms, frames, path, still = work
    stories = [Story(arm) for arm in arms]
    figure = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                                                '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-threads', '1', '-pix_fmt', 'yuv420p', str(path)], stdin=subprocess.PIPE)
    for at in frames:
        frame(figure, stories[0], at/FPS) if len(stories) == 1 else frame_pair(figure, stories, at/FPS)
        if still:
            figure.savefig(path/f"still_{'_'.join(arms)}_{at/FPS:05.1f}.png", facecolor=SURFACE)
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
    parser.add_argument('arms', nargs='+', choices=('fixed', 'rule'), help='one arm alone, or two side by side')
    parser.add_argument('--workers', type=int, default=12)
    parser.add_argument('--stills', nargs='*', type=float)
    parser.add_argument('--work', required=True, help='a folder for the parts and the stills')
    parser.add_argument('--out', help='the name of the video in the figures folder')
    args = parser.parse_args()
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    stories = [Story(arm) for arm in args.arms]                              # makes the maps once, before the workers start
    for story in stories:
        print(story.arm, 'error', np.round(story.error, 3), 'unsure', np.round(story.unsure, 3), 'halves', np.round(story.halves, 3))
    length = stories[0].length
    if args.stills:
        jobs = [(args.arms, [round(t*FPS)], work, True) for t in args.stills]
    else:
        parts = np.array_split(np.arange(round(length*FPS)), args.workers)
        jobs = [(args.arms, part.tolist(), work/f"part_{'_'.join(args.arms)}_{k:02d}.mp4", False) for k, part in enumerate(parts)]
    with ProcessPoolExecutor(args.workers) as pool:
        done = list(pool.map(render, jobs))
    if not args.stills:
        listing = work/f"parts_{'_'.join(args.arms)}.txt"
        listing.write_text(''.join(f"file '{Path(p).resolve()}'\n" for p in done))
        FIGURES.mkdir(parents=True, exist_ok=True)
        out = FIGURES/(args.out or {1: f'{args.arms[0]}_side_with_noise.mp4', 2: 'fixed_ring_against_rule_with_noise.mp4'}[len(args.arms)])
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing), '-c', 'copy', '-movflags', '+faststart', str(out)], check=True)
        print(out, f'{length:.0f} s')


if __name__ == '__main__':
    main()
