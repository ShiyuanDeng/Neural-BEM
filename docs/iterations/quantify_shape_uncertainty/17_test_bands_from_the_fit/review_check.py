"""Reviewer's check of the bands from the fit (reviewer-fable, 29 December 2026). No draw and no fit.

Part 1 recounts the report from the saved scores and compares the summary and the table.
Part 2 checks the order: plan, check draw, main run, freeze, scoring.
Part 3 rebuilds every band from the frozen fit and spread alone, scores it again, and recomputes the spread from
       the fit (one sensitivity solve per saved fit).
Part 4 asks how much of the band the truth used, what a per-fit constant for the whole outline would give, whether
       anything the fit can see ranks the fits, and what makes the wide points on circles. Truth scores only.
Part 5 reads the ten-number fits that the placement study saved on the other four shapes at the same three pairs.

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/quantify_shape_uncertainty/17_test_bands_from_the_fit/review_check.py
"""
import csv, json, subprocess, time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import shapely
from scipy.spatial import cKDTree
from scipy.stats import binomtest, spearmanr
from experiments.choose_next_pair import checked_fit as K, scene as S, table as T
from experiments.choose_next_pair import replay_wider_a as W
from experiments.quantify_shape_uncertainty import family as F
from experiments.test_bands_from_the_fit import band as B, run as R

t0 = time.time()
OUT = Path('results/shape_uncertainty/2026-12-29_test_bands_from_the_fit')
frozen = json.loads((OUT/'coverage/classification.json').read_text())
scores = json.loads((OUT/'coverage/scores.json').read_text())
summary = json.loads((OUT/'coverage/summary.json').read_text())
table = list(csv.DictReader((OUT/'coverage/draws.csv').open()))
SHAPES = ('kite', 'circle')
of = lambda rows, shape: [r for r in rows if r['shape'] == shape]
rank = lambda a, b: spearmanr(a, b).statistic
spread = lambda v: f"mean {np.mean(v):.3f}, median {np.median(v):.3f}, {np.min(v):.3f} to {np.max(v):.3f}"

print('PART 1. Recount from the saved scores')
assert [(r['shape'], r['draw']) for r in frozen] == [(r['shape'], r['draw']) for r in scores] and len(scores) == 200
for shape in SHAPES:
    rows = of(scores, shape)
    print(f'  {shape}: {len(rows)} draws, {sorted(r["draw"] for r in rows) == list(range(1, 101))} that they are draws 1 to 100; fit failures or errors {sum(bool(r["errors"]) for r in rows)}')
    for key, name in (('local', 'fit only'), ('fixed', 'fixed')):
        hits = sum(r[key]['hit'] for r in rows)
        low, high = binomtest(hits, len(rows)).proportion_ci(method='wilson')
        width = [r[key]['width_mm'] for r in rows]
        print(f"    {name}: {hits} of {len(rows)} ({100*low:.1f} to {100*high:.1f}%), width {spread(width)} mm, misses beyond 0.25 mm {sum(r[key]['worst_mm'] > .25 for r in rows)}; "
              f"summary file {summary[shape]['overall'][key]['hits']}, table {sum(r[key+'_hit'] == 'True' for r in of(table, shape))}")
        print(f"      missed draws: {[(r['draw'], round(r[key]['width_mm'], 3), r[key]['covered'], round(r[key]['worst_mm'], 3), round(r['needed_half_mm'], 3)) for r in rows if not r[key]['hit']]}"
              if key == 'local' else f"      missed draws: {[r['draw'] for r in rows if not r[key]['hit']]}, worst {max(r[key]['worst_mm'] for r in rows):.3f} mm")
    need = np.sort([r['needed_half_mm'] for r in rows])
    print(f"    needed half-width: {spread(need)} mm, 91st, 95th and 98th of 100 sorted {need[90]:.3f}, {need[94]:.3f}, {need[97]:.3f}")
    print(f"    fit only wins that the fixed band misses {sum(r['local']['hit'] and not r['fixed']['hit'] for r in rows)}, the reverse {sum(r['fixed']['hit'] and not r['local']['hit'] for r in rows)}; "
          f"fit-only band narrower than 5.660 mm in {sum(r['local']['width_mm'] < 5.66 for r in rows)} draws, at most 4 mm in {sum(r['local']['width_mm'] <= 4 for r in rows)}")
    ordered = sorted(rows, key=lambda r: (r['noise_ss'], r['draw']))
    for i in range(4):
        g = ordered[25*i:25*i+25]
        print(f"    noise quarter {i+1}: mean noise {np.mean([r['noise_ss'] for r in g]):.2f}; fit only {sum(r['local']['hit'] for r in g)}/25 at {np.mean([r['local']['width_mm'] for r in g]):.3f} mm; "
              f"fixed {sum(r['fixed']['hit'] for r in g)}/25; needed half-width {np.mean([r['needed_half_mm'] for r in g]):.3f} mm")
    print(f"    rank correlation of the fit-only width with the noise {rank([r['local']['width_mm'] for r in rows], [r['noise_ss'] for r in rows]):+.2f}, "
          f"with the needed half-width {rank([r['local']['width_mm'] for r in rows], [r['needed_half_mm'] for r in rows]):+.2f}")
    ratio = [r['singular_ratio'] for r in rows]
    print(f"    near-blind flag {sum(r['near_blind'] for r in rows)}, singular ratio {min(ratio):.6f} to {max(ratio):.5f}; speed-floor flag {sum(r['speed_floor'] for r in rows)}; "
          f"arc-weighted nominal width mean {np.mean([r['arc_width_mm'] for r in rows]):.3f} mm; widest local width up to {max(r['max_width_mm'] for r in rows):.3f} mm (draw {max(rows, key=lambda r: r['max_width_mm'])['draw']})")
    full = of(frozen, shape)
    print(f"    all valid {all(r['record']['fit']['valid'] for r in full)}, all stationary {all(r['stationary'] for r in full)}, all below the misfit limit {all(r['fit_pass'] for r in full)}; "
          f"continuation ran on {sum('before_continuation' in r['record'] for r in full)}; step-limit stops {[r['draw'] for r in full if r['record']['fit']['stop'] == 'step limit']}")
for label, group in (('speed ratio at most 0.101', [r for r in of(scores, 'circle') if r['speed_floor']]), ('above 0.101', [r for r in of(scores, 'circle') if not r['speed_floor']])):
    print(f"  circle, {label}: {len(group)} fits; fit only {sum(r['local']['hit'] for r in group)} at {np.mean([r['local']['width_mm'] for r in group]):.3f} mm; fixed {sum(r['fixed']['hit'] for r in group)}; "
          f"needed half-width {np.mean([r['needed_half_mm'] for r in group]):.3f} mm; median of the widest local width {np.median([r['max_width_mm'] for r in group]):.3f} mm")
check = json.loads((OUT/'check/scores.json').read_text())[0]
print(f"  check draw (circle 0): fit only hit {check['local']['hit']} at {check['local']['width_mm']:.3f} mm; fixed hit {check['fixed']['hit']}, worst {check['fixed']['worst_mm']:.3f} mm")

print('\nPART 2. Order of plan, draws, freeze and scoring')
git = lambda *a: subprocess.check_output(('git',)+a, text=True).strip()
stamp = lambda path: datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).strftime('%H:%M:%S.%f')[:-3]
pushes = {line.split()[0]: line.split('{')[1].split('}')[0][11:19] for line in git('reflog', 'show', '--date=iso', 'origin/organised').split('\n')[:40]}
for mode in ('check', 'coverage'):
    state = json.loads((OUT/mode/'state.json').read_text())
    rev = state['revision']
    print(f"  {mode}: started {state['started'][11:23]} at revision {rev[:9]}, committed {git('show', '-s', '--format=%cd', '--date=format:%H:%M:%S', rev)}, pushed {pushes.get(rev[:9])}; "
          f"files: readings {stamp(OUT/mode/'signals.json')}, frozen bands {stamp(OUT/mode/'classification.json')}, scores {stamp(OUT/mode/'scores.json')}")
print(f"  files changed between the two revisions: {git('diff', '--name-only', 'b69e83583', 'b8cd37f43').split()}")
print(f"  plan and code in the first revision: {[p for p in git('show', '--name-only', '--format=', 'b69e83583').split() if 'test_bands_from_the_fit' in p]}")
print(f"  seed in the plan equals the seed in the code and in the state: {str(R.ENTROPY) in Path('docs/iterations/quantify_shape_uncertainty/17_test_bands_from_the_fit/plan.md').read_text() and str(R.ENTROPY) == state['entropy']}")


def keys(value):
    if isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from keys(v)


truth_words = {'hit', 'covered', 'worst_mm', 'needed_half_mm', 'noise_ss', 'quarter'}
same = lambda a, b: all(a[k] == b[k] for k in ('speed_ratio', 'speed_floor', 'singular_ratio', 'near_blind', 'arc_width_mm', 'max_width_mm', 'fixed_radius_mm')) \
    and a['local']['width_mm'] == b['local']['width_mm'] and a['fixed']['width_mm'] == b['fixed']['width_mm']
print(f"  frozen records holding a scoring field: {sum(bool(truth_words & set(keys(r))) for r in frozen)} of 200; frozen values unchanged in the scores: {sum(same(a, b) for a, b in zip(frozen, scores))} of 200")



def evenly_spaced(q):
    """The same outline with its points evenly spaced along its length, cut back to the ten numbers. No truth."""
    count = len(B.BASIS)
    t = 2*np.pi*np.arange(count)/count
    z = B.BASIS@q[:-1]
    length = np.r_[0., np.cumsum(np.abs(np.diff(np.r_[z, z[0]])))]
    at = np.interp(length[-1]*np.arange(count)/count, length, np.r_[t, 2*np.pi])
    spectrum = np.fft.fft(np.exp(1j*np.outer(at, F.STORED))@(B.DIRECTIONS@q[:-1]))/count
    c = {k: spectrum[k % count] for k in (0, 1, -1, -2, 2)}
    turn = np.angle(c[1])                                                      # order 1 real and positive, as the family has it
    c = {k: v*np.exp(-1j*k*turn) for k, v in c.items()}
    return np.array([c[0].real, c[0].imag, c[1].real, c[-1].real, c[-1].imag, c[-2].real, c[-2].imag, c[2].real, c[2].imag, q[-1]])


print('\nPART 3. Every band rebuilt from the frozen fit and spread, and scored again')
pairs = S.AnglePairs(R.PAIRS)
points = {s: shapely.points(R.xy(R.samples(1000*S.LENGTH*R.truth(s).coefficients, 4096))) for s in SHAPES}
truth_xy = {s: R.xy(R.samples(1000*S.LENGTH*R.truth(s).coefficients, 4096)) for s in SHAPES}
rng = np.random.default_rng(17)
normal_draws = rng.standard_normal((10000, 10))
work, worst = [], dict(width=0., arc=0., hit=0, covered=0, worst=0., fixed=0, needed=0., root=0., other=0.)
for a, b in zip(frozen, scores):
    q, root = np.asarray(a['record']['fit']['q']), np.asarray(a['root'])
    normal, rows, speed = B.normal_rows(q)
    sd = 1000*np.linalg.norm(rows@root, axis=1)                                # one local standard deviation, mm
    fitted = R.polygon(q)
    region = B.local_band(q, root, {})
    again = R.containment(region, points[a['shape']])
    plain = R.containment(R.constant_band(fitted, a['fixed_radius_mm']), points[a['shape']])
    worst['width'] = max(worst['width'], abs(region.area/fitted.length-a['local']['width_mm']))
    worst['arc'] = max(worst['arc'], abs(2*B.MULTIPLIER*np.average(sd, weights=speed)-a['arc_width_mm']), abs(2*B.MULTIPLIER*sd.max()-a['max_width_mm']))
    worst['hit'] += again['hit'] != b['local']['hit']
    worst['covered'] += again['covered'] != b['local']['covered']
    worst['worst'] = max(worst['worst'], abs(again['worst_mm']-b['local']['worst_mm']))
    worst['fixed'] += plain['hit'] != b['fixed']['hit']
    worst['needed'] = max(worst['needed'], abs(R.required_half_width(fitted, points[a['shape']])-b['needed_half_mm']))
    J = B.residual_jacobian(q, pairs)                                           # one sensitivity solve at the saved fit; no fit
    fresh = B.covariance_factor(J, {})
    worst['root'] = max(worst['root'], np.abs(np.linalg.norm(rows@fresh, axis=1)/np.linalg.norm(rows@root, axis=1)-1).max())
    other = np.linalg.pinv(J*B.SCALES, rcond=1e-15)                              # a second route to the same spread
    worst['other'] = max(worst['other'], np.abs(np.linalg.norm((rows*B.SCALES)@other, axis=1)/np.linalg.norm(rows@root, axis=1)-1).max())
    # My own inside test: a truth point is held when it lies within the local half-width of its nearest fitted point.
    z = 1000*(B.BASIS@q[:-1])
    distance, nearest = cKDTree(R.xy(z)).query(truth_xy[a['shape']])
    unit = (rows@root)[::8]
    unit = unit/np.linalg.norm(unit, axis=1)[:, None]
    weak = np.linalg.norm(rows@root[:, :-1], axis=1)*1000                        # the spread without the weakest direction
    weak2 = np.linalg.norm(rows@root[:, :-2], axis=1)*1000                       # and without the two weakest
    values = np.linalg.svd(J*B.SCALES, compute_uv=False)
    data = np.asarray(a['record']['real'])+1j*np.asarray(a['record']['imag'])
    even = evenly_spaced(q)
    z_even = 1000*(B.BASIS@even[:-1])
    _, even_rows, even_speed = B.normal_rows(even)
    even_sd = 1000*np.linalg.norm(even_rows@B.covariance_factor(B.residual_jacobian(even, pairs), {}), axis=1)
    even_distance, even_nearest = cKDTree(R.xy(z_even)).query(truth_xy[a['shape']])
    work.append(dict(shape=a['shape'], draw=a['draw'], sd=sd, speed=speed, floor=a['speed_floor'], hit=b['local']['hit'],
                     used=float((distance/sd[nearest]).max()), used_weak=float((distance/weak[nearest]).max()), weak=weak,
                     whole=float(np.quantile(np.abs(normal_draws@unit.T).max(axis=1), .95)),
                     width=a['local']['width_mm'], needed=b['needed_half_mm'], M=a['record']['fit']['M'], noise=b['noise_ss'],
                     used_weak2=float((distance/weak2[nearest]).max()), weak2=weak2, blind=int((values/values[0] <= .01).sum()),
                     at_far=2*B.MULTIPLIER*sd[nearest[np.argmax(distance)]], order2=1000*np.hypot(q[7], q[8]),
                     even=dict(moved=max(cKDTree(R.xy(z)).query(R.xy(z_even))[0].max(), cKDTree(R.xy(z_even)).query(R.xy(z))[0].max()),
                               M=K.evaluate(even, pairs, data, T.ETA)[0], slowest=F.slowest(even, F.C), widest=2*B.MULTIPLIER*even_sd.max(),
                               arc=2*B.MULTIPLIER*np.average(even_sd, weights=even_speed), used=float((even_distance/even_sd[even_nearest]).max()),
                               needed=float(even_distance.max()))))
print(f"  200 bands rebuilt: largest difference in mean width {worst['width']:.1e} mm, in the arc-weighted and widest widths {worst['arc']:.1e} mm; "
      f"hits that differ {worst['hit']}, sample counts that differ {worst['covered']}, largest difference in the worst miss {worst['worst']:.1e} mm; "
      f"fixed-band hits that differ {worst['fixed']}; needed half-width {worst['needed']:.1e} mm")
print(f"  spread recomputed from each saved fit: largest relative difference in a local standard deviation {worst['root']:.1e}; by a second route (pseudo-inverse) {worst['other']:.1e}")
for shape, draw in (('kite', 1), ('circle', 91)):
    q = np.asarray(next(r for r in frozen if r['shape'] == shape and r['draw'] == draw)['record']['fit']['q'])
    J, step = B.residual_jacobian(q, pairs), rng.standard_normal(10)*B.SCALES
    by_difference = (S.rows(K.fields(q+1e-4*step, pairs)[0])-S.rows(K.fields(q-1e-4*step, pairs)[0]))/(2e-4*T.ETA)
    print(f"  sensitivity against a finite difference, {shape} {draw}: relative difference {np.linalg.norm(J@step-by_difference)/np.linalg.norm(J@step):.1e}")

print('\nPART 4. What the records say about the judgments (truth scores only)')
print('  a. How much of the band the truth used: the largest distance of a truth point from the fit, in local standard deviations of its nearest fitted point (the band is 4.28)')
for shape in SHAPES:
    g = of(work, shape)
    used = np.sort([w['used'] for w in g])
    mine = [w['used'] <= B.MULTIPLIER for w in g]
    print(f"    {shape}: median {np.median(used):.2f}, 91st, 95th and 98th of 100 sorted {used[90]:.2f}, {used[94]:.2f}, {used[97]:.2f}, largest {used[-1]:.2f}; "
          f"held by this nearest-point test {sum(mine)}, by the swept band {sum(w['hit'] for w in g)}, differing draws {[w['draw'] for w, m in zip(g, mine) if m != w['hit']]}")
    print(f"      multiplier that would have held exactly 95 of these 100: {used[94]:.2f}, a band {100*used[94]/B.MULTIPLIER:.0f}% as wide; exactly 91: {used[90]:.2f}")
    need = np.sort([w['needed'] for w in g])
    print(f"      for scale, a constant band tuned afterwards to hold 95 of 100 would be {2*need[94]:.3f} mm wide; the fit-only band averaged {np.mean([w['width'] for w in g]):.3f} mm")
print('  b. A constant for the whole outline from each fit alone: the 95% point of the largest standardised move along the outline, 10,000 draws of the same local model (no truth)')
for shape in SHAPES:
    g = of(work, shape)
    whole = [w['whole'] for w in g]
    print(f"    {shape}: constant {spread(whole)}; with it, held {sum(w['used'] <= w['whole'] for w in g)} of 100 (nearest-point test), "
          f"mean width about {np.mean([w['width']*w['whole']/B.MULTIPLIER for w in g]):.3f} mm; missed draws {[w['draw'] for w in g if w['used'] > w['whole']]}")
print('  c. Does anything the fit can see rank the fits? Rank correlation of the needed half-width with:')
for shape in SHAPES:
    g = of(work, shape)
    need = [w['needed'] for w in g]
    print(f"    {shape}: the fit's own misfit {rank(need, [w['M'] for w in g]):+.2f}; the fit-only width {rank(need, [w['width'] for w in g]):+.2f}; "
          f"the noise in the readings {rank(need, [w['noise'] for w in g]):+.2f}; the part of the noise the fit absorbed (noise minus misfit) {rank(need, [w['noise']-w['M'] for w in g]):+.2f}; "
          f"mean misfit {np.mean([w['M'] for w in g]):.1f}, mean absorbed {np.mean([w['noise']-w['M'] for w in g]):.1f}")
print('  d. The wide points. Per fit: share of the outline length with a full width above 20 mm; widest full width; the same without the weakest of the ten directions')
for label, g in (('kite', of(work, 'kite')), ('circle above the floor', [w for w in of(work, 'circle') if not w['floor']]), ('circle at the floor', [w for w in of(work, 'circle') if w['floor']])):
    share = [100*np.average(2*B.MULTIPLIER*w['sd'] > 20, weights=w['speed']) for w in g]
    widest = [2*B.MULTIPLIER*w['sd'].max() for w in g]
    arc = [2*B.MULTIPLIER*np.average(w['sd'], weights=w['speed']) for w in g]
    arc_weak = [2*B.MULTIPLIER*np.average(w['weak'], weights=w['speed']) for w in g]
    widest_weak = [2*B.MULTIPLIER*w['weak'].max() for w in g]
    apart = [abs((int(np.argmax(w['sd']))-int(np.argmin(w['speed']))+4096) % 8192-4096)/8192 for w in g]
    print(f"    {label} ({len(g)} fits): share above 20 mm mean {np.mean(share):.2f}%, largest {np.max(share):.2f}%; widest median {np.median(widest):.1f} mm, largest {np.max(widest):.1f} mm; "
          f"arc-weighted width {np.mean(arc):.3f} mm; widest point within 1% of the outline from the slowest point in {sum(a <= .01 for a in apart)}")
    print(f"      without the weakest direction: widest median {np.median(widest_weak):.1f} mm, largest {np.max(widest_weak):.1f} mm; arc-weighted width {np.mean(arc_weak):.3f} mm; "
          f"held {sum(w['used_weak'] <= B.MULTIPLIER for w in g)} of {len(g)} (nearest-point test; with all ten {sum(w['used'] <= B.MULTIPLIER for w in g)})")
    print(f"      without the two weakest: widest median {np.median([2*B.MULTIPLIER*w['weak2'].max() for w in g]):.1f} mm, arc-weighted width {np.mean([2*B.MULTIPLIER*np.average(w['weak2'], weights=w['speed']) for w in g]):.3f} mm, "
          f"held {sum(w['used_weak2'] <= B.MULTIPLIER for w in g)} of {len(g)}; fits with 0, 1, 2 directions at or below a singular ratio of 0.01: {np.bincount([w['blind'] for w in g], minlength=3).tolist()}; "
          f"order +2 in the fit, median {np.median([w['order2'] for w in g]):.1f} mm; band full width where the truth is farthest, median {np.median([w['at_far'] for w in g]):.1f} mm")
print('  e. A diagnosis, not a rule: the same fitted outline with its points spaced evenly and cut back to the ten numbers (no truth, one solve)')
for label, g in (('kite', of(work, 'kite')), ('circle above the floor', [w for w in of(work, 'circle') if not w['floor']]), ('circle at the floor', [w for w in of(work, 'circle') if w['floor']])):
    e = lambda key: np.array([w['even'][key] for w in g])
    print(f"    {label} ({len(g)} fits): outline moved median {np.median(e('moved')):.2f} mm, most {e('moved').max():.2f} mm; misfit {np.mean([w['M'] for w in g]):.1f} before, {e('M').mean():.1f} after; "
          f"slowest point median {np.median(e('slowest')):.3f}; widest full width median {np.median(e('widest')):.1f} mm, largest {e('widest').max():.1f} mm; arc-weighted width {e('arc').mean():.3f} mm; "
          f"held {int((e('used') <= B.MULTIPLIER).sum())} of {len(g)}; needed half-width {np.mean([w['needed'] for w in g]):.3f} mm before, {e('needed').mean():.3f} mm after")

print('\nPART 5. The ten-number fit on shapes it cannot draw: saved fits of the placement study, the same three pairs and noise, two draws a shape')
meta = W.verify_source()
for shape in W.SHAPES:
    fits = [W.saved(meta, shape, draw, 3) for draw in W.DRAWS]
    print(f"  {shape}: misfit {[round(f['fit']['M'], 1) for f in fits]} on 30 values, passes its data check {[f['fit']['passes'] for f in fits]}, area error % {[round(100*f['errors']['area_error'], 1) for f in fits]}")
print('seconds', round(time.time()-t0, 1))
