"""Modal slider fit using activity 26’s layout after three crossed links, 1 to 2, 2 to 3 and 3 to 1, at the same three sites.

Only the first three links differ from arm A of activity 24. The noise belongs to the ordered link, as there, so the three crossed
readings are three of the nine that arm C had. Records keep activity 24's format, arm X. A station is one link: (Tx, Rx) degrees.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import traceback

import numpy as np
import torch

from bem_inverse.io import curve_from, digest, read, write
from experiments.benchmark import campaign as B
from . import adaptive_pairs as P, continuous as C, continuous_data as D, cross_pair as X, mixed_circle as M, scene as S, score, table as T
from .frozen_placement import recorded_path
from .replay_fits import readings, utc

ARM = 'X'
SAVED = Path('results/active_sensing/2026-12-30_choose_pairs_during_each_fit')
SITES = [a for a, _ in C.INITIAL]
CROSSED = [(0, 1), (1, 2), (2, 0)]                                    # the ordered links at the start: transmitter site, receiver site
START = [(SITES[t], SITES[r]) for t, r in CROSSED]


def target(shape):
    return B.INPUTS/'inputs'/shape/'truth.json'


def own_noise(shape):
    """The draw of each ordered link, filed under the slot (j, j) that this one-link-per-pair layout gives it."""
    draw = X.noise(M.W.SHAPES.index(shape), P.DRAW)
    return {(j, j): draw[CROSSED[j] if j < 3 else (j, j)] for j in range(6)}


def acquire(job):
    """One continuing fit: three crossed links, then three pairs that the fit chooses before each new reading."""
    out, shape = job
    torch.set_num_threads(1)
    curve = curve_from(read(target(shape)))
    ring, noise, truth = D.Ring(curve, 4.), own_noise(shape), S.State(curve.coefficients*S.LENGTH, 4*S.BACKGROUND_PERMITTIVITY)
    stations, previous, past, before = list(START), None, None, None
    for n in range(3, 7):
        key = shape, P.DRAW, n, ARM
        name = M.filename(key)
        if previous:
            pick = P.choose(design, 'A', previous['stages'][-1])
            pick.update(case=key, previous_fit=digest(out/'fits'/before), previous_observations=digest(out/'observations'/before))
            write(out/'picks'/name, pick)                                # the decision is on disk before any new value exists
            stations = stations+[pick['pair']]
        design = P.layout(stations, 'A')
        pairs, data = X.measure(ring, design, noise, past)
        clean = D.fields(curve, 4., pairs, D.context(D.TRACE))
        np.testing.assert_allclose(data, clean+np.column_stack([noise[j, j] for j in range(n)]), atol=1.e-12, rtol=0.)
        if n == 3:                                                       # the same three values as in the saved mixed fit
            mixed = read(SAVED/'observations'/M.filename((shape, P.DRAW, 3, 'C')))
            slots = [tuple(s) for s in mixed['slots']]
            np.testing.assert_allclose(data, readings(mixed)[:, [slots.index(link) for link in CROSSED]], atol=1.e-12, rtol=0.)
        past = dict(case=key, stations=stations, slots=design.slots, pairs=pairs.degrees, real=data.real, imag=data.imag)
        write(out/'observations'/name, past)
        record = dict(case=key, observations_sha256=digest(out/'observations'/name))
        try:
            P.continue_fit(pairs, data, previous, record)
        finally:
            write(out/'fits'/name, record)
        end = record['stages'][-1]
        final = P.outline(P.L.stage_model(5), end['q'], truth)           # truth scores the finished stage and goes no further
        write(out/'scores'/name, dict(case=key, area_pct=100*min(2., final['errors']['area_error']), **final, passed=end['passes'], valid=end['valid'],
                                      limit=X.fitter.LINES['p95'](end['N']), values=end['N'], misfit=end['M'], fine_misfit=end['M_fine'],
                                      settled=end['stationary'], iterations=record['iterations'], seconds=record['seconds'], complete=n == 6))
        previous, before = record, name
        print(name, 'angles', np.round(stations[-1], 2), 'pass', end['passes'], 'area %.2f%%' % (100*final['errors']['area_error']), flush=True)


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    saved = read(SAVED/'state.json')
    assert saved['status'] == 'complete' and saved['noise'] == T.ETA and saved['initial'] == np.asarray(C.INITIAL).tolist()
    code = {p: h for p, h in saved['sha256'].items() if p.endswith('.py') or p.endswith('truth.json') or not p.startswith('results/')}
    assert all(digest(recorded_path(p)) == h for p, h in code.items())
    # Record the old sources checked above and the current drivers used for this fit.
    code = {str(recorded_path(p).resolve().relative_to(B.ROOT)): h for p, h in code.items()}
    code.update({str(p.relative_to(B.ROOT)): digest(p)
                 for p in [Path(P.__file__), Path(M.__file__), *M.fit_sources()]})
    paths = [Path(__file__).resolve().relative_to(B.ROOT), *(SAVED/'observations'/M.filename((s, P.DRAW, 3, 'C')) for s in P.SHAPES)]
    info = dict(started=utc(), status='running', failures=[], shapes=P.SHAPES, draw=P.DRAW, arms=ARM, frequencies=S.FREQUENCIES_HZ, bands=M.BANDS,
                noise=T.ETA, sites=SITES, crossed=CROSSED, initial=START, circle=M.circle(), contrast=4., **P.MF.METHOD,
                sha256=code | {str(p): digest(p) for p in paths})
    write(out/'state.json', info)
    try:
        with ProcessPoolExecutor(len(P.SHAPES)) as pool:
            list(pool.map(acquire, [(out, s) for s in P.SHAPES]))
        info.update(status='complete')
    except Exception:
        info.update(status='failed')
        info['failures'].append(traceback.format_exc())
        raise
    finally:
        info['sha256'].update({str(p): digest(p) for p in sorted(out.glob('*/*.json'))})
        write(out/'state.json', dict(info, ended=utc()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    run(parser.parse_args().out)
