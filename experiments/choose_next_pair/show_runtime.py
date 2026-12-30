"""Accumulated runtime and iterations beside the eight films of activities 26, 30 and 31, from the timers those runs saved.

Each page folder gets ``runtime.js`` (the numbers, then the display code) and ``runtime.css``. Films, posters and ``data.js`` stay as
they are, and no fit is run. The runs timed the warm-up, each frequency stage and each choice of a pair, never a single iteration, so
the clock moves at the end of a step and nothing is filled in between. It moves on the frame where the film itself moves on: the pick
appears, or the fitted outline is replaced. Every record is checked against its run's manifest, and against the numbers in the film.
Pages 30 and 31 show the nodal fits of activity 35. Its new fits also timed each step inside a stage, but the right side comes from
activity 26, which did not. So every clock keeps to the ends of steps. The modal clocks need this script as in commit dc2fcccc6.

    export PYTHONPATH=solvers:. NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
    python -m experiments.choose_next_pair.show_runtime
"""
import json
from pathlib import Path

from bem_inverse.io import digest, read
from . import video_adaptive_pairs as A
from .video_grid_and_free import FPS

ROOT, VIEW = Path('docs/iterations/choose_measurements_actively'), Path(__file__).parent/'runtime_view'
RESULTS = Path('results/active_sensing')
BOTH = RESULTS/'2026-12-30_compare_nodal_reception'
LATER = BOTH/'later'
RUNS = dict(A=A.RUN, C=A.RUN, X=A.CROSSED), dict(R=BOTH, F=BOTH, X=BOTH)
NAMES = dict(A='Paired', C='Mixed', X='Crossed'), dict(R='Active EM rule, nodal solver', F='Six fixed pairs, nodal solver', X='Our rule, nodal solver')
PAGES = {'26_start_with_crossed_pairs': (0, dict(mixed='AC', crossed='AX')), '30_film_active_against_mixed': (1, dict(active='RX')),
         '31_film_fixed_against_mixed': (1, dict(fixed='FX'))}
SPARE = .02                                                              # seconds of a fit's clock that may lie outside its stages


def record(run, part, name):
    """One saved file, only if it is still the file that its run listed."""
    path = run/part/name
    if digest(path) != read(run/'state.json')['sha256'][str(path)]:
        raise ValueError(f'{path} has changed since the run.')
    return read(path)


def side(run, shape, arm, drawn):
    """The steps of one fit in order: [name, index, seconds fitting, seconds choosing, iterations], all accumulated. ``drawn``: the film's numbers."""
    steps, fitting, choosing, count, spare = [['start', 0, 0., 0., 0]], 0., 0., 0, 0.

    def add(name, index):
        steps.append([name, index, fitting, choosing, count])

    counts = (6,) if arm == 'F' else A.COUNTS
    for n in counts:
        name = f'{shape}_{A.DRAW}_{n}_{arm}.json'
        fit = record(run, 'fits', name)
        if n != counts[0]:
            choosing += record(run, 'picks', name)['seconds']
            add('choose', n)
        parts = [end['seconds'] for end in fit['stages']]
        if n == counts[0]:
            fitting, count = fit['warmup']['seconds'], fit['warmup']['iterations']
            parts.insert(0, fitting)
            if count != drawn['states'][1]['iterations']:
                raise ValueError(f'{name}: the film has another warm-up.')
            add('warm', 0)
        left = fit['increment_seconds']-sum(parts)                       # setup between the stages, inside the clock of the whole fit
        if not 0 <= left < SPARE:
            raise ValueError(f'{name}: {left} s of the fit lie outside its stages.')
        spare = max(spare, left)
        for j, end in enumerate(fit['stages'], 1):
            fitting, count = fitting+end['seconds'], count+end['steps']
            if j == len(fit['stages']):
                fitting += left
                if abs(fitting-fit['seconds']) > 1e-9 or count != fit['iterations']:
                    raise ValueError(f'{name}: the steps do not add up to the clock of the fit.')
            add(*(('stage', j) if n == counts[0] else ('pair', n)))
    if [b[4]-a[4] for a, b in zip(steps, steps[1:]) if b[0] in ('stage', 'pair')] != [s['iterations'] for s in drawn['stages']]:
        raise ValueError(f'{shape} {arm}: the film has other iterations.')
    # Whole hundredths, so that every sum and difference on the page adds up as printed.
    return [[*s[:2], round(100*s[2]), round(100*s[3]), s[4]] for s in steps], spare


def moments(kind):
    """The first frame that shows each step as done, as the film's own code decides it."""
    seen, after = {('start', 0): 0}, {'warm': 4, 'stage': 4, 'pair': 4, 'choose': 1}
    for k in range(round(A.STARTS[kind][-1]*FPS)):
        name, index, p = A.moment(kind, k/FPS)
        if name in after and (p[1] > 0 if name == 'choose' else p[4] >= .5):
            seen.setdefault((name, index), k)
    return seen


def later(shape):
    """The fixed pairs again, with one release of outline detail held back, as in activity 33. A separate fit with its own clock."""
    folder, name = LATER/shape/'hold', f'{shape}_{A.DRAW}_6_F.json'
    fit, scores, old, before = read(folder/'fit.json'), read(folder/'scores.json'), record(BOTH, 'fits', name), record(BOTH, 'scores', name)
    record(BOTH, 'observations', name)
    if (scores['fit_sha256'], fit['observations_sha256'], fit['source_sha256']) != (digest(folder/'fit.json'), old['observations_sha256'], digest(BOTH/'fits'/name)):
        raise ValueError(f'{folder}: not the fit that was scored, or not the same readings.')
    if fit['start'] != old['start'] or scores['passed'] is not (scores['valid'] and max(scores['checked_misfits']) <= scores['limit']):
        raise ValueError(f'{folder}: another start, or a pass that does not follow from the misfit.')
    return dict(area=round(scores['area_pct'], 2), before=round(before['area_pct'], 2), passes=scores['passed'], misfit=round(max(scores['checked_misfits'])/60, 2), limit=round(scores['limit']/60, 2),
                free=fit['bands'], freed=[s['free'] for s in old['stages']], seconds=round(100*fit['seconds']), iterations=fit['iterations'])


def main():
    code = (VIEW/'runtime.js').read_text()
    for folder, (group, films) in PAGES.items():
        page = ROOT/folder/'page'
        film = json.loads((page/'data.js').read_text().removeprefix('const DATA=').rstrip().removesuffix(';'))['film']
        out, spare = {}, 0.
        for kind, arms in films.items():
            seen = moments(kind if kind in A.FILMS else 'crossed')
            for shape in A.NAMES:
                sides = {a: side(RUNS[group][a], shape, a, film[shape][a]) for a in arms}
                spare = max(spare, *(s[1] for s in sides.values()))
                out[f'{kind}_{shape}' if len(films) > 1 else shape] = dict(at=[round(k/FPS, 4) for k in seen.values()], sides=[dict(name=NAMES[group][a], steps=s[0]) for a, s in sides.items()])
                if any([s[:2] for s in steps] != [list(v) for v in seen][:len(steps)] for steps, _ in sides.values()):
                    raise ValueError(f'{folder}: the film shows other steps.')
                for a, (steps, _) in sides.items():
                    print(f"{folder[:2]} {kind:8}{shape:8}{NAMES[group][a]:16} fit {steps[-1][2]/100:6.2f} s, choosing {steps[-1][3]/100:6.2f} s, {steps[-1][4]:4} iterations")
        data = dict(films=out, spare=round(spare, 3), poster=round(float(dict(zip([s[:2] for s in A.SCENES['crossed']], A.STARTS['crossed']))['choose', 4]+3.6), 3))
        if folder[:2] == '31':
            data['later'] = {s: later(s) for s in A.NAMES}
        (page/'runtime.js').write_text('// Written by experiments/choose_next_pair/show_runtime.py. Steps: name, index, then so far: 1/100 s fitting, 1/100 s choosing, iterations.\n'
                                       'const RUNTIME='+json.dumps(data, separators=(',', ':'))+';\n'+code)
        (page/'runtime.css').write_text((VIEW/'runtime.css').read_text())


if __name__ == '__main__':
    main()
