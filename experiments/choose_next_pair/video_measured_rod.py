"""The standard film on measured data: preset pairs (arm P, left) against our rule (arm X, right) on the Fresnel rod of 2001.

Everything drawn is read from one ``film.json``: activity 38's failed test by default, activity 41's with ``--source``. ``prepare`` checks it first and stops at the first break: links, picks
that were available and scored best, stages that join, totals that add up, area errors worked out again from the outlines, and the
error on the withheld links where the predictions were saved. Panels, timing and controls are those of activities 34 and 36.

Measured data change four things. Only 60 to 300 degrees between transmitter and receiver were measured, so the score map has blanks.
The noise is not known, so there is no limit for the loss and no pass or fail: the error on withheld links stands in its place. The
transmitters stand at 72 cm and the receivers at 76 cm, turned as calibrated, while words and map keep the angles of the data file.
And the dashed outline is the published rod, whose position was never surveyed exactly. No fit is run.

``prepare`` also looks for crossings in every outline, on two shifted grids of 65,536 points, because a coarser grid can step over a
pinched neck. A state that crosses itself is drawn as saved and marked in red. A side that stopped keeps its last outline, with the
reason, and the film then says that there is no comparison.

A record with a ``fix`` (activity 41) also gets: how each stage ended, beside the loss; the scores of its earlier attempts, for the page;
and a second area error, against the same rod moved to where a circle fitted earlier to all readings lies. That place is an estimate, about
4 mm from the published one. If the rod did stand there, a perfect fit would already count as 36% wrong.

    export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
    python -m experiments.choose_next_pair.video_measured_rod prepare --work <folder> [--source <film.json>]
    python -m experiments.choose_next_pair.video_measured_rod render --work <folder> [--stills 6 29] [--out <page folder>]
    python -m experiments.choose_next_pair.video_measured_rod page --work <folder> --out <page folder>
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from . import video_adaptive_pairs as A, video_paired_and_mixed as V
from .video_grid_and_free import (AMBER, BLUE, DRAWN, FPS, GREEN, HIGH, INK, MUTED, NOW, ORANGE, SPINE, SURFACE, VIOLET, WAS, WIDE, crosses, px)

SOURCE = Path('results/active_sensing/2026-12-30_choose_fresnel_pairs/film.json')
CIRCLE = Path('results/bem/baseline_data/csi_adapter/2026-11-18/cylinder_info/cylinder_info.json')   # the circle fitted to all readings, 1 to 8 GHz
ARMS, KEYS, COUNTS = dict(P='Preset pairs', X='Our rule'), dict(P='preset', X='active'), A.COUNTS
SCENES, STARTS = A.SCENES['crossed'], A.STARTS['crossed']                # the timing of the other films
LINKS = [(0, 1), (1, 2), (2, 0)]                                      # the start: transmitter site, receiver site
ZOOM, SCALE = 10, 30/74                                               # the rod is drawn larger; plot units per cm of the two rings
RAMP = ['#d3e4f7', '#a5c8f0', '#5f9fe4', '#1f63b8', '#0a2f63']        # starts darker than in the other films, so that a blank cannot pass for a low score
BLANK = '#f1f0ec'
deg = lambda v: f'{round(v) % 360}°'
words = lambda pair, short=False: f'{deg(pair[0])} → {deg(pair[1])}' if short else f'transmitter {deg(pair[0])}, receiver {deg(pair[1])}'
SOLVER = 'nodal solver'
three = lambda v: f'{v:.3f}' if v < 1 else f'{v:.2f}'
percent = lambda v: f'{v:.1f}%'


# --- data -------------------------------------------------------------------------------------------------------------
def crossings(size, counts=(16384, 65536)):
    """Where the outline with the Fourier coefficients ``size`` crosses itself: the points found on the finest grid that sees a crossing."""
    import shapely
    for n in reversed(counts):
        for shift in (0, .5):
            t = 2*np.pi*(np.arange(n)+shift)/n
            z = sum(size[a]*np.exp(1j*a*t) for a in range(-7, 7))
            p = np.column_stack((z.real, z.imag))
            if shapely.LinearRing(p).is_simple:
                continue
            pieces = shapely.linestrings(np.stack((p, np.roll(p, -1, 0)), 1))
            i, j = shapely.STRtree(pieces).query(pieces, predicate='intersects')
            keep = (j > i+1) & ~((i == 0) & (j == n-1))
            return [[float(z[a].real), float(z[a].imag)] for a in i[keep]]
    return []


def prepare_arm(arm, film):
    import shapely
    records, truth, ghz = film['arms'][KEYS[arm]], film['truth'], film['frequencies_ghz']
    arrays, states, stages, picks, clock = {}, [], [], {}, [['start', 0, 0., 0., 0]]
    middle, radius = np.array(truth['center_mm'], float), float(truth['radius_mm'])
    round_ = middle+radius*np.column_stack([f(np.linspace(0, 2*np.pi, 20000, endpoint=False)) for f in (np.cos, np.sin)])
    solid = shapely.Polygon(round_)
    moved = shapely.Polygon(round_-middle+film['circle']['centre']) if film.get('fix') else None   # the same rod at the place estimated from all readings

    def check(good, what):
        if not good:
            raise ValueError(f'{KEYS[arm]}: {what}')

    def keep(frame):
        """One saved state as drawn: outline (cm), distance of the published outline from it (mm, + outside), order sizes (% of radius)."""
        xy, name = np.array(frame['xy_mm'], float), f'{arm}_{len(states)}'
        if np.allclose(xy[0], xy[-1]):
            xy = xy[:-1]
        c = np.fft.fft(xy @ [1, 1j])/len(xy)                             # the outline is a short Fourier series, so its samples give it exactly
        k = np.fft.fftfreq(len(xy), 1/len(xy)).round().astype(int)
        size = {int(a): b for a, b in zip(k, c)}
        rest = sum(abs(v) for a, v in size.items() if not -7 <= a <= 6)
        check(rest < 1e-6*abs(size[1]), f'{name}: the outline is no short Fourier series, {rest} mm are left over')
        z = sum(size[a]*np.exp(2j*np.pi*a*np.arange(DRAWN)/DRAWN) for a in range(-7, 7))
        away = np.hypot(*(np.column_stack((z.real, z.imag))-middle).T)-radius
        shape = shapely.make_valid(shapely.Polygon(np.column_stack((z.real, z.imag))))
        area = 100*shape.symmetric_difference(solid).area/solid.area
        middle_, where = shape.centroid, crossings(size)
        arrays[name+'_outline'], arrays[name+'_gap'] = z/10, -away       # the published rod lies outside where the fit is inside it
        arrays[name+'_orders'] = np.array([100*abs(size[a])/abs(size[1]) for a in V.ORDERS])
        states.append(dict(area=area, permittivity=float(frame['permittivity']), typical=float(np.median(abs(away))), largest=float(abs(away).max()), crosses=bool(where), where=where,
                           centre=[middle_.x, middle_.y], radius=float(np.sqrt(shape.area/np.pi)))
                      | (dict(moved=100*shape.symmetric_difference(moved).area/moved.area) if moved else {}))

    past, last, fitting, choosing, count = [], None, 0., 0., 0
    for n, record in zip(COUNTS, records):
        check(record['n'] == n and len(record['links']) == n, f'{n}: unexpected links')
        links = [(v['tx'], v['rx']) for v in record['links']]
        check(links[:len(past)] == past and len(set(links)) == n, f'{n}: earlier links changed, or one is used twice')
        for v in record['links']:
            check(v['tx_label_deg'] == 10*(v['tx']-1) and v['rx_label_deg'] == 5*(v['rx']-1), f'{n}: a label does not follow from its number')
            check(60 <= (v['rx_label_deg']-v['tx_label_deg']) % 360 <= 300, f'{n}: this link was not measured')
        withheld = {(v['tx'], v['rx']) for v in film['heldout']['links']}
        check(not withheld & set(links), f'{n}: a withheld link was used')
        if n == 3:
            check([(v['tx_label_deg'], v['rx_label_deg']) for v in record['links']] == [(0, 120), (120, 240), (240, 0)], 'another start')
        pick, new = record.get('pick'), record['links'][-1]
        check(bool(pick) == (arm == 'X' and n > 3), f'{n}: a choice is missing, or one too many')
        if pick:
            grid = np.array([[np.nan if v is None else v for v in row] for row in pick['grid_gains']], float)
            tx, rx = np.array(pick['tx_axis_deg'], float), np.array(pick['rx_axis_deg'], float)
            order = [np.round((v % 360)/5).astype(int) for v in ((tx-(new['tx_deg']-new['tx_label_deg'])), (rx-(new['rx_deg']-new['rx_label_deg'])))]
            check(grid.shape == (36, 72) and sorted(order[0]) == list(range(0, 72, 2)) and sorted(order[1]) == list(range(72)), f'{n}: another score grid')
            sheet = np.full((36, 72), np.nan)
            sheet[np.ix_(order[0]//2, order[1])] = grid                  # now by the angles of the data file: transmitter every 10, receiver every 5 degrees
            t, r = new['tx']-1, new['rx']-1
            check(np.allclose(pick['pair'], (new['tx_deg'], new['rx_deg'])), f'{n}: the pick is not the link that was added')
            check(sheet[t, r] == np.nanmax(sheet), f'{n}: the pick is not the best score')
            gone = [(a-1, b-1) for a, b in withheld | set(past)]
            check(all(np.isnan(sheet[v]) for v in gone), f'{n}: a used or withheld link has a score')
            offset = (5*np.arange(72)[None]-10*np.arange(36)[:, None]) % 360
            check(np.all(np.isnan(sheet[(offset < 60) | (offset > 300)])), f'{n}: a link that was never measured has a score')
            arrays[f'{arm}_{n}_scores'] = sheet
            trials = [np.array(v, float) @ [.1, .1j] for v in pick.get('trial_xy_mm') or []]
            for k, z in enumerate(trials):
                arrays[f'{arm}_{n}_trial_{k}'] = z
            low, high = float(np.nanmin(sheet)), float(np.nanmax(sheet))
            picks[n] = dict(pair=[new['tx_label_deg'], new['rx_label_deg']], low=low, high=high, open=int(np.isfinite(sheet).sum()), trials=len(trials),
                            ties=int((sheet == high).sum()), crossing=[bool(crosses(z)) for z in trials], seconds=pick['seconds'])
            choosing += pick['seconds']
        if n > 3:
            clock.append(['choose', n, fitting, choosing, count])
        check(abs(record['choice_seconds']-choosing) < 1e-6, f'{n}: the choices do not add up')
        check(len(record['stages']) == (len(ghz)+1 if n == 3 else 1), f"{n}: {len(record['stages'])} stages")
        before = fitting
        for j, stage in enumerate(record['stages'], 0 if n == 3 else len(ghz)):
            first, end = stage['frames'][0], stage['frames'][-1]
            check(stage['frequencies_ghz'] == ghz[:max(j, 1)], f"{n} {stage['name']}: other frequencies")
            check(first['iteration'] == 0 and end['iteration'] == stage['steps'], f"{n} {stage['name']}: iterations")
            if last is None:
                keep(first)
            else:
                check(np.allclose(first['xy_mm'], last['xy_mm'], atol=1e-6) and np.isclose(first['permittivity'], last['permittivity']), f"{n} {stage['name']}: it does not start where the last one ended")
            keep(end)
            last, fitting, count = end, fitting+stage['seconds'], count+stage['steps']
            if stage is record['stages'][-1]:
                spare = record['fit_seconds']-fitting                    # setup between the stages, inside the clock of the whole fit
                check(-1e-6 <= spare < .05*max(1, record['fit_seconds']), f'{n}: {spare} s of the fit lie outside its stages')
                fitting = record['fit_seconds']
            clock.append(['warm', 0, fitting, choosing, count] if n == 3 and j == 0 else ['stage' if n == 3 else 'pair', j if n == 3 else n, fitting, choosing, count])
            if n == 3 and j == 0:
                states[-1]['iterations'] = stage['steps']
                continue
            stages.append(dict(pairs=n, frequencies=j, start=first['loss'], end=end['loss'], iterations=stage['steps'], free=stage['free'], stop=stage.get('stop'), valid=bool(stage.get('valid', True)) and not states[-1]['crosses'])
                          | (dict(before=stage['before_constrained_step']) if 'before_constrained_step' in stage else {}))
        check(record['iterations'] == count and fitting >= before, f'{n}: the iterations do not add up')
        check(abs(states[-1]['area']-100*record['area_error']) < .05, f"{n}: area error {states[-1]['area']} now and {100*record['area_error']} saved")
        states[-1]['withheld'] = 100*record['heldout_relative_error']
        each = record.get('heldout_by_frequency')
        if each:
            check(np.isclose(np.sqrt(np.mean(np.square(each))), record['heldout_relative_error'], rtol=1e-6), f'{n}: the withheld errors do not add up')
            states[-1]['each'] = [100*v for v in each]
        if record.get('heldout_measured'):
            seen, told = (np.array(record[f'heldout_{k}'], float) @ [1, 1j] for k in ('measured', 'predicted'))
            check(seen.shape == (len(ghz), len(withheld)), f'{n}: other withheld readings')
            again = np.linalg.norm(told-seen, axis=1)/np.linalg.norm(seen, axis=1)
            check(np.allclose(again, each, rtol=1e-6), f'{n}: withheld errors {again} now and {each} saved')
        states[-1]['failure'] = record.get('failure')
        check(record.get('postcheck_valid', not states[-1]['crosses']) == (not states[-1]['crosses']), f'{n}: the saved crossing check says otherwise')
        past = links
    use = records[-1]['links']
    at = [(v['tx_deg'], v['rx_deg']) for v in use]                       # sites 1 to 3 hold one transmitter and one receiver of two different links
    placed = [(at[k][0], at[(k-1) % 3][1]) for k in range(3)]+at[3:]
    return arrays, dict(states=states, stages=stages, picks=picks, stations=placed, measured=[(v['tx_label_deg'], v['rx_label_deg']) for v in use], clock=clock,
                        links={n: LINKS+[(k, k) for k in range(3, n)] for n in COUNTS}, last=records[-1]['n'], broken=any(s['crosses'] for s in states[:7]))


def prepare(source, work):
    film = json.loads(source.read_text())
    work.mkdir(parents=True, exist_ok=True)
    arrays, facts, ghz = {}, {}, film['frequencies_ghz']
    if film.get('fix'):
        best = json.loads(CIRCLE.read_text())['least_squares']['from_nominal']
        film['circle'] = dict(centre=[best['end']['x_mm'], best['end']['y_mm']], radius=best['end']['radius_mm'], permittivity=best['end']['permittivity'],
                              off=100*float(np.sqrt(np.mean(np.square(best['relative_residual'][1:6])))))   # its own error on all readings, 2 to 6 GHz
        half = np.hypot(*(np.array(film['circle']['centre'])-film['truth']['center_mm']))/(2*film['truth']['radius_mm'])
        film['circle']['perfect'] = 100*(2-4/np.pi*(np.arccos(half)-half*np.sqrt(1-half**2)))   # area error of a perfect rod there, against the published place
        film['earlier'] = json.loads((source.parent/'diagnostic_scores.json').read_text())   # frozen attempts that were scored in the same pass
    if len(ghz) != 5:
        raise ValueError('The film has room for five frequencies.')
    for arm in ARMS:
        some, facts[arm] = prepare_arm(arm, film)
        arrays |= some
        f = facts[arm]
        print(f"{ARMS[arm]}: {len(f['stages'])} stages, {len(f['picks'])} choices, area error {f['states'][-1]['area']:.2f}%, withheld {f['states'][-1]['withheld']:.2f}%, "
              f"fit {f['clock'][-1][2]:.2f} s, choosing {f['clock'][-1][3]:.2f} s, {f['clock'][-1][4]} iterations")
        for k, x in enumerate(f['states']):
            if x['crosses'] or x.get('failure'):
                print(f"  state {k}: crosses itself {x['crosses']}, failure {x.get('failure')}")
        if f['last'] < 6:
            print(f"  stopped with {f['last']} links")
    if film.get('shared_start'):                                         # one fit on the same three links, charged to both sides
        for k in range(7):
            np.testing.assert_array_equal(arrays[f'P_{k}_outline'], arrays[f'X_{k}_outline'])
    turn = np.exp(2j*np.pi*np.arange(DRAWN)/DRAWN)
    arrays['truth'] = (complex(*film['truth']['center_mm'])+film['truth']['radius_mm']*turn)/10
    np.savez_compressed(work/'rod.npz', **arrays)
    top = {k: film[k] for k in film if k != 'arms'}
    (work/'facts.json').write_text(json.dumps(dict(facts, top=top), indent=1))


def seen():
    """The first frame that shows each step as done, as the film's own code decides it."""
    first, after = {('start', 0): 0}, {'warm': 4, 'stage': 4, 'pair': 4, 'choose': 1}
    for k in range(round(STARTS[-1]*FPS)):
        name, index, p = A.moment('crossed', k/FPS)
        if name in after and (p[1] > 0 if name == 'choose' else p[4] >= .5):
            first.setdefault((name, index), k)
    return first


def page(work, out):
    """The numbers behind the page, ``data.js``, and its clocks, ``runtime.js`` and ``runtime.css``."""
    from .show_runtime import VIEW
    facts = json.loads((work/'facts.json').read_text())
    short = lambda v: float(f'{v:.5g}') if isinstance(v, float) else [short(x) for x in v] if isinstance(v, list) else {k: short(x) for k, x in v.items()} if isinstance(v, dict) else v
    top = facts['top']
    top['heldout'] = {k: v for k, v in top['heldout'].items() if k != 'links'}
    top['failures'] = {a: {k: v for k, v in f.items() if k != 'error'} for a, f in top.get('failures', {}).items()}   # the traces name folders of this computer
    film = {a: {k: facts[a][k] for k in ('states', 'stages', 'picks', 'measured', 'last')} for a in ARMS}
    if top.get('fix'):                                                   # the last outlines, for the still picture of the two places (mm)
        z = np.load(work/'rod.npz')
        for a in ARMS:
            film[a]['shape'] = [[round(10*v.real, 1), round(10*v.imag, 1)] for v in z[f"{a}_{len(facts[a]['states'])-1}_outline"][::DRAWN//120]]
    times = dict(length=round(float(STARTS[-1]), 2), scenes=[[name, k, round(float(t), 2)] for (name, k, _), t in zip(SCENES, STARTS)])
    out.mkdir(parents=True, exist_ok=True)
    (out/'data.js').write_text('const DATA='+json.dumps(short(dict(times=times, top=top, film=film)), separators=(',', ':'), ensure_ascii=False)+';\n')
    first, ghz = seen(), [f'{v:g}' for v in top['frequencies_ghz']]
    sides = []
    for a in ARMS:
        steps = [[*s[:2], round(100*s[2]), round(100*s[3]), s[4]] for s in facts[a]['clock']]
        if [s[:2] for s in steps] != [list(v) for v in first][:len(steps)]:
            raise ValueError('The film shows other steps than the clock.')
        sides.append(dict(name=ARMS[a], steps=steps)|(dict(preset=True) if a == 'P' else {}))
    if facts['X']['last'] < 6:
        n = facts['X']['last']+1
        lost = top['failures']['active']
        took = f"{lost['seconds']:.2f} s" if 'seconds' in lost else f"at most {lost['elapsed_upper_bound_seconds']:.2f} s"
        sides[1] |= dict(over=f'Stopped: the choice of pair {n} failed. This clock has stopped.', note=f'No later pairs. The choice of pair {n} failed, so this fit ends here. That failed choice took {took}, which is not in the clock.')
    data = dict(films=dict(rod=dict(at=[round(k/FPS, 4) for k in first.values()], sides=sides)), ghz=ghz, spare=0,
                poster=round(float(STARTS[[x[:2] for x in SCENES].index(('choose', 4))]+3.6), 3))
    (out/'runtime.js').write_text('// Written by experiments/choose_next_pair/video_measured_rod.py. Steps: name, index, then so far: 1/100 s fitting, 1/100 s choosing, iterations.\n'
                                  'const RUNTIME='+json.dumps(data, separators=(',', ':'))+';\n'+(VIEW/'runtime.js').read_text())
    (out/'runtime.css').write_text((VIEW/'runtime.css').read_text())


# --- drawing ----------------------------------------------------------------------------------------------------------
class Film:
    def __init__(self, work):
        self.data, self.facts = dict(np.load(work/'rod.npz')), json.loads((work/'facts.json').read_text())
        self.top, self.ghz = self.facts['top'], [f'{v:g}' for v in self.facts['top']['frequencies_ghz']]
        both = [self.facts[a] for a in ARMS]
        steps = (2, 3, 5, 10, 15, 20, 30, 40, 60, 80, 120)
        far = [max(f['states'][min(k, len(f['states'])-1)]['largest'] for f in both) for k in range(10)]
        self.window = [next(v for v in steps if v >= 1.08*max(far[k:])) for k in range(10)]   # both sides share the scale of the close-up
        self.most = 1.05*max(1e-9, *(self.data[f'{a}_{k}_orders'].max() for a in ARMS for k in range(len(self.facts[a]['states']))))
        self.still = {(a, k): np.array_equal(self.data[f'{a}_{k}_outline'], self.data[f'{a}_{k-1}_outline']) for a in ARMS for k in range(1, len(self.facts[a]['states']))}
        ends = [v for f in both for s in f['stages'] for v in (s['start'], s['end'])]
        self.span = 10.**np.floor(np.log10(.9*min(ends))), 10.**np.ceil(np.log10(1.1*max(ends)))
        self.free = [s['free'] for s in both[1]['stages'][:5]]
        self.fix = bool(self.top.get('fix'))
        self.stopped, self.broken = both[1]['last'] < 6, both[0]['broken']  # our rule ended early; the shared start already crosses itself
        self.marks = any(s['crosses'] for f in both for s in f['states'])
        self.opens = [next((j for j, free in enumerate(self.free) if free >= 6+2*k), 5) for k in range(12)]   # the frequency that frees each order


def ending(stage):
    """How a stage of the repaired fit ended, in a few words beside its loss."""
    off = f"{100*np.sqrt(stage['end']):.0f}%"
    return (f'stops once under 20%, now {off}' if 'scale met' in stage['stop'] else f'stuck: no better step, {off} off' if stage['stop'] == 'no decreasing step' else
            f'step limit reached, {off} off' if 'budget' in stage['stop'] else f'about {off} off the readings')


def heading(film, scene, k, p):
    """Title and the line under it."""
    P, X, ghz = film.facts['P'], film.facts['X'], film.ghz
    end = lambda f, n: f['states'][min(n, f['last'])+3]
    told = lambda n: f"Area error: {percent(end(P, n)['area'])} against {percent(end(X, n)['area'])}. Error on withheld links: {percent(end(P, n)['withheld'])} against {percent(end(X, n)['withheld'])}."
    if film.stopped and scene in ('choose', 'pair', 'end') and k > X['last'] or film.stopped and scene == 'end':
        why, last = 'it started from an outline that crosses itself' if film.broken else 'there is nothing to compare it with', X['last']
        if scene == 'choose' and k == last+1:
            return f'Measured rod: the choice of pair {k} fails', ('To score a link, our rule needs two valid nearby shapes, one on each side of the fit. From this outline it could not form both.' if p[1] == 0 else
                                                                  f"So no link gets a score, and the right side stops with {last} links. Left goes on with its preset place, {words(P['measured'][k-1], True)}.")
        if scene == 'choose':
            return f'Measured rod: pair {k}, on the left only', f"Left goes on to {words(P['measured'][k-1], True)}, for diagnosis only: {why}. Right has stopped."
        if scene == 'pair':
            return f'Measured rod: left adds pair {k}', (f'Now the reading is opened. Left: transmitter {k} sends and only receiver {k} listens. Right has stopped.' if p[3] == 0 else
                                                        'Left goes on from the outline on screen, with no restart. All five frequencies stay in use.' if p[4] < .5 else
                                                        f"Left, with {k} links: {percent(end(P, k)['withheld'])} error on withheld links, area error {percent(end(P, k)['area'])}. For diagnosis only: {why}.")
        return 'Measured rod: a failed test, with no result for six links each', (f"Error on withheld links: left {percent(end(P, 6)['withheld'])} with 6 links, for diagnosis only. Right {percent(end(X, 6)['withheld'])}, stopped with {last}. Unequal links, so no comparison.")
    if scene == 'sites':
        return 'Measured rod: the same three sites to start', 'Each site holds a transmitter and a receiver. Top right is the sensor grid: transmitters across, receivers up. A filled cell is a link heard.'
    if scene == 'fire':
        return f'Measured rod: transmitter {k} sends', f'On both sides only receiver {k%3+1}, a third of the way round, listens. Each link fills one cell.'
    if scene == 'count':
        return 'Measured rod: the same 3 links on each side', 'Real readings from the laboratory, the same on both sides.'+('' if film.stopped else ' Any difference later comes from where pairs 4 to 6 stand.')
    if scene == 'start':
        return 'Measured rod: one start', f"Both sides start from the same centred circle, radius {film.top['start']['radius_mm']:g} mm, permittivity {film.top['start']['permittivity']:g}. The score of the new link takes the place of the grid."
    if scene == 'warm':
        return f'Measured rod: warm-up at {ghz[0]} GHz', 'The warm-up moves only the centre, the radius and the material.'
    if scene == 'stage':
        title = f'Measured rod: frequency stage {k} of 5'
        if film.fix and k < 5 and p[4] >= .5:
            taken = X['stages'][k-1]['iterations']
            return title, ('Already under the 20% stop mark, so the fit takes no step here.' if not taken else f"Under the 20% stop mark after {taken} iteration{'' if taken == 1 else 's'}, so this stage ends.")+' Both sides are still the same fit.'
        if k == 5 and p[4] >= .5:
            return title, f"Still the same fit on both sides. Area error: {percent(end(X, 3)['area'])}. Error on withheld links: {percent(end(X, 3)['withheld'])}."+(' The outline crosses itself.' if film.broken else ' It got stuck before settling.' if film.fix else '')
        return title, (f'Fit the {ghz[0]} GHz readings with {film.free[0]} numbers free. Both sides are still the same fit.' if k == 1 else
                       f'Add {ghz[k-1]} GHz, now with {film.free[k-1]} numbers free. Keep every earlier frequency and go on from the outline on screen.')
    if scene == 'choose':
        title = f'Measured rod: pair {k}, preset on the left, chosen on the right'
        if p[1] == 0:
            return title, 'No new reading yet. The right fit scores every link that was measured and is still unused: how much would it shrink the doubt?'
        return title, f"Left: {words(P['measured'][k-1], True)}, fixed in advance. Right: {words(X['measured'][k-1], True)}, the best score."
    if scene == 'pair':
        title = f'Measured rod: adding pair {k}'
        if p[4] >= .5:
            return title, told(k)+('' if not film.fix else ' Neither fit has settled.' if k == 6 else ' Right found no better step, so its shape stays.' if not X['stages'][k+1]['iterations'] else '')
        if film.fix and p[3] > 0 and 'before' in X['stages'][k+1]:
            return title, 'Both fits get stuck first. They go on with a second step rule, added after the run had shown this. The links stay the same.'
        return title, (f'Now the reading is opened. On each side, transmitter {k} sends and only receiver {k} listens.' if p[3] == 0 else
                       'Go on from the outline on screen, with no restart. All five frequencies stay in use.')
    if film.fix:
        a, b = end(P, 6), end(X, 6)
        return 'Measured rod: six links each', (f"Area error: {percent(a['area'])} against {percent(b['area'])}, or {percent(a['moved'])} against {percent(b['moved'])} from the place all readings suggest. "
                                                f"Withheld links: {percent(a['withheld'])} against {percent(b['withheld'])}.")
    return 'Measured rod: six links each', told(6)


def frame(figure, film, state):
    import matplotlib.pyplot as plt
    figure.clear()
    scene, index, p = state
    place = lambda x, y, w, h: figure.add_axes([x/WIDE, y/HIGH, w/WIDE, h/HIGH])
    say = lambda x, y, text, size, **k: figure.text(x/WIDE, y/HIGH, text, fontsize=px(size), **{**dict(color=INK, va='baseline'), **k})
    title, line = heading(film, scene, index, p)
    say(28, 956, title, 30, fontweight='bold')
    say(28, 925, line, 20, color=MUTED)
    say(1572, 958, f"measured data · {SOLVER} · {'failed test, no comparison' if film.stopped else 'one rod, neither fit settled' if film.fix else 'one rod, no ranking'}", 17, color=MUTED, ha='right')
    for arm, left in zip(ARMS, (0, WIDE//2)):
        half = Half(film, arm, left, state, place, say, plt)
        half.ring()
        if scene in A.INTRO:
            half.matrix(), half.who_hears_whom()
        else:
            half.scores(), half.gap(), half.loss(), half.orders(), half.errors()
    figure.add_artist(plt.Line2D([.5, .5], [.06, .9], color=SPINE, lw=1))
    key = place(28, 8, 1560, 30)
    key.axis('off'), key.set_xlim(0, 1560), key.set_ylim(0, 30)
    line = lambda **k: lambda x: key.plot([x, x+26], [15, 15], **k)
    dot = lambda *a, **k: lambda x: key.plot([x+13], [15], *a, **k)
    items = [('fitted shape', 142, line(color=AMBER, lw=3.5)), ('published rod', 152, line(color=INK, lw=1.8, ls=(0, (3, 2)))),
             ('missing or added area', 222, line(color=WAS, lw=11, solid_capstyle='butt')), ('transmitter', 130, dot('o', ms=10, color=ORANGE)),
             ('receiver', 108, dot('s', ms=9, color=GREEN))]
    if scene in A.INTRO:
        items += [('link between two sites', 0, dot('s', ms=11, color=BLUE))]
    else:
        items += [('link already used', 176, dot('o', ms=7, color=SURFACE, mec=INK, mew=1.2))]
        items += [('outline crosses itself', 224, dot('X', ms=11, color=V.FAIL, mec=SURFACE, mew=.6))] if film.marks else []
        items += [] if film.stopped else [
                  ('chosen pair', 140, lambda x: [key.plot([x+13], [15], 'o', ms=11, color='none', mec=c, mew=w) for c, w in ((INK, 4), ('white', 1.8))]),
                  ('no score', 118, lambda x: key.plot([x+13], [15], 's', ms=11, color=BLANK, mec=SPINE, mew=1))]
        items += [('trial shapes, also scored', 0, line(color=VIOLET, lw=1.8)) if scene == 'choose' and not film.stopped else
                  ('loss at start, end of a stage', 0, lambda x: key.plot([x+4, x+22], [15, 15], 'o', ms=8, color=SURFACE, mec=NOW, mew=1.6) and key.plot([x+22], [15], 'o', ms=8, color=NOW))]
    x = 0
    for text, wide, draw_ in items:
        draw_(x)
        key.text(x+34, 15, text, fontsize=px(16), color=MUTED, va='center')
        x += wide


class Half(A.Half):
    """One side at one moment. ``choice``: pair, how visible the trial shapes and the map are, how far the new place is marked."""

    def __init__(self, film, arm, left, state, place, say, plt):
        scene, index, p = state
        last = film.facts[arm]['last']
        self.over = scene in ('choose', 'pair') and index > last or scene == 'end' and last < 6
        self.choice = (index, *p[:2]) if scene == 'choose' and not self.over else None
        self.map = None
        if arm == 'X' and last > 3:                                      # the saved score map on screen: its pair, how visible, how far the pick is marked
            self.map = (last, 1., 1.) if self.over else dict(pair=(index, 1., 1.), end=(6, 1., 1.)).get(scene)
            if self.choice and p[0] >= .5:
                self.map = index, 2*p[0]-1, p[1]
            elif self.choice and index > 4:                              # the map of the choice before fades out first
                self.map = index-1, 1-2*p[0], 1.
        if self.over:
            state = (*(('stage', 5) if last == 3 else ('pair', last)), (1.,)*5)
        elif self.choice:                                                # a choice changes no reading and no outline: the finished last scene stays
            state = (*(('stage', 5) if index == 4 else ('pair', index-1)), (1.,)*5)
        plain = lambda x, y, text, size, **k: say(x, y, text.replace('true outline', 'published rod').replace('where it is largest', 'of the fitted outline' if self.tiny else 'where it is largest'), size, **k)
        V.Half.__init__(self, film, arm, left, state, place, plain, plt)
        self.tiny = bool(self.shown) and self.facts['states'][self.done]['radius'] < 5   # mm: too small to see in the ring, so the close-up shows it whole
        self.diagnosis = arm == 'P' and film.broken and scene in ('choose', 'pair', 'end')
        self.stations = self.facts['stations']

    # The two rings in their true proportion: transmitters at 72 cm, receivers at 76 cm.
    def spot(self, angle, kind):
        return SCALE*self.film.top[f'{kind}_radius_mm']/10*np.exp(1j*np.deg2rad(angle))

    def ring(self):
        import shapely.affinity
        left, say, plt, data, size = self.left, self.say, self.plt, self.data, SCALE*ZOOM
        say(left+28, 878, ARMS[self.arm], 28, fontweight='bold')
        note = ('diagnosis only, from an outline that crosses itself' if self.diagnosis else 'all six places were fixed in advance') if self.arm == 'P' else ('stopped: its first choice failed' if self.facts['last'] == 3 else f"stopped: the choice of pair {self.facts['last']+1} failed") if self.over else 'three given links, then one choice at a time'
        say(left+(232 if self.arm == 'P' else 168), 878, note, 18, color=V.FAIL if self.diagnosis or self.over else MUTED)
        ax = self.place(left+20, 494, 384, 384)
        ax.axis('off'), ax.set_aspect('equal'), ax.set_xlim(-V.REACH, V.REACH), ax.set_ylim(-V.REACH, V.REACH)
        for kind in ('tx', 'rx'):
            ax.add_patch(plt.Circle((0, 0), abs(self.spot(0, kind)), fill=False, ec=SPINE, lw=1.1, zorder=1))
        for k, alpha in self.shown:
            self.fill(ax, shapely.affinity.scale(self.difference(k), size, size, origin=(0, 0)), color=WAS, alpha=.8*alpha, zorder=2)
        curves = [('truth', 1, dict(color=INK, lw=1.7, ls=(0, (3, 2)), zorder=5))]+[(f'{self.arm}_{k}_outline', a, dict(color=AMBER, lw=3, zorder=4)) for k, a in self.shown]
        if self.choice and self.arm == 'X':
            curves += [(f"X_{self.choice[0]}_trial_{k}", .9*self.choice[1], dict(color=VIOLET, lw=1.5, zorder=4.5)) for k in range(self.facts['picks'][str(self.choice[0])]['trials'])]
        for name, alpha, look in curves:
            z = size*np.append(data[name], data[name][0])
            ax.plot(z.real, z.imag, alpha=alpha, solid_joinstyle='round', **look)
        self.sensors(ax)
        if self.scene == 'count':
            for t, r in self.links:
                a, b = self.spot(self.stations[t][0], 'tx'), self.spot(self.stations[r][1], 'rx')
                way = (b-a)/abs(b-a)
                self.arrow(ax, a+3.2*way, b-3.2*way, BLUE, self.p[0], 2.6, bend=.42 if ((b-a).conjugate()*(-a)).imag > 0 else -.42)
        now = self.sending()
        if now:
            self.beams(ax, *now)
        text, colour = f'rod drawn {ZOOM} times larger than the rings', MUTED
        if self.shown:
            fact = self.facts['states'][self.done]
            text = f"permittivity {fact['permittivity']:.2f}, published {self.film.top['truth']['permittivity']:g}"
            if fact['crosses']:
                text, colour = text.split(',')[0]+', the outline crosses itself', V.FAIL
        say(left+212, 484, text, 15.5, color=colour, ha='center')

    def sensors(self, ax):
        """Each sensor where it stood: transmitters on the inner ring with their numbers inside, receivers on the outer ring, numbers outside."""
        count = self.pairs+(1 if self.choice and self.choice[2] > 0 else 0)
        marks = {'tx': [], 'rx': []}
        for k, pair in enumerate(self.stations[:count]):
            coming = self.choice and k == self.pairs
            alpha = self.p[k] if self.scene == 'sites' else self.choice[2] if coming else 1
            new = coming or (self.scene == 'pair' and k == count-1 and not self.choice and not self.over) or self.scene in A.INTRO
            for kind, angle, look in zip(marks, pair, (dict(marker='o', ms=12.5 if new else 11, color=ORANGE), dict(marker='s', ms=10.5 if new else 9, color=GREEN))):
                z = self.spot(angle, kind)
                ax.plot(z.real, z.imag, ls='', mec=INK if new else SURFACE, mew=1.4, alpha=alpha, zorder=8, **look)
                marks[kind].append((angle % 360, str(k+1), alpha, new))
        for kind, radius in (('tx', 24.8), ('rx', 35.6)):
            groups = []                                                  # numbers that would touch share one label
            for mark in sorted(marks[kind]):
                if groups and mark[0]-groups[-1][-1][0] < 6:
                    groups[-1].append(mark)
                else:
                    groups.append([mark])
            if len(groups) > 1 and groups[0][0][0]+360-groups[-1][-1][0] < 6:
                groups[0] = [(m[0]-360, *m[1:]) for m in groups.pop()]+groups[0]
            for group in groups:
                old = [m for m in group if m[2] >= .5] or group
                z = radius*np.exp(1j*np.deg2rad(np.mean([m[0] for m in old])))
                ax.text(z.real, z.imag, ','.join(sorted(m[1] for m in old)), fontsize=px(20 if len(old) == 1 else 18), ha='center', va='center',
                        fontweight='bold' if any(m[3] for m in old) else 'normal', color=INK, alpha=max(m[2] for m in old), zorder=10)

    def beams(self, ax, t, receivers, u):
        """Out from the transmitter to the rod, then on to the one receiver that listens."""
        aim = SCALE*ZOOM*self.data['truth'].mean()
        out, back, fade = min(1, u/.4), float(np.clip((u-.4)/.42, 0, 1)), 1-V.ease((u-.9)/.1)
        a = self.spot(self.stations[t][0], 'tx')
        if out > .06 and fade > 0:
            self.arrow(ax, a+.07*(aim-a), a+max(.09, out*.93)*(aim-a), ORANGE, fade*(1 if back == 0 else .55), 3.4, size=17)
        for r in receivers if back > .06 and fade > 0 else ():
            b = self.spot(self.stations[r][1], 'rx')
            self.arrow(ax, aim+.07*(b-aim), aim+max(.09, back*.93)*(b-aim), GREEN, fade, 3.4, size=17)

    def gap(self):
        """The panel of the other films. A tiny outline fills the close-up as a whole, in true shape, with its crossings marked."""
        from matplotlib.patches import Rectangle
        super().gap()
        if not self.tiny:
            return
        near, whole, _, ruler = self.plt.gcf().axes[-4:]
        z, fact = self.data[f'{self.arm}_{self.done}_outline'], self.facts['states'][self.done]
        middle, alpha = complex(z.real.max()+z.real.min(), z.imag.max()+z.imag.min())/2, max(a for _, a in self.shown)
        size = 1.15*max(np.ptp(z.real), np.ptp(z.imag))/2
        near.clear(), near.set_xticks([]), near.set_yticks([]), near.set_xlim(-size, size), near.set_ylim(-size, size)
        near.set_facecolor(WAS)                                          # all around it, the published rod is missing
        w = np.append(z, z[0])-middle
        near.fill(w.real, w.imag, color=SURFACE, lw=0, alpha=alpha, zorder=1), near.plot(w.real, w.imag, color=AMBER, lw=2.4, alpha=alpha, zorder=4)
        for x, y in fact['where'][:1]:                                   # the crossings of one neck lie closer together than a pixel
            near.plot(x/10-middle.real, y/10-middle.imag, 'o', ms=17, color='none', mec=V.FAIL, mew=2.6, alpha=alpha, zorder=6)
        for patch in [p for p in whole.patches if isinstance(p, Rectangle)]:
            patch.remove()
        most = z[int(np.argmax(np.abs(self.data[f'{self.arm}_{self.done}_gap'])))]   # the small picture is centred there
        whole.add_patch(Rectangle(((middle-most).real-size, (middle-most).imag-size), 2*size, 2*size, fill=False, ec=INK, lw=1.1, alpha=alpha, zorder=4))
        bar = max(v for v in (.5, 1, 2, 5) if v < 11.5*size)
        ruler.clear(), ruler.axis('off'), ruler.set_xlim(0, 96), ruler.set_ylim(0, 40)
        long = 156*bar/(20*size)
        ruler.plot([0, 0, 0, long, long, long], [10, 2, 6, 6, 2, 10], color=INK, lw=1.4), ruler.text(0, 16, f'{bar:g} mm', fontsize=px(15), color=MUTED)

    def scores(self):
        """The saved score of every link that was measured and still unused. Blank: never measured, already used, or withheld for the check."""
        from matplotlib.colors import LinearSegmentedColormap
        left, say, (n, shown, picked) = self.left, self.say, self.map or (None, 0., 0.)
        heard = sum(v >= .5 for v in self.fresh.values())
        say(left+28, 846, f'{heard} links', 18, fontweight='bold')
        ax = self.place(left+486, 548, 264, 264)
        ax.set_facecolor(SURFACE), ax.set_xlim(-5, 355), ax.set_ylim(-2.5, 357.5)
        ticks = (0, 90, 180, 270)
        ax.set_xticks(ticks), ax.set_yticks(ticks), ax.set_xticklabels([f'{v}°' for v in ticks]), ax.set_yticklabels([f'{v}°' for v in ticks])
        ax.tick_params(colors=MUTED, labelsize=px(15), length=3, color=SPINE, pad=4)
        for spine in ax.spines.values():
            spine.set(color=SPINE)
        say(left+618, 508, 'transmitter angle', 15, color=MUTED, ha='center'), say(left+427, 680, 'receiver angle', 15, color=MUTED, rotation=90, ha='center', va='center')
        for tx, rx in self.facts['measured'][:n-1 if n and not self.over else self.pairs]:
            ax.plot(tx, rx, 'o', ms=7, color=SURFACE, mec=INK, mew=1.2, zorder=3, clip_on=False)
        if n is None:
            note, lines = (('stays empty on this side', ('This side never chooses', 'All places were preset,', 'so nothing is scored')) if self.arm == 'P' else
                           ('stays empty: the choice failed', ('No score', 'The choice of pair 4 failed,', 'so no link was ever scored')) if self.over else
                           ('empty until the first choice, pair 4', ('No score yet', 'Nothing is scored before', 'the choice of pair 4')))
            for k, line in enumerate(lines):                             # between the links of the start and of the preset pairs
                ax.text(16, 146-27*k, line, fontsize=px(18 if k == 0 else 15.5), color=INK if k == 0 else MUTED, fontweight='bold' if k == 0 else 'normal', zorder=4)
        else:
            pick, sheet = self.facts['picks'][str(n)], self.data[f'X_{n}_scores']
            ramp = LinearSegmentedColormap.from_list('score', RAMP)
            note = (f'latest map: it chose pair {n}'+(', the last one' if n == 6 else '') if not self.choice or n != self.choice[0] else
                    f'the best place for pair {n} is marked' if picked > 0 else f"scoring {pick['open']:,} links for pair {n}")
            ax.add_patch(self.plt.Rectangle((-5, -2.5), 360, 360, color=BLANK, lw=0, alpha=shown, zorder=.5))
            ax.imshow(np.ma.masked_invalid(sheet.T), extent=(-5, 355, -2.5, 357.5), origin='lower', aspect='auto', cmap=ramp, vmin=pick['low'], vmax=pick['high'], alpha=shown, interpolation='nearest', zorder=1)
            if picked > 0:
                tx, rx = pick['pair']
                ax.plot([tx, tx, -5], [-2.5, rx, rx], color=INK, lw=1, ls=(0, (2, 2)), alpha=.8*picked*shown, zorder=3)
                for colour, wide in ((INK, 5), ('white', 2.2)):
                    ax.plot(tx, rx, 'o', ms=15, color='none', mec=colour, mew=wide, alpha=picked*shown, zorder=5, clip_on=False)
                ax.plot(tx, -2.5, 'o', ms=10, color=ORANGE, mec=SURFACE, mew=1, alpha=picked*shown, zorder=6, clip_on=False)
                ax.plot(-5, rx, 's', ms=9, color=GREEN, mec=SURFACE, mew=1, alpha=picked*shown, zorder=6, clip_on=False)
            bar = self.place(left+560, 486, 116, 9)
            bar.imshow(np.linspace(0, 1, 64)[None], cmap=ramp, aspect='auto', alpha=shown), bar.axis('off')
            digits = 1 if pick['high'] >= 1 else 3
            say(left+552, 485, f"lowest {pick['low']:.{digits}f}", 14, color=MUTED, ha='right', alpha=shown), say(left+684, 485, f"{pick['high']:.{digits}f} highest", 14, color=MUTED, alpha=shown)
            say(left+750, 848, f'Pair {n}', 26, fontweight='bold', ha='right')
        say(left+436, 852, 'Score of the new link', 18, fontweight='bold')
        say(left+436, 831, note, 15.5, color=MUTED if n is None else INK)

    def loss(self):
        """The loss at the start and end of every stage so far. No line to reach: the noise of these readings is not known."""
        left, say, (low, high) = self.left, self.say, self.film.span
        say(left+330, 456, 'Loss', 18, fontweight='bold')
        say(left+384, 456, 'smaller is better', 15.5, color=MUTED)
        say(left+330, 437, 'squared gap to the readings,', 15.5, color=MUTED)
        say(left+330, 419, 'as a share of their size', 15.5, color=MUTED)
        ax = self.place(left+374, 220, 218, 188)
        say(left+324, 314, 'Loss', 16, rotation=90, ha='center', va='center')
        ax.set_yscale('log'), ax.set_xlim(.4, 8.6), ax.set_ylim(low, high), ax.set_facecolor(SURFACE), ax.minorticks_off()
        ticks = 10.**np.arange(round(np.log10(low)), round(np.log10(high))+1)
        ax.set_yticks(ticks), ax.set_yticklabels([f'{v:g}' for v in ticks])
        ax.set_xticks(range(1, 9)), ax.set_xticklabels((*self.film.ghz, '4', '5', '6'))
        ax.tick_params(colors=MUTED, labelsize=px(14), length=3, color=SPINE, pad=3)
        for side, spine in ax.spines.items():
            spine.set(color=SPINE, visible=side in ('left', 'bottom'))
        for v in ticks[1:]:
            ax.plot([.4, 8.6], [v, v], color=SPINE, lw=.6, alpha=.7, zorder=0)
        ax.axvline(5.5, color=SPINE, lw=1, zorder=0)
        now = self.new-1                                                 # the stage on screen, 1 to 8
        for j, stage in enumerate(self.facts['stages'], 1):
            begun, end = (1, 1) if j < now or self.scene == 'end' else (self.p[3], max(0, 2*self.p[4]-1)) if j == now else (0, 0)
            if begun > 0:
                if end > 0:
                    ax.plot([j, j], [stage['start'], stage['end']], color=WAS, lw=3.4, alpha=end, zorder=1)
                ax.plot(j, stage['start'], 'o', ms=6.5, color=SURFACE, mec=NOW, mew=1.5, alpha=begun, zorder=3)
            if end > 0:
                ax.plot(j, stage['end'], alpha=end, zorder=4, ls='', **(dict(marker='o', ms=7.5, color=NOW) if stage['valid'] else dict(marker='X', ms=9.5, color=V.FAIL, mec=SURFACE, mew=.6)))
        say(left+374+218*2.6/8.2, 186, 'GHz added', 14, color=MUTED, ha='center'), say(left+374+218*6.6/8.2, 186, 'pairs', 14, color=MUTED, ha='center')
        if self.scene == 'warm' and self.p[4] >= .5:
            say(left+330, 163, f"{self.facts['states'][1]['iterations']} iterations in the warm-up", 15.5, color=MUTED)
        elif now >= 1 and (self.p[4] >= .5 or self.scene == 'end'):
            stage = self.facts['stages'][now-1]
            say(left+330, 163, f"loss ends at {three(stage['end'])}, {stage['iterations']} iteration{'' if stage['iterations'] == 1 else 's'}", 15.5)
            say(left+330, 142, (ending(stage) if self.film.fix else f"about {100*np.sqrt(stage['end']):.0f}% off the readings") if stage['valid'] else 'not valid: it crosses itself', 15.5, color=MUTED if stage['valid'] else V.FAIL)

    def orders(self):
        """The size of each outline order. Two numbers belong to each; the other four are the centre, the radius and the material."""
        left, say, film = self.left, self.say, self.film
        stage = self.index if self.scene == 'stage' else 5 if self.scene in ('pair', 'end') else 0
        say(left+630, 456, 'Outline detail', 18, fontweight='bold')
        say(left+630, 437, 'orders, % of radius', 15.5, color=MUTED)
        ax = self.place(left+664, 178, 82, 248)
        ax.axis('off'), ax.set_xlim(0, 1), ax.set_ylim(11.5, -.5)
        size = self.data[f'{self.arm}_{self.done}_orders']
        for row, (order, opens) in enumerate(zip(V.ORDERS, film.opens)):
            y = 426-248*(row+.5)/12-5
            free = 1. if stage > opens+1 or stage == 5 > opens else self.p[0] if stage == opens+1 and self.scene == 'stage' else 0.
            say(left+656, y, f'{order:+d}'.replace('-', '\u2212'), 14, color=INK if free else MUTED, ha='right')
            ax.barh(row, 1, height=.7, color=WAS if free else SURFACE, ec=SPINE, lw=.8, zorder=1)
            if free:
                ax.barh(row, size[row]/film.most, height=.7, color=NOW, lw=0, zorder=2, alpha=free)
                say(left+784, y, f'{size[row]:.0f}', 14, color=INK, ha='right', alpha=free)
            else:
                say(left+705, y, f'at {film.ghz[opens]} GHz' if opens < 5 else 'held at 0', 12, color=MUTED, ha='center')
        say(left+630, 146, f'{film.free[stage-1] if stage else 4} of 28 free', 15.5)

    def errors(self):
        left, say, states, top = self.left, self.say, self.facts['states'], self.film.top
        say(left+28, 112, 'Area error', 18, color=MUTED), say(left+28, 50, 'Withheld error', 15, color=MUTED)
        for k, n in enumerate(COUNTS):
            x, end = left+150+104*k, 6+k                                 # the last state of each pair count
            last = self.done == end or k == 0 and self.done < 6
            say(x, 112, f'{n} pairs', 17, color=INK if last else MUTED)
            if end < len(states) and self.done >= end:
                look = dict(color=V.FAIL if states[end]['crosses'] else INK if last else MUTED, fontweight='bold' if last else 'normal')
                say(x, 78, percent(states[end]['area']), 25 if last else 21, **look), say(x, 50, percent(states[end]['withheld']), 17, **look)
            elif k == 0:
                say(x, 78, percent(states[self.done]['area']), 21), say(x, 50, 'not yet', 16, color=MUTED)
        if self.over:
            head, body = 'Stopped', f"with {self.facts['last']} links"
        elif self.choice or self.scene == 'pair':
            n = self.choice[0] if self.choice else self.index
            head = f'Pair {n}'+(', preset' if self.arm == 'P' else '')
            body = words(self.facts['measured'][n-1], short=True) if not self.choice or self.choice[2] > 0 else 'waiting' if self.arm == 'P' else 'choosing'
        elif self.scene == 'stage':
            head, body = f'Up to {self.film.ghz[self.index-1]} GHz', f'{self.film.free[self.index-1]} numbers'
        else:
            head, body = dict(start=('Start', f"{top['start']['radius_mm']:g} mm circle"), warm=('Warm-up', f'{self.film.ghz[0]} GHz'), end=('Six pairs', '6 links'))[self.scene]
        say(left+590, 112, head, 18, color=MUTED), say(left+590, 78, body, 23 if len(body) < 13 else 20, fontweight='bold')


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
        state = A.moment('crossed', k/FPS)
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
    chosen = STARTS[[x[:2] for x in SCENES].index(('choose', 4))]+3.6
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(chosen), '-i', str(film), '-frames:v', '1', '-vf', 'scale=1600:-2:flags=lanczos', '-q:v', '3',
                    str(out/'video'/'rod.jpg')], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('what', choices=('prepare', 'render', 'page'))
    parser.add_argument('--work', type=Path, required=True, help='a folder for the prepared states, the parts and the stills')
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--stills', nargs='*', type=float)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.what == 'prepare':
        prepare(args.source, args.work)
    elif args.what == 'page':
        page(args.work, args.out or args.work)
    else:
        render(args.work, args.out or args.work, args.stills, args.workers)
