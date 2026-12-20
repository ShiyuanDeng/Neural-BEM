"""Reviewer checks for plan 02 (join views of the measured nested target). No fit, no forward solve.

1. Check 5 of activity 01, recounted from activity 37's saved files with my own raster, score, geometry
   and transmitter directions (not checks.py, not truth.score). The saved maps are also checked against
   the saved scenes and against activity 37's scores.
2. What the plan's bars mean for a sharp map: discs at the published rod centre, and each saved scene
   with only its densest body moved onto the rod.
3. What the saved refits say about the base check and the work limit.

    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/02_join_views_of_the_measured_nested_target/review_checks_reviewer_claude.py
"""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from matplotlib.path import Path as Polygon

from bem_inverse.continuation.geometry import grid_size, signed_area, values
from bem_inverse.region_scene import RegionScene
from bem_inverse.single_view import rasterize_scene

RUN = Path('results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets')
CASES = [f'FoamDielInt_tx{k:02d}' for k in range(1, 9)]
FOAM, ROD = (0., 0., .040, 1.45), (-.005, 0., .0155, 3.)
LOW, HIGH = 1.0, 3.2
METHODS = ('boundary_fit', 'mrcsi', 'bim', 'gaugal', 'network_april')
X = np.linspace(-.075, .075, 64)                    # pixel centres: x ascends, y descends (row 0 at +75 mm)
Y = np.linspace(.075, -.075, 64)
GX, GY = np.meshgrid(X, Y)


def disc_map(bodies):
    image = np.ones_like(GX)
    for cx, cy, radius, epsilon in bodies:
        image[(GX-cx)**2+(GY-cy)**2 < radius**2] = epsilon
    return image


TRUTH = disc_map([FOAM, ROD])


def image_error(image):
    return float(np.linalg.norm(np.clip(image, LOW, HIGH)-TRUTH)/np.linalg.norm(TRUTH-1.))


def outline(coefficients, count=2048):
    return values(np.asarray(coefficients), count)


def centroid(coefficients):
    """Area centroid of the closed curve, from a fine polygon (shoelace)."""
    z = outline(coefficients)
    x, y = z.real, z.imag
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x*y1-x1*y
    a = cross.sum()/2
    return np.array([((x+x1)*cross).sum(), ((y+y1)*cross).sum()])/(6*a)


def polygon_map(scene, moved=None):
    """My own raster of a scene of separate bodies (none nested in the saved scenes)."""
    image = np.ones_like(GX)
    points = np.c_[GX.ravel(), GY.ravel()]
    for interface in scene.interfaces:
        c = interface.curve.coefficients.copy()
        if moved and interface.id in moved:
            c[len(c)//2] += complex(*moved[interface.id])
        z = values(c, grid_size(interface.curve.band))
        inside = Polygon(np.c_[z.real, z.imag]).contains_points(points).reshape(GX.shape)
        image[inside] = scene.materials[scene.regions[interface.inside]]
    return image


def load(case):
    folder = RUN/'maps/boundary_fit'/case
    record = json.loads((folder/'record.json').read_text())
    inference = json.loads((folder/'receipts/inference.json').read_text())
    with np.load(RUN/'inputs'/f'{case}.npz') as row:
        source = row['sources_m'][0].copy()
    return folder, record, inference, source


def recount_check_5():
    print('1. Check 5 recounted from the saved files')
    scores = {(r['method'], r['case']): float(r['image_error']) for r in csv.DictReader(open(RUN/'scores/per_row.csv'))}
    rod = np.array(ROD[:2])
    centres, centroids, across, radii, materials, rows = [], [], [], [], [], []
    for case in CASES:
        folder, record, inference, source = load(case)
        scene = RegionScene.from_record(inference['scene'])
        saved = np.load(folder/'map.npz')['relative_permittivity']
        mine = rasterize_scene(scene, X, Y, 1.)
        same_map = np.array_equal(saved, mine)
        same_hash = hashlib.sha256((folder/'map.npz').read_bytes()).hexdigest() == record['map_sha256']
        error = image_error(saved)
        # The densest body: highest permittivity. Name every body at the upper limit, since max() takes the first.
        eps = [scene.materials[scene.regions[i.inside]] for i in scene.interfaces]
        top = int(np.argmax(eps))
        at_limit = [i.id for i, e in zip(scene.interfaces, eps) if e >= HIGH-1e-9]
        c = scene.interfaces[top].curve.coefficients
        mode0 = np.array([c[len(c)//2].real, c[len(c)//2].imag])
        area_c = centroid(c)
        away = -source/np.linalg.norm(source)
        normal = np.array([-away[1], away[0]])
        rec_body = max(record['bodies'], key=lambda b: b['relative_permittivity'])
        agree = np.allclose(rec_body['centre_m'], mode0) and abs(rec_body['relative_permittivity']-eps[top]) < 1e-12
        centres.append(mode0), centroids.append(area_c), across.append(normal)
        radii.append(np.sqrt(signed_area(c)/np.pi)), materials.append(eps[top])
        rows.append((case, scene, top))
        print(f'   {case}: transmitter {np.degrees(np.arctan2(source[1], source[0])):6.1f} deg | densest body '
              f'{scene.interfaces[top].id} eps {eps[top]:.3f}, r {1e3*radii[-1]:.1f} mm | offset from rod: '
              f'{1e3*(mode0-rod)@away:+5.1f} mm downstream, {1e3*(mode0-rod)@normal:+4.1f} mm across '
              f'(area centroid {1e3*(area_c-rod)@away:+5.1f}, {1e3*(area_c-rod)@normal:+4.1f}) | '
              f'at the limit 3.2: {at_limit} | image error {error:.3f} (activity 37: {scores["boundary_fit", case]:.3f}) | '
              f'map = scene raster {same_map}, hash {same_hash}, record body = scene body {agree}')
    centres, centroids, across = np.array(centres), np.array(centroids), np.array(across)

    def crossed(chosen, points):
        n = across[chosen]
        return np.linalg.solve(n.T@n, np.einsum('ji,jk,jk->i', n, n, points[chosen]))

    for name, points in (('mode-0 centre', centres), ('area centroid', centroids)):
        d = 1e3*np.linalg.norm(points-rod, axis=1)
        print(f'   {name}: each view {d.min():.1f} to {d.max():.1f} mm from the rod; mean of eight '
              f'{1e3*np.linalg.norm(points.mean(0)-rod):.1f} mm; cross-range only, eight views '
              f'{1e3*np.linalg.norm(crossed(list(range(8)), points)-rod):.1f} mm')
        for count in (2, 4):
            e = [1e3*np.linalg.norm(crossed([(j+2*k) % 8 for k in range(count)], points)-rod) for j in range(8)]
            print(f'      cross-range only, {count} views 90 deg apart: {min(e):.1f} to {max(e):.1f} mm')
        # The mean over a pair of opposite views, and over a pair 90 degrees apart: averaging without the
        # symmetry of all eight. The pair 90 degrees apart is the plan's `two` arm.
        e = [1e3*np.linalg.norm(points[[j, (j+4) % 8]].mean(0)-rod) for j in range(4)]
        print(f'      mean of two opposite views: {min(e):.1f} to {max(e):.1f} mm')
        e = [1e3*np.linalg.norm(points[[j, (j+2) % 8]].mean(0)-rod) for j in range(8)]
        print(f'      mean of two views 90 deg apart: {min(e):.1f} to {max(e):.1f} mm')

    print('   image error, each view alone (mean) and the eight maps averaged pixel by pixel:')
    for method in METHODS:
        maps = [np.load(RUN/'maps'/method/case/'map.npz')['relative_permittivity'] for case in CASES]
        alone = np.mean([image_error(m) for m in maps])
        joined = image_error(np.mean([np.clip(m, LOW, HIGH) for m in maps], axis=0))
        print(f'      {method:14s} {alone:.3f} -> {joined:.3f}')
    r, e = float(np.mean(radii)), float(np.mean(materials))
    print(f'   one disc at the mean centre, mean radius {1e3*r:.1f} mm, mean permittivity {e:.2f}: '
          f'{image_error(disc_map([(*centres.mean(0), r, e)])):.3f}')
    print(f'   the published rod alone, no foam: {image_error(disc_map([ROD])):.3f}')
    return rows, r, e


def sharp_bars(rows, r, e):
    print('\n2. What the bars 0.566 and 0.475 mean for a sharp map')
    rod = ROD[:2]
    for label, radius, eps in (('published rod, eps 3.0', ROD[2], 3.), ('published rod at the limit 3.2', ROD[2], 3.2),
                               (f'mean fitted size {1e3*r:.1f} mm, eps {e:.2f}', r, e), ('17.0 mm at 3.2', .017, 3.2)):
        print(f'   one disc exactly at the rod centre, {label:38s}: {image_error(disc_map([(*rod, radius, eps)])):.3f}')
    print('   each saved scene with only its densest body moved so its area centroid is on the rod centre:')
    moved_errors, rod_only = [], []
    for case, scene, top in rows:
        interface = scene.interfaces[top]
        shift = np.array(rod)-centroid(interface.curve.coefficients)
        moved = polygon_map(scene, {interface.id: shift})
        unmoved = polygon_map(scene)
        alone = RegionScene((interface,), {'exterior': scene.regions[scene.exterior], interface.inside:
                                           scene.regions[interface.inside]}, scene.materials, exterior=scene.exterior)
        rod_only.append(image_error(polygon_map(alone, {interface.id: shift})))
        moved_errors.append(image_error(moved))
        print(f'      {case}: as saved {image_error(unmoved):.3f} (my raster), densest body moved {image_error(moved):.3f}, '
              f'moved body alone {rod_only[-1]:.3f}')
    print(f'      mean: densest body moved, other bodies kept {np.mean(moved_errors):.3f}; moved body alone '
          f'{np.mean(rod_only):.3f}. Views below 0.566: {sum(x < .566 for x in moved_errors)} and '
          f'{sum(x < .566 for x in rod_only)} of 8')
    # Below 0.475 needs foam. fit_regions keeps the start's topology, and no saved scene nests one body in
    # another, so foam can only come as separate bodies beside the rod. Discs of foam that fit in the
    # annulus without touching the published rod:
    right, above, below = (.0255, 0., .014, 1.45), (-.005, .028, .0115, 1.45), (-.005, -.028, .0115, 1.45)
    for label, blobs in (('one foam disc beside it (r 14 mm)', [right]),
                         ('two foam discs (r 14 and 11.5 mm)', [right, above]),
                         ('three foam discs', [right, above, below])):
        print(f'   the published rod with {label:34s}: {image_error(disc_map([ROD, *blobs])):.3f}')
    nested = [i.outside != scene.exterior for _, scene, _ in rows for i in scene.interfaces]
    print(f'   saved start scenes: bodies per view {[len(scene.interfaces) for _, scene, _ in rows]}; '
          f'any body inside another: {any(nested)}')


def saved_refits():
    print('\n3. The saved all-rows refits: what a restart from the saved scene would find')
    budget = []
    for case in CASES:
        folder = RUN/'maps/boundary_fit'/case/'receipts'
        inference = json.loads((folder/'inference.json').read_text())
        refit = inference['refit']
        result = json.loads((folder/'all_rows/result.json').read_text())
        stages = [(s['stage'], s['reason'], s['work']['work_units']) for s in result['stages']]
        full = [a for a in result['accepted'] if a['stage'] == 'full_real' and a['status'] == 'accepted']
        warm = [a for a in result['accepted'] if a['stage'] == 'warmup_real' and a['status'] == 'accepted']
        start, end = result['accepted'][0]['loss'], result['accepted'][-1]['loss']
        per = None
        if len(full) >= 2:
            per = (full[-1]['work']['work_units']-full[0]['work']['work_units'])/(len(full)-1)
        used = refit['ok']
        if per is not None:
            # fit_regions warms up on one row (the first observation) at band 1, then fits all k rows. Every
            # move of the full stage solves once per row per trial and linearizes once per row, so it costs
            # about k times a one-row move. Moves left under the frozen 160 units:
            warm_units = result['stages'][0]['work']['work_units']
            budget.append([(160-warm_units)/(k*per) for k in (2, 4, 8)])
        print(f'   {case}: stop {refit["stop_reason"]:16s} work {refit["work_units"]:3d} of 160 | stages {stages} | '
              f'accepted moves: warm-up {len(warm)}, full {len(full)} | loss {start:.5f} -> {end:.5f} | '
              f'units per full-stage move {"-" if per is None else f"{per:.1f}"} | refit kept in the saved scene: {used}'
              + ('' if used else f' ({refit["bounds"]["reason"]})'))
    budget = np.array(budget)
    print('   full-stage moves that 160 units would leave a joint fit after its one-row warm-up, estimated: '
          + ', '.join(f'{k} rows {budget[:, i].min():.1f} to {budget[:, i].max():.1f}' for i, k in enumerate((2, 4, 8))))


if __name__ == '__main__':
    rows, r, e = recount_check_5()
    sharp_bars(rows, r, e)
    saved_refits()
