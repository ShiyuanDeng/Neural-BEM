"""The standard film for the overnight rod result: fixed pairs (arm P, left) against matched choices (arm X, right), on real readings.

Left is the fixed path of activity 50, right the full online path of activity 51. Both use the same fit and the same first three links.
``prepare`` reads the frozen records and stops at the first difference: hashes, links, joined stages, falling cost, clocks, picks that were
available and scored best, the three area errors at six links, and the withheld errors from the saved predictions. No fit, no choice and
no field solve is run. Rings, sensors and the opening are those of ``video_measured_rod``.

Every outline drawn is a recorded one: the start, three warm-up steps, and each accepted step after them. Times were saved per stage, so the
clocks move when a stage ends. The loss is the saved cost at each recorded step, per reading, times the squared working scale of 20%: the
squared gap to the readings as a share of their size, plus the price for detail in the outline and for the fitted field factor.

The score map tells three kinds of cell apart: a score above zero, a score of exactly zero, and no score at all (never measured, used or
withheld). This rule gives a score above zero only to links whose sensors stand as far apart as those of a link in use.

The last scenes compare one and the same final outline with the 15 mm rod at three places: the published one, which stays the main measure,
the centre estimated earlier from all readings, and the centre of the outline itself, which tests size and shape only.

    export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
    python -m experiments.choose_next_pair.video_matched_rod prepare --work <folder>
    python -m experiments.choose_next_pair.video_matched_rod render --work <folder> [--stills 6 29] [--out <page folder>]
    python -m experiments.choose_next_pair.video_matched_rod page --work <folder> --out <page folder>
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from . import video_measured_rod as M, video_paired_and_mixed as V
from .video_grid_and_free import AMBER, BLUE, FPS, GREEN, HIGH, INK, MUTED, NOW, ORANGE, SPINE, SURFACE, WIDE, px

RESULTS = Path('results/active_sensing')
FIXED, ONLINE, CHECKS, OLD = (RESULTS/v for v in ('2026-12-31_check_rod_phase_and_position', '2026-12-31_test_matched_phase_choices',
                                                  '2026-12-31_count_shared_error_once', '2026-12-30_recover_fresnel_rod'))
ARMS, PATHS, COUNTS = dict(P='Fixed pairs', X='Our rule'), dict(P=FIXED/'fixed', X=ONLINE/'full/online'), (3, 4, 5, 6)
INTRO, PLACES = ('sites', 'fire', 'count'), ('published', 'estimated', 'shape')
SCENES = ([('sites', 0, 1.7)]+[('fire', k, 1.3) for k in (1, 2, 3)]+[('count', 0, 2.4), ('start', 0, 2.2), ('warm', 0, 2.7), ('three', 0, 4.4)]
          + [scene for n in COUNTS[1:] for scene in (('choose', n, 4.4), ('pair', n, 5.))]+[('end', 0, 3.6), ('place', 1, 3.8), ('place', 2, 4.6), ('place', 3, 5.)])
STARTS = np.append(0, np.cumsum([s[2] for s in SCENES]))
STEP, LAST = dict(warm=.5, three=.3, pair=.3), dict(warm=1.6, three=2.6, pair=3.2)   # seconds between two recorded shapes, and when the last one appears
POINTS = 1024
MISSING, ADDED, ZERO = '#8dbcf0', '#f0a3c1', '#d9dce1'
RAMP = ['#9cc4f2', '#5f9fe4', '#1f63b8', '#0a2f63']
TIMES = 10000                                                         # the clocks count in 1/10000 s
percent, two = lambda v: f'{100*v:.1f}%', lambda v: f'{100*v:.2f}%'
deg = lambda v: f'{round(v) % 360}°'
words = lambda pair: f'{deg(pair[0])} → {deg(pair[1])}'
places = lambda centre, estimate: dict(published=(0., 30.), estimated=estimate, shape=centre)


# --- data -------------------------------------------------------------------------------------------------------------
def prepare(work):
    import shapely
    from bem_inverse.io import digest, read
    from . import matched_rod
    P, F, R, W = matched_rod.P, matched_rod.F, matched_rod.R, matched_rod.W

    def check(good, what):
        if not good:
            raise ValueError(what)

    near = lambda a, b, what, rtol=1e-9, atol=1e-12: check(np.allclose(a, b, rtol=rtol, atol=atol), f'{what}: {a} now and {b} saved')
    for folder in (FIXED, ONLINE, CHECKS):                               # every frozen record, then the files both paths started from
        for name, value in read(folder/'closed.json')['sha256'].items():
            check(digest(folder/name) == value, f'{folder/name} changed')
    warm, held = R.prior_read(OLD/'fits/shared_3.json')['stages'][0], read(OLD/'heldout.json')
    start, estimate = read(FIXED/'start.json'), read(ONLINE/'scoring.json')['estimated_mm']
    check(read(ONLINE/'full/start.json') == start, 'The two sides start differently.')
    circle = read(M.CIRCLE)['least_squares']['from_nominal']
    near([circle['end']['x_mm'], circle['end']['y_mm']], estimate, 'the estimated centre')
    seen = F.unpack(held['values'])
    check(tuple(map(tuple, held['keys'])) == F.HELD if 'keys' in held else seen.shape == (5, len(F.HELD)), 'other withheld links')

    turn = 2*np.pi*np.arange(65536)/65536
    disk = {k: shapely.Polygon(np.column_stack((c[0]+15*np.cos(turn), c[1]+15*np.sin(turn)))) for k, c in dict(published=(0, 30), estimated=estimate).items()}

    def outline(x, count):
        """The recorded radial outline in mm: centre, radius, and eight departures from a circle."""
        t = 2*np.pi*np.arange(count)/count
        radius = x[2]+sum(a*np.cos(k*t)+b*np.sin(k*t) for k, (a, b) in enumerate(np.reshape(x[4:12], (-1, 2)), 2))
        check(radius.min() > 0, 'an outline crosses itself')              # one radius above zero for each direction: it cannot cross itself
        return 400*(x[0]+1j*x[1]+radius*np.exp(1j*t)), 400*radius

    def measure(x, eps):
        z, radius = outline(x, 65536)
        shape = shapely.Polygon(np.column_stack((z.real, z.imag)))
        middle = (shape.centroid.x, shape.centroid.y)
        errors = {}
        for name, solid in dict(disk, shape=shapely.affinity.translate(disk['published'], middle[0], middle[1]-30)).items():
            errors[name] = dict(missing=solid.difference(shape).area/solid.area, added=shape.difference(solid).area/solid.area)
            errors[name]['error'] = errors[name]['missing']+errors[name]['added']
        even = np.sqrt(shape.area/np.pi)
        return dict(centre=middle, radius=even, permittivity=eps, bumps=float(abs(radius-400*x[2]).max()), **errors)

    arrays, facts, scale = {}, {}, F.WORKING_SCALE**2
    for arm, folder in PATHS.items():
        done, scored = read(folder/'return.json'), read((FIXED if arm == 'P' else ONLINE)/'results.json')['fixed' if arm == 'P' else 'full/online']
        states, stages, picks, clock = [], [], {}, [['start', 0, 0., 0., 0]]

        def keep(x, eps, loss, links):
            arrays[f'{arm}_{len(states)}'] = outline(x, POINTS)[0]
            gain = 1. if len(x) < 14 else 1+x[12]+1j*(x[13]+sum(x[14:]))     # one separation in use, so one phase of its own at most
            states.append(dict(measure(x, eps), loss=loss, links=links, gain=abs(gain), turn=float(np.rad2deg(np.angle(gain)))))

        for frame in warm['frames']:
            z = np.array(frame['xy_mm']) @ [1, 1j]
            z = z[:-1] if np.isclose(z[0], z[-1]) else z
            x = np.r_[z.mean().real/400, z.mean().imag/400, abs(z-z.mean()).mean()/400, 0, np.zeros(8)]
            near(abs(z-z.mean()), 400*x[2], 'a warm-up shape is no circle', 1e-9)
            keep(x, frame['permittivity'], frame['loss'], 3)
        fitting, choosing, count = start['warmup_seconds'], 0., start['warmup_steps']
        check(count == warm['steps'] == len(warm['frames'])-1 and fitting == warm['seconds'], 'another warm-up')
        clock.append(['warm', 0, fitting, choosing, count])
        fitting += start['transfer_seconds']
        near(400*np.array(start['q'][:3]), [*states[-1]['centre'], states[-1]['radius']], 'the end of the warm-up', 1e-6)
        x, past = P.Phase().initial(np.array(start['q'])), []
        for n, stage in zip(COUNTS, done['stages']):
            fit, seat = read(Path(stage['file'])), read(folder/f'obs_{n}.json')
            keys = [tuple(k) for k in fit['keys']]
            check(keys[:len(past)] == past and len(set(keys)) == n and keys == [tuple(k) for k in seat['keys']], f'{arm} {n}: other links')
            check(set(keys) <= set(F.POOL) and keys[:3] == list(F.START), f'{arm} {n}: a withheld link, or another start')
            if n > 3:
                if arm == 'X':
                    pick = read(folder/f'choice_{n}.json')
                    options, gains = [tuple(k) for k in pick['candidates']], np.array(pick['gains'])
                    check(set(options) == set(F.POOL)-set(past) and [tuple(k) for k in pick['keys']] == past, f'{n}: other links were scored')
                    near(pick['x'], x, 'the shape that was scored')
                    check(tuple(pick['reveal'][0]) == keys[-1] == options[int(gains.argmax())] and pick['gain'] == gains.max(), f'{n}: the pick is not the best')
                    same = np.array([(5*(r-1)-10*(t-1)) % 360 == 120 for t, r in options])
                    check(np.array_equal(gains > 0, same) and np.all(gains[~same] == 0) and same.sum() == pick['matched'], f'{n}: scores above zero elsewhere')
                    sheet = np.full((36, 72), np.nan)
                    for (t, r), v in zip(options, gains):
                        sheet[t-1, r-1] = v
                    arrays[f'scores_{n}'] = sheet
                    choosing += pick['seconds']
                    picks[n] = dict(pair=[10*(keys[-1][0]-1), 5*(keys[-1][1]-1)], best=pick['gain'], least=float(gains[same].min()), above=int(same.sum()),
                                    zero=int((~same).sum()), open=len(options), doubt=max(pick['baseline']), seconds=pick['seconds'])
                else:
                    check(keys[-1] == F.PRESET[n-4], f'{n}: not the fixed link')
                clock.append(['choose', n, fitting, choosing, count])
            near(fit['start'], x, f'{arm} {n}: it does not start where the last stage ended', 0, 0)
            steps = [t for t in fit['trials'] if t['rejected'] is None]
            costs = [fit['start_cost']]+[t['cost'] for t in steps]
            check(len(steps) == fit['steps'] and np.all(np.diff(costs) < 0) and costs[-1] == fit['cost'] and fit['settled'] and fit['valid'], f'{arm} {n}: not a settled fit')
            model, values = P.Phase(), 10*n
            model.set_width(fit['width']['width'])
            unit = lambda cost: float(scale*cost/values)
            for t in steps:
                y = np.array(t['x'])
                keep(y, float(F.eps(model.lift@y)), unit(t['cost']), n)
            x = np.array(fit['x'])
            near(np.array(steps[-1]['x']), x, 'the last step', 0, 0)
            near(1000*F.outline(model.lift@x, POINTS), arrays[f'{arm}_{len(states)-1}'], 'the outline', 0, 1e-9)
            price = np.sum((model.slope@x)**2)                           # the saved cost is the gap to the readings plus this price
            near(values*fit['relative_errors'][0]**2/scale+price, fit['cost'], 'the cost', 1e-6)
            fitting, count = fitting+fit['seconds'], count+fit['steps']
            near([fitting, choosing], [stage['fit_s'], stage['choice_s']], 'the clocks'), check(count == stage['steps'], 'the iterations')
            stages.append(dict(links=n, start=unit(costs[0]), end=unit(costs[-1]), price=unit(price), steps=len(steps), tries=len(fit['trials']), off=fit['relative_errors'][1], first=len(states)-len(steps), last=len(states)-1))
            clock.append(['three' if n == 3 else 'pair', 0 if n == 3 else n, fitting, choosing, count])
            past = keys
        end = states[-1]
        for name in PLACES:
            near([end[name]['missing'], end[name]['added'], end[name]['error']], [scored[name][k] for k in ('missing', 'excess', 'error')], name, 0, 2e-6)
        near([*end['centre'], end['radius'], end['permittivity']], [*scored['centroid_mm'], scored['radius_mm'], scored['permittivity']], 'the final rod', 1e-6)
        told, off = read(folder/'predictions.json'), {}
        check([tuple(k) for k in told['keys']] == list(F.HELD), 'other withheld links')
        for name in ('predicted', 'physical_predicted'):
            each = np.linalg.norm(F.unpack(told[name])-seen, axis=1)/np.linalg.norm(seen, axis=1)
            off[name] = [float(np.sqrt(np.mean(each**2))), [float(v) for v in each]]
        near(off['predicted'][0], scored['withheld'], 'the withheld error'), near(off['predicted'][1], scored['by_frequency'], 'the withheld error by frequency')
        near(off['physical_predicted'][0], scored['physical_predicted'], 'the withheld error without the factor')
        use = [(t-1, r-1) for t, r in past]
        at = [(float(F.TX_DEG[t]), float(F.RX_DEG[r])) for t, r in use]
        facts[arm] = dict(states=states, stages=stages, picks=picks, clock=clock, measured=[(10*t, 5*r) for t, r in use],
                          stations=[(at[k][0], at[(k-1) % 3][1]) for k in range(3)]+at[3:], links={n: M.LINKS+[(k, k) for k in range(3, n)] for n in COUNTS},
                          withheld=off['predicted'][0], each=off['predicted'][1], bare=off['physical_predicted'][0])
        print(f"{ARMS[arm]}: {len(states)} recorded shapes, area error {' / '.join(two(end[k]['error']) for k in PLACES)}, withheld {two(off['predicted'][0])}, "
              f"fit {fitting:.4f} s, choosing {choosing:.4f} s, {count} iterations")
    for k in range(10):                                                  # one fit on the same three links, charged to both sides
        np.testing.assert_array_equal(arrays[f'P_{k}'], arrays[f'X_{k}'])

    # For the page: the repeats, the links left out one by one, the positions, and every version scored overnight.
    repeats = {name: read(ONLINE/'results.json')[f'{name}/online'] for name in ('full', 'even_tx', 'odd_tx')} | dict(fixed=read(FIXED/'results.json')['fixed'])
    added = {name: [[10*(t-1), 5*(r-1)] for t, r in read(ONLINE/name/'online/return.json')['keys'][3:]] for name in ('full', 'even_tx', 'odd_tx')}
    left_out = read(CHECKS/'deletions.json')
    check(left_out['source'] == str(ONLINE) and all(v['settled'] for row in left_out['results'].values() for v in row), 'other deletion checks')
    tried = []
    for number, folder, names in ((46, 'recover_coarse_rod', ('radial_online', 'radial_fixed')), (48, 'separate_shared_field_error', ('online', 'fixed')),
                                  (49, 'stabilize_rod_outline', ('inferred_online', 'inferred_fixed')), (50, 'check_rod_phase_and_position', ('online', 'fixed')),
                                  (51, 'test_matched_phase_choices', ('full/online', None)), (52, 'target_observed_link_influence', ('full/online', None)),
                                  (53, 'separate_rod_size_and_material', ('full/online', None)), (54, 'protect_position_and_size', ('full/online', None)),
                                  (55, 'count_shared_error_once', ('full/online', 'control/fixed'))):
        rows = read(RESULTS/f'2026-12-31_{folder}'/'results.json')
        tried.append([number]+[None if name is None else [rows[name][k]['error'] for k in PLACES]+[rows[name]['withheld']] for name in names])
    half = lambda d: d/30
    apart = lambda d: 2-4/np.pi*(np.arccos(half(d))-half(d)*np.sqrt(1-half(d)**2))   # two equal 15 mm disks, d mm apart
    phase = read(FIXED/'phase_position.json')['all_frequencies']['mm']
    top = dict(ghz=F.GHZ, estimated=estimate, all_radius=circle['end']['radius_mm'], phase=phase, held=len(F.HELD), apart={a: float(apart(np.hypot(facts[a]['states'][-1]['centre'][0], facts[a]['states'][-1]['centre'][1]-30))) for a in ARMS},
               papers=float(apart(2.)), repeats={k: dict(places=[v[p]['error'] for p in PLACES], radius=v['radius_mm'], withheld=v['withheld'], added=added.get(k)) for k, v in repeats.items()},
               deletions={k.split('/')[0]: [[v['centre_shift_mm'], v['area_disagreement'], v['radius_change_mm']] for v in row] for k, row in left_out['results'].items()}, tried=tried)
    work.mkdir(parents=True, exist_ok=True)
    arrays |= {'at_'+k: np.array(c[0]+1j*c[1]+15*np.exp(1j*turn[::65536//POINTS])) for k, c in dict(published=(0, 30), estimated=estimate).items()}
    np.savez_compressed(work/'rod.npz', **arrays, truth=arrays['at_published']/10)
    (work/'facts.json').write_text(json.dumps(dict(facts, top=top), indent=1))


# --- time -------------------------------------------------------------------------------------------------------------
def moment(t):
    """(scene, index, progress). The last entry counts the recorded shapes still to come in this stage, 0 once the stage has ended."""
    k = min(int(np.searchsorted(STARTS, t, 'right'))-1, len(SCENES)-1)
    (name, index, _), s = SCENES[k], round(t-STARTS[k], 6)
    ease, part = V.ease, V.part
    if name in STEP:
        to_come = max(0, int(np.ceil(round((LAST[name]-s)/STEP[name], 6))))
        begun = ease((s-.2)/.3) if name != 'pair' else ease((s-1.5)/.3)
        return name, index, (ease(s/.4), part(s, .4, 1.4) if name == 'pair' else 1., 0., begun, to_come)
    if name == 'choose':
        return name, index, (ease(s/.7), ease((s-2.1)/.5), 0., 0., 0)
    if name == 'place':
        return name, index, (ease(s/.5), 0., 0., 0., 0)
    early = {'sites': (ease(s/.4), ease((s-.3)/.4), ease((s-.6)/.4), 0., 0), 'fire': (part(s, .05, 1.2), 0., 0., 0., 0), 'count': (ease(s/.5), 0., 0., 0., 0)}
    return name, index, early.get(name, (0., 0., 0., 0., 0))


def clock_frames():
    """The first frame that shows each step of the clocks as done, as the film's own code decides it."""
    first = {('start', 0): 0}
    for k in range(round(STARTS[-1]*FPS)):
        name, index, p = moment(k/FPS)
        if name in STEP and p[4] == 0 or name == 'choose' and p[1] > 0:
            first.setdefault((name, index), k)
    return first


def page(work, out):
    """The numbers behind the page, ``data.js``, and its clocks, ``runtime.js`` and ``runtime.css``."""
    from .show_runtime import VIEW
    facts, z = json.loads((work/'facts.json').read_text()), np.load(work/'rod.npz')
    short = lambda v: float(f'{v:.6g}') if isinstance(v, float) else [short(x) for x in v] if isinstance(v, list) else {k: short(x) for k, x in v.items()} if isinstance(v, dict) else v
    film = {a: {k: facts[a][k] for k in ('states', 'stages', 'picks', 'measured', 'withheld', 'each', 'bare')} for a in ARMS}
    for a in ARMS:
        film[a]['shape'] = [[round(v.real, 3), round(v.imag, 3)] for v in z[f"{a}_{len(facts[a]['states'])-1}"][::POINTS//128]]
    times = dict(length=round(float(STARTS[-1]), 2), scenes=[[name, k, round(float(t), 2)] for (name, k, _), t in zip(SCENES, STARTS)])
    out.mkdir(parents=True, exist_ok=True)
    (out/'data.js').write_text('const DATA='+json.dumps(short(dict(times=times, top=facts['top'], film=film)), separators=(',', ':'), ensure_ascii=False)+';\n')
    first, sides = clock_frames(), []
    for a in ARMS:
        steps = [[*s[:2], round(TIMES*s[2]), round(TIMES*s[3]), s[4]] for s in facts[a]['clock']]
        if [s[:2] for s in steps] != [list(v) for v in first]:
            raise ValueError('The film shows other steps than the clock.')
        sides.append(dict(name=ARMS[a], steps=steps)|(dict(preset=True) if a == 'P' else {}))
    data = dict(films=dict(rod=dict(at=[round(k/FPS, 4) for k in first.values()], sides=sides)), ghz=[f'{v:g}' for v in facts['top']['ghz']], spare=0, per=TIMES,
                poster=round(float(STARTS[[s[:2] for s in SCENES].index(('choose', 4))]+3.6), 3))
    (out/'runtime.js').write_text('// Written by experiments/choose_next_pair/video_matched_rod.py. Steps: name, index, then so far: 1/10000 s fitting, 1/10000 s choosing, iterations.\n'
                                  'const RUNTIME='+json.dumps(data, separators=(',', ':'))+';\n'+(VIEW/'runtime.js').read_text())
    (out/'runtime.css').write_text((VIEW/'runtime.css').read_text())


# --- drawing ----------------------------------------------------------------------------------------------------------
class Film:
    def __init__(self, work):
        self.data, self.facts = dict(np.load(work/'rod.npz')), json.loads((work/'facts.json').read_text())
        self.top = self.facts['top']
        self.places = {a: places(self.facts[a]['states'][-1]['centre'], self.top['estimated']) for a in ARMS}
        losses = [s['loss'] for a in ARMS for s in self.facts[a]['states']]
        self.span = 10.**np.floor(np.log10(min(losses))), 1.5*max(losses)


def heading(film, scene, k, p):
    """Title and the line under it."""
    P, X = film.facts['P'], film.facts['X']
    end = lambda f, n: f['states'][f['stages'][n-3]['last']]
    both = lambda name, n=6: f"{percent(end(P, n)[name]['error'])} against {percent(end(X, n)[name]['error'])}"
    if scene == 'sites':
        return 'Measured rod: the same three sites to start', 'Each site holds a transmitter and a receiver. Top right is the sensor grid: transmitters across, receivers up. A filled cell is a link heard.'
    if scene == 'fire':
        return f'Measured rod: transmitter {k} sends', f'On both sides only receiver {k%3+1}, a third of the way round, listens. Each link fills one cell.'
    if scene == 'count':
        return 'Measured rod: the same 3 links on each side', 'Real readings from the laboratory, the same on both sides. Any difference later comes from where pairs 4 to 6 stand.'
    if scene == 'start':
        return 'Measured rod: one start', 'Both sides start from the same centred circle, radius 26 mm, permittivity 2. The score of the new link takes the place of the grid.'
    if scene == 'warm':
        return 'Measured rod: warm-up at 2 GHz', 'The warm-up moves only the centre, the radius and the material. Each recorded step is shown.'
    if scene == 'three':
        if p[4] == 0:
            return 'Measured rod: three links, all five frequencies', f"Settled after {P['stages'][0]['steps']} steps, the same fit on both sides. It is already {percent(end(P, 3)['published']['error'])} off the published place, and hardly moves again."
        return 'Measured rod: three links, all five frequencies', 'Now 2 to 6 GHz together. The outline may leave the circle, at a price, and one factor on the predicted field is fitted too.'
    if scene == 'choose':
        title = f'Measured rod: pair {k}, fixed on the left, chosen on the right'
        q = X['picks'][str(k)]
        if p[1] == 0:
            return title, f"No new reading yet. The right fit scores all {q['open']:,} unused links: {q['above']} get a score above zero, all others exactly zero."
        return title, f"Left: {words(P['measured'][k-1])}, fixed in advance. Right: {words(X['measured'][k-1])}, the best score."
    if scene == 'pair':
        title = f'Measured rod: adding pair {k}'
        if p[4] == 0:
            return title, f"Both fits settled. Area error, published place: {both('published', k)}. Same outlines, estimated centre: {both('estimated', k)}."
        return title, f'Now the reading is opened. On each side, transmitter {k} sends and only receiver {k} listens.' if p[3] == 0 else 'Go on from the outline on screen, with no restart. Each recorded step is shown.'
    if scene == 'end':
        return 'Measured rod: six links each', f"Area error from the published place: {both('published')}. The 5% goal is missed. Withheld links: {two(P['withheld'])} against {two(X['withheld'])}."
    return 'Measured rod: the same outline, compared with three places', {
        1: f"Published place, the main measure: {both('published')}. The fitted centres lie {np.hypot(end(P, 6)['centre'][0], end(P, 6)['centre'][1]-30):.1f} and {np.hypot(end(X, 6)['centre'][0], end(X, 6)['centre'][1]-30):.1f} mm away from it.",
        2: f"Rod moved to the centre estimated earlier from all readings, the withheld ones too: {both('estimated')}. The outlines have not moved.",
        3: f"Rod centred on each fit, which tests size and shape only: {both('shape')}. So nearly all of the 35% is place. Which place is right is not settled."}[k]


def frame(figure, film, state):
    import matplotlib.pyplot as plt
    figure.clear()
    scene, index, p = state
    place = lambda x, y, w, h: figure.add_axes([x/WIDE, y/HIGH, w/WIDE, h/HIGH])
    say = lambda x, y, text, size, **k: figure.text(x/WIDE, y/HIGH, text, fontsize=px(size), **{**dict(color=INK, va='baseline'), **k})
    title, line = heading(film, scene, index, p)
    say(28, 956, title, 30, fontweight='bold')
    say(28, 925, line, 20, color=MUTED)
    say(1572, 958, 'measured data · nodal solver · one rod, no ranking', 17, color=MUTED, ha='right')
    for arm, left in zip(ARMS, (0, WIDE//2)):
        half = Half(film, arm, left, state, place, say, plt)
        half.ring()
        if scene in INTRO:
            half.matrix(), half.who_hears_whom()
            continue
        half.scores(), half.table()
        if scene == 'place':
            half.compare()
        else:
            half.close(), half.loss(), half.rod()
    figure.add_artist(plt.Line2D([.5, .5], [.045, .9], color=SPINE, lw=1))
    key = place(28, 8, 1560, 30)
    key.axis('off'), key.set_xlim(0, 1560), key.set_ylim(0, 30)
    line = lambda **k: lambda x: key.plot([x, x+26], [15, 15], **k)
    dot = lambda *a, **k: lambda x: key.plot([x+13], [15], *a, **k)
    items = [('fitted shape', 146, line(color=AMBER, lw=3.5)), ('15 mm rod', 132, line(color=INK, lw=1.8, ls=(0, (3, 2)))),
             ('missing', 112, line(color=MISSING, lw=11, solid_capstyle='butt')), ('added', 98, line(color=ADDED, lw=11, solid_capstyle='butt')),
             ('transmitter', 134, dot('o', ms=10, color=ORANGE)), ('receiver', 112, dot('s', ms=9, color=GREEN))]
    if scene in INTRO:
        items += [('link between two sites', 0, dot('s', ms=11, color=BLUE))]
    else:
        items += [('link in use', 128, dot('o', ms=7, color=SURFACE, mec=INK, mew=1.2)),
                  ('chosen pair', 138, lambda x: [key.plot([x+13], [15], 'o', ms=11, color='none', mec=c, mew=w) for c, w in ((INK, 4), ('white', 1.8))]),
                  ('score above 0', 148, dot('s', ms=11, color=RAMP[2])), ('score exactly 0', 156, dot('s', ms=11, color=ZERO)),
                  ('white: not scored', 0, dot('s', ms=11, color=SURFACE, mec=SPINE, mew=1))]
    x = 0
    for text, wide, draw_ in items:
        draw_(x)
        key.text(x+34, 15, text, fontsize=px(16), color=MUTED, va='center')
        x += wide


class Half(M.Half):
    """One side at one moment. ``done`` is the recorded shape on screen, ``stage`` the stage it belongs to (0 is three links)."""

    def __init__(self, film, arm, left, state, place, say, plt):
        self.film, self.arm, self.left, self.place, self.say, self.plt = film, arm, left, place, say, plt
        self.facts, self.data, self.over, self.told = film.facts[arm], film.data, False, state[0]
        scene, index, p = state
        self.choice = (index, *p[:2]) if scene == 'choose' else None
        self.map = {'pair': (index, 1., 1.), 'end': (6, 1., 1.), 'place': (6, 1., 1.)}.get(scene) if arm == 'X' else None
        if self.choice and arm == 'X':
            self.map = (index, 2*p[0]-1, p[1]) if p[0] >= .5 else (index-1, 1-2*p[0], 1.) if index > 4 else None   # the map before fades out first
        if self.choice:                                                  # a choice changes no reading and no outline: the finished last stage stays
            scene, index, p = 'three' if index == 4 else 'pair', index-1, (1., 1., 0., 1., 0)
        self.scene, self.index, self.p = scene, index, p
        self.pairs = index if scene == 'pair' else 6 if scene in ('end', 'place') else 3
        self.links = [tuple(v) for v in self.facts['links'][str(self.pairs)]]
        self.stage = dict(three=0, pair=index-3, end=3, place=3).get(scene)
        self.done = -1 if scene in INTRO else 0
        if scene == 'warm':
            self.done = max(0, 3-p[4])
        elif self.stage is not None:
            now = self.facts['stages'][self.stage]
            self.done = max(now['first']-1, now['last']-(p[4] if scene in STEP else 0))
        self.shown = [(self.done, 1.)] if self.done >= 0 else []
        self.fresh, self.stations = self.arrival(), self.facts['stations']
        self.fact = self.facts['states'][max(0, self.done)]

    def solid(self, z):
        import shapely
        return shapely.Polygon(np.column_stack((z.real, z.imag)))

    def rod_and_fit(self, ax, z, rod, move=lambda v: v, wide=2.6):
        """The fitted outline z against the rod, both in mm: missing and added area apart."""
        from shapely import affinity
        a, b = self.solid(z), self.solid(rod)
        k, c = abs(move(1.)-move(0.)), move(0.)
        for region, colour in ((b.difference(a), MISSING), (a.difference(b), ADDED)):
            self.fill(ax, affinity.affine_transform(region, [k, 0, 0, k, complex(c).real, complex(c).imag]), color=colour, zorder=2)
        for curve, look in ((z, dict(color=AMBER, lw=wide, zorder=4)), (rod, dict(color=INK, lw=.62*wide, ls=(0, (3, 2)), zorder=5))):
            w = move(np.append(curve, curve[0]))
            ax.plot(w.real, w.imag, solid_joinstyle='round', **look)

    def ring(self):
        left, say, plt, size = self.left, self.say, self.plt, M.SCALE*M.ZOOM/10
        say(left+28, 878, ARMS[self.arm], 28, fontweight='bold')
        say(left+(218 if self.arm == 'P' else 168), 878, 'all six places were fixed in advance' if self.arm == 'P' else 'three given links, then one choice at a time', 18, color=MUTED)
        ax = self.place(left+20, 494, 384, 384)
        ax.axis('off'), ax.set_aspect('equal'), ax.set_xlim(-V.REACH, V.REACH), ax.set_ylim(-V.REACH, V.REACH)
        for kind in ('tx', 'rx'):
            ax.add_patch(plt.Circle((0, 0), abs(self.spot(0, kind)), fill=False, ec=SPINE, lw=1.1, zorder=1))
        if self.shown:
            self.rod_and_fit(ax, self.data[f'{self.arm}_{self.done}'], self.data['at_published'], lambda v: size*v)
        else:
            z = size*np.append(self.data['at_published'], self.data['at_published'][0])
            ax.plot(z.real, z.imag, color=INK, lw=1.7, ls=(0, (3, 2)), zorder=5)
        self.sensors(ax)
        if self.scene == 'count':
            for t, r in self.links:
                a, b = self.spot(self.stations[t][0], 'tx'), self.spot(self.stations[r][1], 'rx')
                way = (b-a)/abs(b-a)
                self.arrow(ax, a+3.2*way, b-3.2*way, BLUE, self.p[0], 2.6, bend=.42 if ((b-a).conjugate()*(-a)).imag > 0 else -.42)
        now = self.sending()
        if now:
            self.beams(ax, *now)
        say(left+212, 484, f'rod drawn {M.ZOOM} times larger than the rings', 15.5, color=MUTED, ha='center')

    def spot(self, angle, kind):
        return M.SCALE*dict(tx=72., rx=76.)[kind]*np.exp(1j*np.deg2rad(angle))

    def scores(self):
        """The saved scores: a map of every link, and below it a bar for each link above zero, over the same transmitter angle."""
        from matplotlib.colors import LinearSegmentedColormap
        left, say, plt, (n, shown, picked) = self.left, self.say, self.plt, self.map or (None, 0., 0.)
        heard = sum(v >= .5 for v in self.fresh.values())
        say(left+28, 846, f'{heard} links', 18, fontweight='bold')
        say(left+436, 852, 'Score of the new link', 18, fontweight='bold')
        ax = self.place(left+486, 616, 264, 200)
        ax.set_facecolor(SURFACE), ax.set_xlim(-5, 355), ax.set_ylim(-2.5, 357.5)
        ticks = (0, 90, 180, 270)
        ax.set_xticks(ticks), ax.set_yticks(ticks), ax.set_xticklabels([]), ax.set_yticklabels([f'{v}°' for v in ticks])
        ax.tick_params(colors=MUTED, labelsize=px(15), length=3, color=SPINE, pad=4)
        for spine in ax.spines.values():
            spine.set(color=SPINE)
        say(left+427, 716, 'receiver angle', 15, color=MUTED, rotation=90, ha='center', va='center')
        for tx, rx in self.facts['measured'][:n-1 if n else self.pairs]:
            ax.plot(tx, rx, 'o', ms=7, color=SURFACE, mec=INK, mew=1.2, zorder=3, clip_on=False)
        bars = self.place(left+486, 540, 264, 58)
        bars.set_facecolor('none'), bars.set_xlim(-5, 355), bars.set_xticks(ticks), bars.set_xticklabels([f'{v}°' for v in ticks])
        bars.tick_params(colors=MUTED, labelsize=px(15), length=3, color=SPINE, pad=4)
        for side, spine in bars.spines.items():
            spine.set(color=SPINE, visible=side in ('left', 'bottom'))
        say(left+618, 580 if self.arm == 'P' else 500, 'transmitter angle', 15, color=MUTED, ha='center')
        if n is None:
            bars.set_yticks([])
            if self.arm == 'P':                                          # no bars on a side that never chooses
                bars.axis('off'), ax.set_xticklabels([f'{v}°' for v in ticks])
            note, lines = (('no scores on this side', ('This side never chooses', 'All places were fixed in', 'advance: no link is scored')) if self.arm == 'P' else
                           ('no scores before the first choice', ('No score yet', 'Nothing is scored before', 'the choice of pair 4')))
            say(left+436, 831, note, 15.5, color=MUTED)
            for k, line in enumerate(lines):
                ax.text(20, 226-34*k, line, fontsize=px(17 if k == 0 else 15.5), color=INK if k == 0 else MUTED, fontweight='bold' if k == 0 else 'normal', zorder=4,
                        bbox=dict(fc=SURFACE, ec='none', pad=1.5))
            return
        pick, sheet, ramp = self.facts['picks'][str(n)], self.data[f'scores_{n}'], LinearSegmentedColormap.from_list('score', RAMP)
        tx, rx = pick['pair']
        for part, look in ((np.where(sheet == 0, 1., np.nan), dict(cmap=LinearSegmentedColormap.from_list('zero', [ZERO, ZERO]))), (np.where(sheet > 0, sheet, np.nan), dict(cmap=ramp, vmin=0, vmax=pick['best']))):
            ax.imshow(np.ma.masked_invalid(part.T), extent=(-5, 355, -2.5, 357.5), origin='lower', aspect='auto', alpha=shown, interpolation='nearest', zorder=1, **look)
        t, r = np.nonzero(sheet > 0)
        bars.bar(10*t, sheet[t, r], width=7.4, color=ramp(sheet[t, r]/pick['best']), alpha=shown, zorder=2)
        high = pick['best']
        bars.set_ylim(0, 1.12*high), bars.set_yticks((0, high)), bars.set_yticklabels(('0', f'{high:.0f}' if high >= 100 else f'{high:.1f}'))
        say(left+427, 570, 'mm²', 15, color=MUTED, rotation=90, ha='center', va='center')
        if picked > 0:
            for colour, wide in ((INK, 5), ('white', 2.2)):
                ax.plot(tx, rx, 'o', ms=14, color='none', mec=colour, mew=wide, alpha=picked*shown, zorder=5, clip_on=False)
            ax.plot([tx, tx], [-2.5, rx], color=INK, lw=1, ls=(0, (2, 2)), alpha=.8*picked*shown, zorder=3), ax.plot([-5, tx], [rx, rx], color=INK, lw=1, ls=(0, (2, 2)), alpha=.8*picked*shown, zorder=3)
            ax.plot(-5, rx, 's', ms=9, color=GREEN, mec=SURFACE, mew=1, alpha=picked*shown, zorder=6, clip_on=False)
            bars.bar(tx, pick['best'], width=9, fc='none', ec=INK, lw=1.8, alpha=picked*shown, zorder=4)
            bars.plot(tx, 0, 'o', ms=10, color=ORANGE, mec=SURFACE, mew=1, alpha=picked*shown, zorder=6, clip_on=False)
        note = (f'latest map: it chose pair {n}'+(', the last one' if n == 6 else '') if not self.choice or n != self.choice[0] else
                f"best of {pick['above']}, now marked" if picked > 0 else f"{pick['above']} above zero, {pick['zero']:,} exactly zero")
        say(left+436, 831, note, 15.5)
        say(left+750, 848, f'Pair {n}', 26, fontweight='bold', ha='right')

    def close(self):
        """The rod from close by, in true shape: the outline on screen, the published rod, and the three centres."""
        left, say, fact = self.left, self.say, self.fact
        say(left+28, 456, 'The rod from close by', 18, fontweight='bold')
        say(left+28, 437, 'against the published place', 15.5, color=MUTED)
        ax, z = self.place(left+28, 186, 240, 240), self.data[f'{self.arm}_{self.done}']
        middle, size = 1+27.6j, 21.
        reach = max(abs((z-middle).real).max(), abs((z-middle).imag).max())
        if reach > size:
            middle, size = 7j, 45.
        self.window(ax, middle, size)
        self.rod_and_fit(ax, z, self.data['at_published'], wide=2.2)
        if size < 30:
            e = complex(*self.film.top['estimated'])
            ax.plot(0, 30, 'x', ms=8, color=INK, mew=1.8, zorder=7), ax.plot(e.real, e.imag, '+', ms=11, color=BLUE, mew=2.2, zorder=8)
            ax.plot(*fact['centre'], 'o', ms=6, color=AMBER, mec=SURFACE, mew=.8, zorder=7)
            ax.text(0, 32.8, 'published', fontsize=px(14), color=INK, ha='center', va='center', zorder=9)
            ax.text(e.real+1.5, e.imag-.1, 'estimated', fontsize=px(13), color=BLUE, ha='left', va='center', zorder=9)
            ax.text(e.real, e.imag-3.4, 'fitted', fontsize=px(14), color='#8a5d00', ha='center', va='center', zorder=9)

    def window(self, ax, middle, size):
        ax.set_aspect('equal'), ax.set_xticks([]), ax.set_yticks([]), ax.set_facecolor(SURFACE)
        ax.set_xlim(middle.real-size, middle.real+size), ax.set_ylim(middle.imag-size, middle.imag+size)
        for spine in ax.spines.values():
            spine.set(color=SPINE)
        a, b = middle.real-.93*size, middle.imag-.9*size
        ax.plot([a, a+10], [b, b], color=INK, lw=2, zorder=9), ax.text(a+11, b, '10 mm', fontsize=px(14), color=MUTED, va='center', zorder=9)

    def compare(self):
        """The final outline against the 15 mm rod at three places, one after the other. The outline is the same in all three."""
        left, say, z = self.left, self.say, self.data[f'{self.arm}_{self.done}']
        names = dict(published=('1. Published place', 'the main measure'), estimated=('2. Estimated centre', 'from all readings, withheld too'), shape=('3. Centred on the fit', 'size and shape only'))
        for k, name in enumerate(PLACES, 1):
            x, alpha = left+28+254*(k-1), 1. if k < self.index else self.p[0] if k == self.index else 0.
            if alpha == 0:
                continue
            c, fact = complex(*self.film.places[self.arm][name]), self.fact[name]
            say(x, 456, names[name][0], 18, fontweight='bold', alpha=alpha), say(x, 437, names[name][1], 15, color=MUTED, alpha=alpha)
            ax = self.place(x, 228, 200, 200)
            self.window(ax, 1+27.6j, 21.)
            self.rod_and_fit(ax, z, c+self.data['at_published']-30j, wide=1.5)
            say(x, 197, two(fact['error']), 28, fontweight='bold', alpha=alpha)
            say(x, 175, f"missing {two(fact['missing'])}, added {two(fact['added'])}", 14.5, color=MUTED, alpha=alpha)
            if alpha < 1:
                ax.add_patch(self.plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, color=SURFACE, alpha=1-alpha, zorder=20))

    def loss(self):
        """The saved cost at every recorded step so far, per reading. No line to reach: the noise of these readings is not known."""
        left, say, (low, high) = self.left, self.say, self.film.span
        say(left+296, 456, 'Loss', 18, fontweight='bold'), say(left+350, 456, 'smaller is better', 15.5, color=MUTED)
        say(left+296, 437, 'squared gap to the readings, as a share', 15.5, color=MUTED), say(left+296, 419, 'of their size, plus a price for detail', 15.5, color=MUTED)
        ax = self.place(left+346, 226, 250, 160)
        say(left+296, 306, 'Loss', 16, rotation=90, ha='center', va='center')
        ax.set_yscale('log'), ax.set_xlim(-.6, 20.6), ax.set_ylim(low, high), ax.set_facecolor(SURFACE), ax.minorticks_off()
        ticks = [v for v in (.001, .01, .1, 1) if low <= v <= high]
        ax.set_yticks(ticks), ax.set_yticklabels([f'{v:g}' for v in ticks]), ax.set_xticks((0, 5, 10, 15, 20))
        ax.tick_params(colors=MUTED, labelsize=px(14), length=3, color=SPINE, pad=3)
        for side, spine in ax.spines.items():
            spine.set(color=SPINE, visible=side in ('left', 'bottom'))
        for v in ticks[1:]:
            ax.axhline(v, color=SPINE, lw=.6, alpha=.7, zorder=0)
        states, stages = self.facts['states'], self.facts['stages']
        parts = [(0, 3, '2 GHz')]+[(s['first']-1, s['last'], f"{s['links']} links" if s['links'] == 3 else str(s['links'])) for s in stages]
        for j, (a, b, name) in enumerate(parts):
            if j:
                ax.axvline(a, color=SPINE, lw=1, zorder=0)
            ax.text((a+b)/2, high*1.12, name, fontsize=px(14), color=MUTED, ha='center', va='bottom')
        for j, (a, b, _) in enumerate(parts):
            now = j-1 == self.stage and self.scene in ('three', 'pair')
            if j and (self.stage is None or j-1 > self.stage) or now and self.p[3] == 0:
                continue
            first = states[0]['loss'] if j == 0 else stages[j-1]['start']
            ks = np.arange(a, min(b, self.done)+1)
            ys = [first]+[states[k]['loss'] for k in ks[1:]]
            ax.plot(ks, ys, color=NOW, lw=1.6, zorder=2), ax.plot(ks[1:], ys[1:], 'o', ms=5.5, color=NOW, zorder=4)
            ax.plot(a, first, 'o', ms=6, color=SURFACE, mec=NOW, mew=1.5, zorder=3, alpha=self.p[3] if now else 1)
        say(left+471, 192, 'recorded iterations', 14, color=MUTED, ha='center')
        if self.stage is not None and (self.p[4] == 0 or self.scene == 'end'):
            s = stages[self.stage]
            say(left+296, 172, f"settled, {percent(s['off'])} off the readings in use", 15.5)
        elif self.scene == 'warm' and self.p[4] == 0:
            say(left+296, 172, 'warm-up ends within 20% of its readings', 15.5)

    def rod(self):
        """What the fit moves, in numbers, beside the published values."""
        left, say, fact = self.left, self.say, self.fact
        say(left+628, 456, 'The fitted rod', 18, fontweight='bold')
        say(left+784, 437, 'published', 14.5, color=MUTED, ha='right')
        rows = [('centre, across', f"{abs(fact['centre'][0]):.1f} mm", '0'), ('centre, up', f"{abs(fact['centre'][1]):.1f} mm", '30'), ('radius', f"{fact['radius']:.1f} mm", '15'),
                ('permittivity', f"{fact['permittivity']:.2f}", '3 ± 0.3'), ('largest bump', f"{fact['bumps']:.2f} mm", '0'), ('field factor', f"{fact['gain']:.2f}", '–')]
        for k, (name, value, other) in enumerate(rows):                  # no recorded centre lies left of the middle or below it
            y = 417-45*k
            say(left+628, y, name, 14.5, color=MUTED), say(left+628, y-22, value, 19, fontweight='bold'), say(left+784, y-22, other, 16, color=MUTED, ha='right')

    def table(self):
        """The three area errors after each link count, worked out from the recorded outlines, and the withheld error, scored at six links only."""
        left, say, stages, states = self.left, self.say, self.facts['stages'], self.facts['states']
        over = 3 if self.stage is None else self.stage+3
        ended = self.stage is not None and (self.scene not in STEP or self.p[4] == 0)
        mark = PLACES[self.index-1] if self.scene == 'place' else 'published'
        say(left+28, 143, 'Area error from', 15.5, color=MUTED)
        rows = dict(published='published place', estimated='estimated centre', shape='centred on the fit')
        for k, n in enumerate(COUNTS):
            now = n == over
            say(left+270+86*k, 143, f'{n} links', 15.5, color=INK if now else MUTED, ha='right')
            for (name, _), y in zip(rows.items(), (118, 95, 74)):
                main = name == mark
                if n < over or now and ended or now:
                    value = states[stages[k]['last'] if n < over or ended else self.done][name]['error']
                    say(left+270+86*k, y, percent(value), 20 if name == 'published' else 16.5, ha='right', color=INK if now else MUTED, fontweight='bold' if now and main else 'normal')
            six = self.scene in ('end', 'place') or self.told == 'pair' and over == 6 and ended
            say(left+270+86*k, 50, two(self.facts['withheld']) if n == 6 and six else 'not scored' if n < 6 else 'at the end', 16.5 if n == 6 and six else 13.5, ha='right', color=INK if n == 6 and six else MUTED, fontweight='bold' if n == 6 and six else 'normal')
        for (name, text), y in zip(rows.items(), (118, 95, 74)):
            say(left+28, y, text, 16.5 if name == 'published' else 15.5, color=INK if name == mark else MUTED, fontweight='bold' if name == mark else 'normal')
        say(left+28, 50, 'withheld links', 15.5, color=MUTED)
        head, body = dict(start=('Start', '26 mm circle'), warm=('Warm-up', '2 GHz'), three=('Three links', '2 to 6 GHz'), end=('Six pairs', '6 links'), place=('Six pairs', '6 links')).get(self.scene, (None, None))
        if self.choice or self.scene == 'pair':
            n = self.choice[0] if self.choice else self.index
            head = f'Pair {n}'+(', fixed' if self.arm == 'P' else ', chosen')
            body = words(self.facts['measured'][n-1]) if not self.choice or self.choice[2] > 0 else 'waiting' if self.arm == 'P' else 'choosing'
        say(left+628, 118, head, 17, color=MUTED), say(left+628, 90, body, 21, fontweight='bold')
        if self.done >= 0:
            say(left+628, 62, f'iteration {self.done} of 20', 15.5, color=MUTED)


def draw(job):
    os.environ['OMP_NUM_THREADS'] = '1'
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    frames, path, work, still = job
    film, last, picture = Film(work), None, None
    figure = plt.figure(figsize=(WIDE/100, HIGH/100), dpi=V.DPI, facecolor=SURFACE)
    pipe = None if still else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{WIDE*V.DPI//100}x{HIGH*V.DPI//100}', '-r', str(FPS), '-i', '-',
                                                '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-threads', '1', '-pix_fmt', 'yuv420p', str(path)], stdin=subprocess.PIPE)
    for k in frames:
        state = moment(k/FPS)
        if state != last:
            frame(figure, film, state)
            figure.canvas.draw()
            last, picture = state, np.asarray(figure.canvas.buffer_rgba()).tobytes()
        if still:
            figure.savefig(path/f'rod_{k/FPS:04.1f}.png', facecolor=SURFACE)
        else:
            pipe.stdin.write(picture)
    if pipe:
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError('ffmpeg failed.')
    return path


def render(work, out, stills, workers):
    pieces = [[round(t*FPS)] for t in stills] if stills else [v.tolist() for v in np.array_split(np.arange(round(STARTS[-1]*FPS)), 24)]
    jobs = [(piece, work if stills else work/f'rod_{k:02d}.mp4', work, bool(stills)) for k, piece in enumerate(pieces)]
    with ProcessPoolExecutor(workers) as pool:
        done = list(pool.map(draw, jobs, chunksize=1))
    if stills:
        return
    (out/'video').mkdir(parents=True, exist_ok=True)                     # join the parts, compress once more, and take the poster from the film
    listing, film = work/'rod.txt', out/'video'/'rod.mp4'
    listing.write_text(''.join(f"file '{Path(p).resolve()}'\n" for p in done))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing), '-c:v', 'libx264', '-crf', '23',
                    '-preset', 'slow', '-tune', 'animation', '-g', '120', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(film)], check=True)
    chosen = STARTS[[s[:2] for s in SCENES].index(('choose', 4))]+3.6
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(chosen), '-i', str(film), '-frames:v', '1', '-vf', 'scale=1600:-2:flags=lanczos', '-q:v', '3',
                    str(out/'video'/'rod.jpg')], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('what', choices=('prepare', 'render', 'page'))
    parser.add_argument('--work', type=Path, required=True, help='a folder for the prepared states, the parts and the stills')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--stills', nargs='*', type=float)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.what == 'prepare':
        prepare(args.work)
    elif args.what == 'page':
        page(args.work, args.out or args.work)
    else:
        render(args.work, args.out or args.work, args.stills, args.workers)
