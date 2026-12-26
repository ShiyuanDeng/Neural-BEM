"""Side by side, with the optimisation as time: six fixed pairs in one fit, against three pairs and then the pick rule.

Owner: investigator-pairs. It draws the files of ``six_at_once`` and solves nothing. The look is that of the
coordinator's ``video_compare.py``; the ring and the close-up are those of ``video_even_ring``.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.video_six_at_once --work <folder> [--stills 1 10 20]
    ... --only fixed     or     --only rule          one side alone, from the same frames code

Both sides take one step of their fit a tick. The left side has its six pairs from the first frame to the last. The
right side has three; a new pair appears only when its shape has settled on the pairs it has, and the film waits there.
The map of what is unsure (200 refits with fresh noise) is shown only for a settled shape. Every refit starts from
circles, also on the rule's side: the map says what the data of those pairs leave open, not where the shown fit went.
"""
import argparse
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from . import scene as S
from . import video as V
from .figure import AMBER, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE
from .run_round import OUT
from .video import CELLS, FPS, HALF, RAMP, clean, curve, ease, plt
from .video_even_ring import BLUE, GREY, close_up, ring_view

FIGURES = Path('docs/iterations/choose_measurements_actively/05_fit_six_fixed_pairs_at_once_against_the_rule/figures')
SEED = 1282
INTRO, TICK, ADD, STUCK, END = 3.0, 0.2, 2.8, 2.2, 5.5       # seconds: the start, one step, a pair is added, a fit that takes no step, the end
MAP_IN, MAP_OUT, PLACE_AT, PLACE = 0.8, 0.6, 1.0, 0.8        # a settled map fades in; it fades out when the fit goes on; the new pair appears


class Film:
    def __init__(self, seed=SEED, only=None):
        self.only = only
        folder = OUT/'six_at_once'
        note = json.loads((folder/f'paths_{seed:04d}.json').read_text())
        self.seed, self.starts, self.truth = seed, note['starts'], S.state(np.array(note['truth']))
        own = lambda path, name: np.array([state[name] for state in path])
        self.fixed = SimpleNamespace(pairs=[tuple(p) for p in note['fixed']['pairs']], planned=6, truth=self.truth, q=own(note['fixed']['path'], 'q'),
                                     M=own(note['fixed']['path'], 'M'), error=own(note['fixed']['path'], 'area_error'), end=note['fixed']['end'])
        self.stages = []
        for stage in note['rule']:
            path = stage['path']
            if np.abs(np.array(path[-1]['q'])-np.array(path[0]['q'])).max() < 1e-6:        # steps of no size: the fit cannot move
                path = path[:1]
            self.stages.append(SimpleNamespace(n=stage['n'], q=own(path, 'q'), M=own(path, 'M'), error=own(path, 'area_error'), end=stage['end'], steps=len(path)-1))
        self.rule = SimpleNamespace(pairs=[tuple(p) for p in note['rule'][-1]['pairs']], planned=3, truth=self.truth)
        self.bounds = np.cumsum([0]+[stage.steps for stage in self.stages])                # the rule's ticks at which a stage starts and ends
        self.most = int(len(self.fixed.q)-1 if only == 'fixed' else self.bounds[-1] if only == 'rule' else max(len(self.fixed.q)-1, self.bounds[-1]))
        # --- the maps of the settled shapes
        cache = folder/f'maps_{seed:04d}.npz'
        if cache.exists() and cache.stat().st_mtime > (folder/f'refits_{seed:04d}.npz').stat().st_mtime:
            kept = np.load(cache)
            self.fixed_map, self.rule_maps, self.unsure = kept['fixed'], kept['rule'], kept['unsure'].tolist()
        else:
            kept = np.load(folder/f'refits_{seed:04d}.npz')
            axis = np.linspace(-HALF, HALF, CELLS)
            points = np.stack(np.meshgrid(axis, axis), -1).reshape(-1, 2)
            share = lambda ends: np.mean([V.Story.covers(q, points) for q in ends], 0).reshape(CELLS, CELLS)
            self.fixed_map, self.rule_maps = share(kept['fixed']), np.array([share(ends) for ends in kept['rule']])
            cell = (2*HALF/(CELLS-1))**2
            self.unsure = [float(((m > .05) & (m < .95)).sum()*cell/self.truth.area) for m in (self.fixed_map, *self.rule_maps)]
            np.savez_compressed(cache, fixed=self.fixed_map, rule=self.rule_maps, unsure=self.unsure)
        # --- the film: [kind, seconds, ...]
        self.parts, tick = [('intro', INTRO)], 0
        for k, stage in enumerate(self.stages[:1] if only == 'fixed' else self.stages):
            last = k == len(self.stages)-1 or only == 'fixed'
            until = self.most if last else int(self.bounds[k+1])                          # the fixed side may need longer than the rule
            if until > tick:
                self.parts.append(('run', (until-tick)*TICK, tick, until, k))
            elif k:
                self.parts.append(('stuck', STUCK, k))
            tick = until
            if not last:
                self.parts.append(('add', ADD, k+1))
        self.parts.append(('end', END))
        self.length = sum(part[1] for part in self.parts)
        # --- when a shape settles, and when the rule's fit goes on (film seconds)
        at, self.settled, self.goes_on, self.fixed_settled = 0., {}, [], None
        for part in self.parts:
            if part[0] == 'run':
                if self.fixed_settled is None and part[3] >= len(self.fixed.q)-1:
                    self.fixed_settled = at+(len(self.fixed.q)-1-part[2])*TICK
                if part[4] > 0 and self.stages[part[4]].steps:
                    self.goes_on.append(at)
                if part[4] == len(self.stages)-1:
                    self.settled[part[4]] = at+(self.bounds[-1]-part[2])*TICK
            elif part[0] == 'add':
                self.settled.setdefault(part[2]-1, at)
            elif part[0] == 'stuck':
                self.settled[part[2]] = at
            elif part[0] == 'end':
                self.settled.setdefault(len(self.stages)-1, at)
            at += part[1]
        if self.fixed_settled is None:
            self.fixed_settled = 0.

    def now(self, t):
        """Where the film is at second t."""
        at = 0.
        for part in self.parts:
            if t < at+part[1] or part is self.parts[-1]:
                break
            at += part[1]
        kind, inside = part[0], min(t-at, part[1])
        ticks = [p for p in self.parts if p[0] == 'run']
        done = [p for p in self.parts[:self.parts.index(part)] if p[0] == 'run']
        tick = (part[2]+inside/TICK) if kind == 'run' else (done[-1][3] if done else 0)
        stage = max([p[2] for p in self.parts[:self.parts.index(part)+1] if p[0] in ('add', 'stuck')]+[0])   # the rule's stage that is being fitted
        placed = 1.
        if kind == 'add':                                                                 # the new pair appears part of the way through
            placed = ease((inside-PLACE_AT)/PLACE)
            if inside < PLACE_AT:                                                         # the pair before is still the newest, and whole
                stage, placed = stage-1, 1.
        return SimpleNamespace(kind=kind, inside=inside, tick=float(tick), stage=stage, placed=placed, part=part, t=t)

    @staticmethod
    def along(q, tick):
        low = int(min(np.floor(tick), len(q)-1))
        high, part = min(low+1, len(q)-1), tick-low
        return (1-part)*q[low]+part*q[high] if low < len(q)-1 else q[-1]

    def rule_state(self, now):
        """(q, misfit, error, steps taken in all) of the rule's shape."""
        stage = self.stages[now.stage]
        own = float(np.clip(now.tick-self.bounds[now.stage], 0, stage.steps))
        return self.along(stage.q, own), float(self.along(stage.M, own)), float(self.along(stage.error, own)), float(min(now.tick, self.bounds[-1]))

    def rule_map(self, t):
        events = sorted((when, k) for k, when in self.settled.items() if when <= t)
        if not events:
            return np.zeros((CELLS, CELLS))
        when, k = events[-1]
        gone = lambda since, until: max([ease((min(until, t)-start)/MAP_OUT) for start in self.goes_on if since < start <= until]+[0.])
        fresh = ease((t-when)/MAP_IN)
        shown = fresh*(1-gone(when, t))*self.rule_maps[k]
        if len(events) > 1:
            before, j = events[-2]
            shown = shown+(1-fresh)*(1-gone(before, when))*self.rule_maps[j]
        return shown


def chart_steps(axis, film, now):
    """The error of both guesses against the optimisation step, with a mark where the rule adds a pair."""
    axis.set_facecolor(SURFACE)
    for side in ('top', 'right', 'left'):
        axis.spines[side].set_visible(False)
    axis.spines['bottom'].set_color(SPINE)
    rule_error = np.concatenate([stage.error[(1 if k else 0):] for k, stage in enumerate(film.stages)])
    series = [(name, error, colour, dashes, reach) for name, error, colour, dashes, reach in (
        ('fixed', film.fixed.error, GREY, (0, (5, 2)), min(now.tick, len(film.fixed.q)-1)), ('rule', rule_error, BLUE, '-', min(now.tick, film.bounds[-1]))) if film.only in (None, name)]
    low, high = .55*min(error.min() for _, error, *_ in series), 2.4*max(error.max() for _, error, *_ in series)
    axis.set_xlim(-2, 1.3*film.most), axis.set_yscale('log'), axis.set_ylim(low, high)
    ticks = [v for v in (.01, .03, .1, .3, 1, 3, 10, 30) if low < v < high]
    axis.set_yticks(ticks), axis.set_yticklabels([f'{100*v:.0f}%' for v in ticks]), axis.minorticks_off()
    axis.set_xticks([x for x in range(0, film.most+1, 20)])
    axis.grid(axis='y', color=SPINE, lw=.8, alpha=.6), axis.set_axisbelow(True)
    axis.tick_params(colors=MUTED, labelsize=12, length=0)
    axis.set_xlabel('optimisation step', fontsize=12, color=MUTED)
    axis.text(0, 1.27, 'Error of the guess', transform=axis.transAxes, fontsize=15, fontweight='bold', color=INK)
    axis.text(0, 1.13, 'wrong area, as a share of the true area, at every step of the fit', transform=axis.transAxes, fontsize=12, color=MUTED)
    marks = {}
    for k in range(1, now.stage+1 if film.only != 'fixed' else 0):                       # the pairs added so far, by the step at which they came
        marks.setdefault(int(film.bounds[k]), []).append(film.stages[k].n)
    for x, added in marks.items():
        axis.axvline(x, color=INK, lw=1.2, ls=(0, (2, 2)), zorder=2)
        axis.text(x+1.5, high/1.25, f"rule adds pair {', '.join(map(str, added))}", fontsize=11.5, color=INK, va='top')
    ends = []
    for name, error, colour, dashes, reach in series:
        whole = int(np.floor(reach))
        x, y = list(range(whole+1)), list(error[:whole+1])
        if reach > whole and whole+1 < len(error):
            x.append(reach), y.append(error[whole]+(reach-whole)*(error[whole+1]-error[whole]))
        axis.plot(x, y, color=colour, lw=2.2, ls=dashes, zorder=3)
        axis.plot(x[-1:], y[-1:], 's' if name == 'fixed' else 'o', color=colour, ms=8, mec=SURFACE, mew=2, zorder=4)
        ends.append([y[-1], x[-1], f'{name} {100*y[-1]:.0f}%'])
    ends.sort()
    apart = (high/low)**.13
    if len(ends) == 2 and abs(ends[1][1]-ends[0][1]) < .25*film.most and ends[1][0]/ends[0][0] < apart:
        middle = np.sqrt(ends[0][0]*ends[1][0])
        ends[0][0], ends[1][0] = middle/np.sqrt(apart), middle*np.sqrt(apart)
    for height, x, words in ends:
        axis.text(x+.02*film.most, height, words if len(ends) == 2 else words.split()[-1], fontsize=13, fontweight='bold', color=INK, va='center')


def chart_unsure(axis, film, now):
    """The unsure area of the settled shapes: the rule at 3, 4, 5 and 6 pairs, the fixed side at its end."""
    axis.set_facecolor(SURFACE)
    for side in ('top', 'right', 'left'):
        axis.spines[side].set_visible(False)
    axis.spines['bottom'].set_color(SPINE)
    low, high = .75*min(film.unsure), 1.25*max(film.unsure)
    counts = [stage.n for stage in film.stages]
    axis.set_xlim(counts[0]-.5, counts[-1]+1.9), axis.set_ylim(low, high), axis.set_xticks(counts)
    ticks = [v for v in (.1, .2, .3, .4, .5, .6, .8, 1.) if low < v < high]
    axis.set_yticks(ticks), axis.set_yticklabels([f'{100*v:.0f}%' for v in ticks])
    axis.grid(axis='y', color=SPINE, lw=.8, alpha=.6), axis.set_axisbelow(True)
    axis.tick_params(colors=MUTED, labelsize=12, length=0)
    axis.set_xlabel('sensor pairs in the fit', fontsize=12, color=MUTED)
    axis.text(0, 1.27, 'Area still unsure', transform=axis.transAxes, fontsize=15, fontweight='bold', color=INK)
    axis.text(0, 1.13, 'share of the true area, for settled shapes only', transform=axis.transAxes, fontsize=12, color=MUTED)
    have = sorted(k for k, when in film.settled.items() if when <= now.t and film.only != 'fixed')
    ends = []
    if have:
        x, y = [counts[k] for k in have], [film.unsure[1+k] for k in have]
        axis.plot(x, y, color=BLUE, lw=2.2, zorder=3), axis.plot(x, y, 'o', color=BLUE, ms=8, mec=SURFACE, mew=2, zorder=4)
        ends.append([y[-1], x[-1], f'rule {100*y[-1]:.0f}%'])
    if now.t >= film.fixed_settled and now.kind != 'intro' and film.only != 'rule':
        axis.plot([counts[-1]], [film.unsure[0]], 's', color=GREY, ms=9, mec=SURFACE, mew=2, zorder=4)
        ends.append([film.unsure[0], counts[-1], f'fixed {100*film.unsure[0]:.0f}%'])
    ends.sort()
    if len(ends) == 2 and ends[0][1] == ends[1][1] and ends[1][0]-ends[0][0] < .12*(high-low):
        middle = (ends[0][0]+ends[1][0])/2
        ends[0][0], ends[1][0] = middle-.06*(high-low), middle+.06*(high-low)
    for height, x, words in ends:
        if words.startswith('rule') and x < counts[-1]:                                  # the next count's place stays free for the fixed side
            axis.text(x, height-.09*(high-low), words, fontsize=13, fontweight='bold', color=INK, va='top', ha='center')
        else:
            axis.text(x+.18, height, words, fontsize=13, fontweight='bold', color=INK, va='center')


def frame(figure, film, t):
    figure.clear()
    now, only = film.now(t), film.only
    title = {None: 'Six fixed pairs in one optimisation, against three pairs and then our rule, with noise',
             'fixed': 'Six fixed, evenly spaced pairs in one optimisation, with noise', 'rule': 'Three pairs, then our rule adds a pair when the shape has settled, with noise'}[only]
    figure.text(.035, .945, title, fontsize=26, fontweight='bold', color=INK)
    stage = film.stages[now.stage]
    right = 'The shape' if only else 'The shape on the right'
    if now.kind == 'intro':
        says = {None: 'Both sides start from a circle. Left: all six pairs are measured. Right: the first three pairs.',
                'fixed': 'The fit starts from a circle. All six pairs are measured before it starts.', 'rule': 'The fit starts from a circle. The first three pairs are measured before it starts.'}[only]
    elif now.kind == 'add':
        says = f"{right} has settled on {film.stages[now.part[2]-1].n} pairs. The rule picks pair {film.stages[now.part[2]].n}" + ('.' if only else '; nothing is added on the left.')
    elif now.kind == 'stuck':
        says = f"{'With' if only else 'Right, with'} pair {stage.n}: the fit cannot move. Every step it tries from this shape is refused."
    elif now.kind == 'end':
        says = ('The shape has settled. ' if only else 'Both have settled. ') + 'One shape is an example and no evidence about the average.'
    elif now.stage == 0:
        says = 'Time is the optimisation: every tick is one step of ' + ('the fit.' if only else 'each fit.') + ' Nothing is added while a fit runs.'
    else:
        says = f"{'The' if only else 'Right: the'} fit goes on from the shape it has, now on all {stage.n} pairs together."
    figure.text(.035, .903, says, fontsize=18, color=MUTED)

    if only != 'rule':                                               # --- the fixed side
        dx = .2425 if only else 0.
        fixed_tick = min(now.tick, len(film.fixed.q)-1)
        q, done = film.along(film.fixed.q, fixed_tick), now.tick >= len(film.fixed.q)-1 and now.kind != 'intro'
        shown = ease((t-film.fixed_settled)/MAP_IN)*film.fixed_map if done else np.zeros((CELLS, CELLS))
        figure.text(.035+dx, .845, 'Fixed, evenly spaced', fontsize=23, fontweight='bold', color=INK)
        figure.text(.035+dx, .815, 'all six pairs are measured before the start; one optimisation, nothing added', fontsize=14.5, color=MUTED)
        ring = figure.add_axes([.027+dx, .385, .24, .4267])
        middle, extent = ring_view(ring, film.fixed, 6, 1., 0., 1., True, shown, S.state(q), 34.5, False)
        near = figure.add_axes([.275+dx, .413, .21, .3733])
        close_up(near, film.fixed, 6, 1., shown, S.state(q), middle, extent, False)
        for axis in (ring, near):
            axis.plot(*curve(S.state(film.fixed.q[0])), color='white', lw=1.1, ls=(0, (1, 2)), alpha=.8, zorder=3)
        status = (f"settled after {len(film.fixed.q)-1} steps: misfit {film.fixed.end['M']:.0f}, its 95% line {film.fixed.end['line95']:.0f}" if done
                  else f'step {int(fixed_tick)}: misfit {film.along(film.fixed.M, fixed_tick):,.0f}')
        figure.text(.035+dx, .357, f'6 pairs, {status}', fontsize=15, color=INK)

    if only != 'fixed':                                              # --- the rule's side
        dx = -.2425 if only else 0.
        q, misfit, _, steps = film.rule_state(now)
        shown = film.rule_map(t)
        figure.text(.52+dx, .845, 'Our rule', fontsize=23, fontweight='bold', color=INK)
        figure.text(.52+dx, .815, 'three pairs are measured before the start; a pair is added when the shape has settled', fontsize=14.5, color=MUTED)
        ring = figure.add_axes([.512+dx, .385, .24, .4267])
        middle, extent = ring_view(ring, film.rule, stage.n, now.placed, 0., 1., now.stage == 0, shown, S.state(q), 34.5, False)
        near = figure.add_axes([.76+dx, .413, .21, .3733])
        close_up(near, film.rule, stage.n, 1., shown, S.state(q), middle, extent, False)
        for axis in (ring, near):
            axis.plot(*curve(S.state(film.stages[0].q[0])), color='white', lw=1.1, ls=(0, (1, 2)), alpha=.8, zorder=3)
        own = now.tick-film.bounds[now.stage]
        if now.kind == 'intro':
            status = f'step 0: misfit {misfit:,.0f}'
        elif now.kind == 'add' and now.inside >= PLACE_AT:
            status = f'pair {stage.n} added: misfit {misfit:.0f}'
        elif stage.steps == 0 and now.kind != 'add':
            status = f"the fit cannot move: misfit {stage.end['M']:.0f}, its 95% line {stage.end['line95']:.0f}"
        elif own >= stage.steps or now.kind in ('add', 'end'):
            status = f"settled after {int(steps)} steps in all: misfit {misfit:.0f}, its 95% line {stage.end['line95']:.0f}"
        else:
            status = f'step {int(steps)}: misfit {misfit:,.0f}'
        figure.text(.52+dx, .357, f'{stage.n} pairs, {status}', fontsize=15, color=INK)

    chart_steps(figure.add_axes([.065, .1, .3, .15]), film, now)
    chart_unsure(figure.add_axes([.44, .1, .19, .15]), film, now)
    key = figure.add_axes([.69, .095, .29, .23]); clean(key); key.patch.set_alpha(0); key.set_xlim(0, 29), key.set_ylim(0, 23)
    key.plot([.3, 2.7], [21, 21], color=AMBER, lw=4), key.text(3.6, 21, 'our guess', fontsize=14, va='center', color=INK)
    key.plot([.3, 2.7], [17.6, 17.6], color=INK, lw=2.4, ls=(0, (4, 3))), key.text(3.6, 17.6, 'true shape', fontsize=14, va='center', color=INK)
    key.plot([.3, 2.7], [14.2, 14.2], color=MUTED, lw=1.6, ls=(0, (1, 2))), key.text(3.6, 14.2, 'start circle', fontsize=14, va='center', color=INK)
    key.plot([14.5], [21], 'o', ms=11, color=ORANGE), key.text(15.8, 21, 'transmitter', fontsize=14, va='center', color=INK)
    key.plot([14.5], [17.6], 's', ms=10, color=GREEN), key.text(15.8, 17.6, 'receiver', fontsize=14, va='center', color=INK)
    if only != 'fixed':
        key.plot([14.1], [14.2], 'o', ms=12, color=ORANGE, mec=INK, mew=1.6), key.plot([15.3], [14.2], 's', ms=11, color=GREEN, mec=INK, mew=1.6)
        key.text(16.6, 14.2, 'newest pair', fontsize=14, va='center', color=INK)
    bar = figure.add_axes([.693, .175, .2, .02]); clean(bar); bar.imshow(np.linspace(0, 1, 256)[None], aspect='auto', cmap=RAMP)
    for x, words, ha in ((0, 'surely outside', 'left'), (.5, 'unsure', 'center'), (1, 'surely inside', 'right')):
        figure.text(.693+.2*x, .153, words, fontsize=12.5, color=MUTED, ha=ha, va='center')
    figure.text(.693, .118, 'One shape: an example,', fontsize=14, color=INK, fontweight='bold')
    figure.text(.693, .093, 'no evidence about the average.', fontsize=14, color=INK, fontweight='bold')
    starts = {None: f"Both sides start from the same {film.starts} circles; shown is the fit of the circle that ends at the lowest misfit on that side's own pairs.",
              'fixed': f'The fit starts from each of {film.starts} circles; shown is the one that ends at the lowest misfit.',
              'rule': f'The fit of three pairs starts from each of {film.starts} circles; shown is the one that ends at the lowest misfit.'}[only]
    goes_on = '' if only == 'fixed' else ('After' if only else 'Right: after') + ' three pairs the fit goes on from the shape it has. '
    figure.text(.035, .012, f'Simulated data with noise, test shape {film.seed}. {starts}\n{goes_on}Unsure: 5% to 95% of 200 refits from circles, with fresh noise, cover the point; settled shapes only. '
                'One shape is an example and no evidence about the average.', fontsize=11.5, color=MUTED, linespacing=1.35)


def render(work):
    frames, path, still, only = work
    film = Film(only=only)
    figure = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                                                '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-threads', '1', '-pix_fmt', 'yuv420p', str(path)], stdin=subprocess.PIPE)
    for at in frames:
        frame(figure, film, at/FPS)
        if still:
            figure.savefig(path/f"still_six_{only or 'both'}_{at/FPS:05.1f}.png", facecolor=SURFACE)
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
    parser.add_argument('--workers', type=int, default=12)
    parser.add_argument('--stills', nargs='*', type=float)
    parser.add_argument('--work', required=True, help='a folder for the parts and the stills')
    parser.add_argument('--only', choices=('fixed', 'rule'), help='one side alone')
    args = parser.parse_args()
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    film = Film(only=args.only)                                              # makes the maps once, before the workers start
    print('parts', [(part[0], round(part[1], 1)) for part in film.parts], f'{film.length:.1f} s')
    print('unsure: fixed', round(film.unsure[0], 3), 'rule', np.round(film.unsure[1:], 3), 'settled at', {k: round(v, 1) for k, v in film.settled.items()}, 'fixed', round(film.fixed_settled, 1))
    if args.stills:
        jobs = [([round(t*FPS)], work, True, args.only) for t in args.stills]
    else:
        parts = np.array_split(np.arange(round(film.length*FPS)), args.workers)
        jobs = [(part.tolist(), work/f"part_six_{args.only or 'both'}_{k:02d}.mp4", False, args.only) for k, part in enumerate(parts)]
    with ProcessPoolExecutor(args.workers) as pool:
        done = list(pool.map(render, jobs))
    if not args.stills:
        listing = work/f"parts_six_{args.only or 'both'}.txt"
        listing.write_text(''.join(f"file '{Path(p).resolve()}'\n" for p in done))
        FIGURES.mkdir(parents=True, exist_ok=True)
        out = FIGURES/{None: 'six_at_once_against_rule_with_noise.mp4', 'fixed': 'six_at_once_fixed_side_with_noise.mp4', 'rule': 'three_then_rule_side_with_noise.mp4'}[args.only]
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing), '-c', 'copy', '-movflags', '+faststart', str(out)], check=True)
        print(out, f'{film.length:.0f} s')


if __name__ == '__main__':
    main()
