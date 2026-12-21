"""Opus diagnostic review of activity 09's plan: CPU-only, read-only checks. No forward solve, no fit, no GPU.

Run from the repository root:

    CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python \
        docs/iterations/assess_shape_tracking_ideas/09_test_tracking_a_smoothly_deforming_target/review_opus_diagnostic_checks.py

1. The stretch rule, independently: the coefficient form against the point map (x e^s, y e^-s) about the
   centroid; two stretches against one with the summed s; area and centroid; the step error at every frame.
2. The cap's source: 07's carried traces read again. Units of each accepted row, the first row within 5%,
   and the row a 260-unit cap would hand over (the last accepted row at or below 260 - 12 units).
3. The plan's forecast on fitted outlines: 07's clean carried endpoints (turns), against the same forecast
   on 07's truths. This isolates what fit error does to the forecast. It is not 09's deformation.
4. The raw coefficient rate on 09's stretched truths, which share the truth's parameter.
"""
import importlib.util
import json
from pathlib import Path

import numpy as np

from bem_inverse.continuation.geometry import FourierCurve
from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign as C
from experiments.comparison import check_truth_band_starts as starts, track_turning_target as T

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('geometry09', HERE/'check_deformation_geometry.py')
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)                       # defines functions only; main() is guarded
# Since 59a603a7e the check imports the stretch, score and forecast from the activity 09 driver, and the
# forecast returns (outline, record). The committed 50cc15c1c check returned the outline alone.


def forecast(older, latest):
    out = G.forecast(older, latest)
    return out[0] if isinstance(out, tuple) else out

RUN07 = C.ROOT/'results/bem/turning_target_c4/2026-12-20'
CAP, RESERVE = 260, 12


def section(title):
    print(f'\n== {title}')


def stretch_rule():
    section('1. Stretch rule')
    for scene in G.CASES:
        t = G.truth(scene)
        c = G.centroid(t)
        s1, s2 = 0.13, 0.29
        z = t.values(4096)
        mapped = c + (z-c).real*np.exp(s1) + 1j*(z-c).imag*np.exp(-s1)
        point_gap = np.max(np.abs(G.stretch(t, s1, c).values(4096)-mapped))
        compose_gap = np.max(np.abs(G.stretch(G.stretch(t, s1, c), s2, c).coefficients
                                    - G.stretch(t, s1+s2, c).coefficients))
        p0, p1 = starts.polygon(t, 8192), starts.polygon(G.stretch(t, s1+s2, c), 8192)
        sizes = [G.area_error(T.moved(t, T.pivot_of(t), d), t) for d in G.TURNS]
        steps = [G.sized(G.stretch, t, c, e) for e in sizes]
        path = np.cumsum([0., *steps])
        frames = [G.stretch(t, s, c) for s in path]
        step_gap = max(abs(G.area_error(frames[i], frames[i-1])-sizes[i-1]) for i in range(1, 6))
        print(f'  {scene:10s} coefficient form vs point map {point_gap:.1e} (package units); '
              f'stretch(s1) then stretch(s2) vs stretch(s1+s2) {compose_gap:.1e}; '
              f'area ratio {p1.area/p0.area:.12f}; centroid shift {G.MM*abs(G.centroid(frames[-1])-c):.1e} mm; '
              f'largest step error vs 07 turn {step_gap:.1e}')


def trace_rows(record):
    return json.loads((RUN07/record['trace']).read_text())['rows'] if record.get('trace') else None


def cap_source():
    section('2. Cap source: 07 carried traces (units of accepted rows; area error %)')
    print('  data   case        frame  rows (units:area%) up to 304              first<=5%  cap 260 hands over')
    for data in ('clean', 'd0'):
        for scene in G.CASES:
            for frame in range(1, 6):
                path = RUN07/data/'sequence'/scene/str(frame)/'previous'/'record.json'
                record = json.loads(path.read_text())
                rows = trace_rows(record)
                if rows is None:
                    print(f'  {data:6s} {scene:10s}  {frame}      no trace ({record["reading"]})')
                    continue
                head = ' '.join(f"{r['work_units']}:{100*r['area_error']:.2f}" for r in rows if r['work_units'] <= 304)
                first = next((r['work_units'] for r in rows if r['area_error'] <= starts.RECOVERY), None)
                kept = [r for r in rows if r['work_units'] <= CAP-RESERVE]
                last = kept[-1]
                print(f'  {data:6s} {scene:10s}  {frame}      {head:42s} {str(first):>9s}  '
                      f'{last["work_units"]} units, {100*last["area_error"]:.3f}%'
                      f'{"  (above 5%)" if last["area_error"] > starts.RECOVERY else ""}')


def endpoint(scene, frame):
    """07's clean carried outline at a frame: frame 0 is the cold endpoint or the given truth."""
    arm = 'previous'
    record = json.loads((RUN07/'clean'/'sequence'/scene/str(frame)/arm/'record.json').read_text())
    return curve_from(record['final_curve']) if record.get('final_curve') else None


def truth07(scene, frame):
    if frame == 0:
        return G.truth(scene)
    return curve_from(read(RUN07/'frames'/scene/str(frame)/'truth.json'))


def forecast_on_fits():
    section('3. Plan forecast on 07 turns: start area error % (carry · forecast from fits · forecast from truths)')
    for scene in G.CASES:
        cells = []
        for frame in range(2, 6):
            target = truth07(scene, frame)
            fits = endpoint(scene, frame-2), endpoint(scene, frame-1)
            truths = truth07(scene, frame-2), truth07(scene, frame-1)
            carry = G.area_error(fits[1], target)
            from_fits = G.area_error(forecast(*fits), target)
            from_truths = G.area_error(forecast(*truths), target)
            cells.append(f'f{frame} {100*carry:.2f} · {100*from_fits:.2f} · {100*from_truths:.2f}')
        print(f'  {scene:10s} ' + ' | '.join(cells))


def raw_rate_on_truths():
    section('4. Raw coefficient rate 2B - A on 09 truths: start area error % (registered forecast in the plan output)')
    for scene in G.CASES:
        t = G.truth(scene)
        c = G.centroid(t)
        sizes = [G.area_error(T.moved(t, T.pivot_of(t), d), t) for d in G.TURNS]
        path = np.cumsum([0., *[G.sized(G.stretch, t, c, e) for e in sizes]])
        frames = [G.stretch(t, s, c) for s in path]
        cells = []
        for i in range(2, 6):
            raw = FourierCurve(2*frames[i-1].coefficients-frames[i-2].coefficients)
            cells.append(f'f{i} {100*G.area_error(raw, frames[i]):.3f}')
        print(f'  {scene:10s} ' + '  '.join(cells))


if __name__ == '__main__':
    stretch_rule()
    cap_source()
    forecast_on_fits()
    raw_rate_on_truths()
