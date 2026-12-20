"""Checks for the assessment of the Fourier shape tracking doc. No solver, no fit.

1. The doc's own numbers.
2. The doc's equation 11 against our C9 step, which uses the Marquardt metric with a floor.
3. What holds our accepted steps back, from every saved fit that kept its per-step records.
4. Whether the default update pins the curve parameter, from the saved plan 02 fits.
5. The saved single-view maps of the measured nested target, fused over the eight views.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/01_assess_what_to_borrow_from_fourier_shape_tracking/checks.py
"""
import json
from pathlib import Path

import numpy as np

from bem_inverse.continuation.geometry import grid_size, resize
from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign
from experiments.comparison import check_truth_band_starts as P
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import truth as T

ROOT = campaign.ROOT
STEP_RECORDS = (ROOT/'results/bem/baseline_data', ROOT/'results/bem/truth_band_starts/2026-12-19_throwaway')
PLAN_02 = ROOT/'results/bem/truth_band_starts/2026-12-19'
MEASURED = ROOT/'results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets'
METHODS = ('boundary_fit', 'mrcsi', 'bim', 'gaugal', 'network_april')


def doc_numbers():
    print('1. The doc\'s own numbers')
    c = {1: 1.5, -1: .5}
    turned = {k: v*np.exp(1j*np.radians(10)) for k, v in c.items()}
    point = sum(v*np.exp(1j*k*np.pi/2) for k, v in turned.items())
    print(f'   similarity rule, ellipse turned 10 deg: c1 {turned[1]:.3f}, c-1 {turned[-1]:.3f}; '
          f'point at t=pi/2 ({point.real:.3f}, {point.imag:.3f}); doc: 1.477+0.260i, 0.492+0.087i, (-0.174, 0.985)')
    t = np.linspace(0, 2*np.pi, 100001)
    speed = np.abs(-2*np.sin(t)+1j*np.cos(t))
    print(f'   speed bound: K sqrt(Mx^2+My^2) = {np.hypot(2, 1):.3f}, largest speed {speed.max():.3f}; doc: 2.236, 2.0')
    predicted = .04+.01
    gain = predicted/(predicted+.05)
    print(f'   Kalman scalar: predicted P {predicted:.3f}, gain {gain:.2f}, estimate {1.5+gain*.12:.2f}, new P {(1-gain)*predicted:.3f}; '
          'doc: 0.05, 0.5, 1.56, 0.025')
    print(f'   equation 11, scalar: lambda {.05/predicted:.0f}, step {.12/(1+.05/predicted):.2f}; doc: 1, 0.06')
    weights = [abs(np.sin(k*.1*np.pi)/(np.pi*k)) for k in (1, 5, 15, 25)]
    print('   limb weights at k = 1, 5, 15, 25:', ', '.join(f'{w:.3f}' for w in weights), '; doc: 0.098, 0.064, 0.021, 0.013')
    print(f'   decay per frame: {np.exp(-.04/1):.3f} and {np.exp(-.04/.02):.3f}; doc: 0.961, 0.135')
    print(f'   cost: {4*100*42**2:,} multiply-adds; doc: 705,600')


def marquardt_step():
    """Our C9 solves (H_GN + lambda D) a = -g with D = diag(max(diag(H_GN), floor)), floor 1."""
    print('\n2. Equation 11 against our C9 step')
    rng = np.random.default_rng(0)
    scales = np.array([60., 20., 8., 3., 1., .3, .1])          # column sizes on both sides of the floor
    J = rng.standard_normal((48, len(scales)))*scales
    r = rng.standard_normal(48)
    H, g = J.T@J, J.T@r
    D = np.diag(np.maximum(np.diag(H), 1.))
    newton = np.linalg.solve(H, -g)
    for accepted in (0, 5):
        lam = 1e-3*.3**accepted
        ours = np.linalg.solve(H+lam*D, -g)
        sigma2 = 1.
        prior = sigma2/lam*np.linalg.inv(D)                      # the Kalman prior that gives our step
        gain = prior@J.T@np.linalg.inv(J@prior@J.T+sigma2*np.eye(len(r)))
        kalman = gain@(-r)
        identity = np.linalg.solve(H+lam*np.eye(len(scales)), -g)
        print(f'   lambda {lam:.1e}: our step equals the Kalman update with prior covariance (sigma^2/lambda) D^-1 '
              f'to {np.max(np.abs(ours-kalman))/np.max(np.abs(ours)):.0e}')
        print(f'      against the doc\'s identity metric the step differs by {np.linalg.norm(ours-identity)/np.linalg.norm(ours):.1e}; '
              f'against the undamped step by {np.linalg.norm(ours-newton)/np.linalg.norm(newton):.1e}')
        print('      prior precision over data precision, per coordinate:',
              ', '.join(f'{lam*D[i, i]/H[i, i]:.1e}' for i in range(len(scales))))


def step_records():
    """Every accepted step of every saved stage file: its damping, its halvings and whether a clip set it."""
    print('\n3. What holds our accepted steps back (saved per-step records)')
    fits = sorted({path.parent for root in STEP_RECORDS for path in root.rglob('ladder_1_real.json')})
    steps = clipped = halved = raised = contrast_clipped = with_material = 0
    dampings, ratios = [], []
    for folder in fits:
        plan = json.loads((folder/'plan.json').read_text())
        bounds = {op['label']: op['optimizer']['step_bounds_m'] for op in plan['operations'] if op['operation'] == 'fit'}
        material = (json.loads((folder/'configuration.json').read_text()).get('material') or {}).get('log_step_bound')
        for path in sorted(folder.glob('*.json')):
            stage = json.loads(path.read_text())
            if not isinstance(stage, dict) or 'history' not in stage:
                continue
            bound = bounds.get(stage['stage'], [.012, .018, .006])
            accepted = {t['iteration']: t for t in stage['trials'] if t.get('status') == 'accepted'}
            orders = np.r_[0, np.arange(1, stage['M']+1), np.arange(1, stage['M']+1)]
            limit = np.where(orders == 0, bound[0], np.where(orders == 1, bound[1], bound[2]))
            scheduled = 1e-3
            for row in stage['history'][1:]:
                trial = accepted[row['iteration']]
                step = np.asarray(row['step_m'])*2.**trial['backtrack']
                shape = step[:len(limit)]
                steps += 1
                clipped += bool(np.any(np.isclose(np.abs(shape), limit, rtol=1e-9, atol=0)))
                halved += trial['backtrack'] > 0
                raised += row['damping'] > scheduled*(1+1e-9)
                if 'contrast' in row and material:
                    with_material += 1
                    contrast_clipped += bool(np.isclose(abs(step[-1]), material, rtol=1e-9, atol=0))
                dampings.append(row['damping'])
                ratios.append(row['speed_ratio'])
                scheduled = row['next_damping']
    dampings = np.array(dampings)
    print(f'   {len(fits)} fits, {steps} accepted steps')
    print(f'   a per-coordinate clip set the step in {clipped} ({clipped/steps:.0%}); the step was halved at least once in '
          f'{halved} ({halved/steps:.0%})')
    print(f'   the damping was raised above its schedule in {raised} ({raised/steps:.0%})')
    print(f'   damping used: median {np.median(dampings):.1e}, 90% below {np.quantile(dampings, .9):.1e}, largest {dampings.max():.1e}; '
          f'at or below the start value 1e-3 in {np.mean(dampings <= 1e-3*(1+1e-9)):.0%}')
    if with_material:
        print(f'   with the contrast fitted: {with_material} steps, the log-contrast clip of 0.25 set '
              f'{contrast_clipped} ({contrast_clipped/with_material:.0%})')
    print(f'   speed ratio of the accepted curves (largest over smallest speed): median {np.median(ratios):.3f}, '
          f'largest {np.max(ratios):.2f}')


def speed_ratio(curve):
    speed = np.abs(curve.values(grid_size(curve.band), 1))
    return float(speed.max()/speed.min())


def aligned_difference(curve, truth):
    """Largest coefficient difference over the equal-area radius, as stored and after the best start shift."""
    band = max(curve.band, truth.band)
    a, b = resize(curve, band).coefficients, resize(truth, band).coefficients
    modes = np.arange(-band, band+1)
    radius = np.sqrt(abs(np.pi*np.sum(modes*np.abs(b)**2))/np.pi)
    shifts = np.linspace(-np.pi, np.pi, 20001)
    worst = np.max(np.abs(a[None]*np.exp(1j*np.outer(shifts, modes))-b[None]), axis=1)
    return float(np.max(np.abs(a-b))/radius), float(worst.min()/radius)


def parameter_pin():
    print('\n4. Is the curve parameter pinned? Plan 02 fits that ended within 5% area error')
    print('   case, arm: end area error | largest coefficient difference from the truth, over the radius: as stored, '
          'after the best start shift | speed ratio: truth, start, end')
    for scene in P.SCENES:
        truth = P.truth_curve(scene)
        for arm in P.ARMS:
            path = PLAN_02/f'{scene}__c13.3__{arm}.json'
            if not path.exists():
                continue
            record = read(path)
            if record.get('area_error') is None or record['area_error'] > .05 or 'final_curve' not in record:
                continue
            start, end = curve_from(record['start']['curve']), curve_from(record['final_curve'])
            if record['start']['is_truth'] and arm != 'truth':
                continue                                           # the truth start is shown once per case
            stored, shifted = aligned_difference(end, truth)
            print(f'   {scene:11s} {arm:6s}: {record["area_error"]:.4%} | {stored:.1e}, {shifted:.1e} | '
                  f'{speed_ratio(truth):.2f}, {speed_ratio(start):.2f}, {speed_ratio(end):.2f}')


def fused_views():
    print('\n5. The measured nested target (FoamDielInt): eight saved single-view maps, fused. A reading after the scores.')
    cases = [f'FoamDielInt_tx{k:02d}' for k in range(1, 9)]
    bodies = T.PUBLISHED['FoamDielInt']
    rod = np.array(bodies[-1][:2])
    centres, across, radii, materials = [], [], [], []
    for case in cases:
        source = R.read_row(MEASURED/'inputs'/f'{case}.npz')['sources_m'][0]
        away = -source/np.linalg.norm(source)
        record = json.loads((MEASURED/'maps/boundary_fit'/case/'record.json').read_text())
        body = max(record['bodies'], key=lambda b: b['relative_permittivity'])
        centres.append(body['centre_m']), across.append([-away[1], away[0]])
        radii.append(body['radius_m']), materials.append(body['relative_permittivity'])
        offset = np.array(body['centre_m'])-rod
        print(f'   {case}: transmitter at {np.degrees(np.arctan2(source[1], source[0])):6.1f} deg; densest body '
              f'{1e3*offset@away:+5.1f} mm downstream, {1e3*offset@np.array(across[-1]):+4.1f} mm across')
    centres, across = np.array(centres), np.array(across)
    mean = centres.mean(axis=0)
    # Cross-range only: the point nearest to the eight lines of sight through the fitted centres.
    normal = across.T@across
    crossed = np.linalg.solve(normal, np.einsum('ji,jk,jk->i', across, across, centres))
    print(f'   each view alone: {1e3*np.linalg.norm(centres-rod, axis=1).min():.1f} to '
          f'{1e3*np.linalg.norm(centres-rod, axis=1).max():.1f} mm from the published rod centre')
    print(f'   mean of the eight centres: {1e3*np.linalg.norm(mean-rod):.1f} mm from it; '
          f'cross-range only (nearest point to the eight lines of sight): {1e3*np.linalg.norm(crossed-rod):.1f} mm')
    for count in (2, 4):                                           # views 90 degrees apart; opposite views are parallel
        errors = []
        for first in range(8):
            chosen = [(first+2*k) % 8 for k in range(count)]
            point = np.linalg.solve(across[chosen].T@across[chosen],
                                    np.einsum('ji,jk,jk->i', across[chosen], across[chosen], centres[chosen]))
            errors.append(1e3*np.linalg.norm(point-rod))
        print(f'   cross-range only from {count} views 90 degrees apart: {min(errors):.1f} to {max(errors):.1f} mm')

    def line(label, image):
        row = T.score(image, bodies)
        print(f'   {label:58s} image error {row["image_error"]:.3f}, rod area error {row["area_error_strongest"]:.3f}, '
              f'whole-target area error {row["area_error_whole"]:.3f}')

    print('   maps scored by the activity\'s own scorer against the published circles:')
    for method in METHODS:
        maps = [np.load(MEASURED/'maps'/method/case/'map.npz')['relative_permittivity'] for case in cases]
        rows = [T.score(m, bodies) for m in maps]
        print(f'   {method:14s} each view alone, mean of eight:        image error '
              f'{np.mean([r["image_error"] for r in rows]):.3f}, rod area error '
              f'{np.mean([r["area_error_strongest"] for r in rows]):.3f}, whole-target area error '
              f'{np.mean([r["area_error_whole"] for r in rows]):.3f}')
        line(f'{method:14s} the eight maps averaged pixel by pixel:', np.mean([T.clip(m) for m in maps], axis=0))
    radius, material = float(np.mean(radii)), float(np.mean(materials))
    line('boundary_fit   one disc: cross-range centre, mean radius, material:', T.raster([(*crossed, radius, material)]))
    line('boundary_fit   one disc: mean centre, mean radius, material:', T.raster([(*mean, radius, material)]))
    line('for scale      the published rod alone, no foam:', T.raster([bodies[-1]]))
    print(f'   mean fitted radius {1e3*radius:.1f} mm (published 15.5), mean fitted permittivity {material:.2f} (published 3)')


def first_ladder_stage():
    """Plan 02, every start that is not the truth: the area error and contrast across the first ladder stage."""
    print('\n6. Plan 02: what the first ladder stage (0.5 GHz alone, band 3) does to a start that is not the truth')
    rows = []
    for scene in P.SCENES:
        for arm in P.ARMS:
            path = PLAN_02/f'{scene}__c13.3__{arm}.json'
            if not path.exists():
                continue
            record = read(path)
            if 'stages' not in record or record['start']['is_truth']:
                continue
            stages = {s['stage']: s for s in record['stages']}
            if 'ladder_1_real' not in stages:
                continue
            warm = stages.get('warmup_real')
            before = warm['area_error'] if warm else record['start']['area_error']
            entry = warm['contrast'] if warm else record['start']['contrast']
            after = stages['ladder_1_real']
            rows.append((scene, arm, before, after['area_error'], entry, after['contrast'], record['area_error']))
            print(f'   {scene:11s} {arm:6s}: area error {before:7.1%} -> {after["area_error"]:7.1%}; '
                  f'contrast {entry:5.1f} -> {after["contrast"]:5.1f}; end of fit {record["area_error"]:7.2%}')
    rose = sum(r[3] > r[2] for r in rows)
    away = sum(abs(np.log(r[5]/13.3)) > abs(np.log(r[4]/13.3)) for r in rows)
    print(f'   {len(rows)} fits: the area error rose in {rose}; the contrast moved away from 13.3 in {away}')
    near = [r for r in rows if r[2] <= .20]
    print(f'   entering at 20% or less: {len(near)} fits; the area error rose in {sum(r[3] > r[2] for r in near)}, '
          f'by a factor of {min(r[3]/r[2] for r in near):.1f} to {max(r[3]/r[2] for r in near):.1f}; '
          f'{sum(r[6] <= .05 for r in near)} ended within 5%')


if __name__ == '__main__':
    doc_numbers()
    marquardt_step()
    step_records()
    parameter_pin()
    fused_views()
    first_ladder_stage()
