"""Activity 38. Post-run checks and film labels only. No fitting or selection."""
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.linalg import eigh
import shapely

from .fresnel_pairs import (A, FAILED, L, OUT, START, digest, hashes, jac_rows, outline,
                            polygon, read, relative, save_film, unpack, working, write)


def inspect(q):
    return {str(n): shapely.is_valid_reason(polygon(outline(q, n)))
            for n in (512, 1024, 16384, 32768, 65536, 131072)}


def explain_neighbours(q, data):
    """Trace the rejected local shapes using only the original three acquired traces."""
    model = L.stage_model(5)
    a = jac_rows(q, START, working(data)).reshape(-1, 28)
    h = a.T@a+np.diag(1/model.prior(28)**2)
    d = eigh(A.map_change(model, q), h)[1][:, -1]
    checks = []
    for i in range(32):
        why = []
        for x in (q-d*2.**-i, q+d*2.**-i):
            why.append(model.problem(x) or (None if polygon(outline(x, 16384)).is_valid
                                           else 'crossing at 16384'))
        assert any(why)
        checks.append(dict(halves=i, reasons=why))
    return checks


def main():
    state = read(OUT/'state.json')
    assert state['status'] == 'incomplete' and state['sha256'] == hashes()
    assert state['arms'] == {'active': [3], 'preset': [3, 4, 5, 6]}
    film = read(OUT/'film.json')
    shared = read(OUT/'fits/shared_3.json')
    old = read(FAILED/'fits/shared_3.json')
    assert old['stages'][:2] == shared['stages'][:2]
    for a, b in zip(old['stages'][2]['frames'][:26], shared['stages'][2]['frames'][:26], strict=True):
        assert a == b
    assert shared['stages'][2]['trials'][43]['damping'] == film['restart']['next_damping']
    data = unpack(read(OUT/'observations/shared_3.json')['values'])
    q = np.asarray(shared['stages'][-1]['q'])
    trace = explain_neighbours(q, data)
    elapsed = (datetime.fromisoformat(read(OUT/'picks/preset_4.json')['chosen'])
               - datetime.fromisoformat(shared['finished'])).total_seconds()
    film['failures']['active'].update(
        reason='No valid pair of neighbours in 32 attempts. No scores or fourth link.',
        elapsed_upper_bound_seconds=elapsed)
    film['definitions']['timing'] += (' Totals omit the rejected suffix and failed choice. '
        'The upper bound for the failed choice includes intervening file operations.')
    film['definitions']['valid'] = ('A post-run crossing at any of three finer resolutions invalidates '
                                    'the stage even if the original guard passed.')
    film['definitions']['area_error'] += ' The 16,384-point area is descriptive only for invalid paths.'
    rows = {}
    for arm, records in film['arms'].items():
        for record in records:
            for stage in record['stages']:
                reasons = inspect(np.asarray(stage['q']))
                rows[f"{arm}_{record['n']}_{stage['name']}"] = reasons
                stage['guard_valid'] = stage['valid']
                stage['valid'] = all(reasons[str(n)] == 'Valid Geometry' for n in (32768, 65536, 131072))
                stage['postcheck_valid'] = stage['valid']
            record['postcheck_valid'] = record['stages'][-1]['valid']
            record['failure'] = ('Earlier shared outline crossed itself. This endpoint is diagnostic only.'
                                 if record['postcheck_valid'] else 'The outline crosses itself at finer sampling.')
            if arm == 'active':
                record['failure'] += ' No valid neighbour pair for link four.'
            if record['n'] == 6:
                errors = relative(unpack(record['heldout_predicted']), unpack(record['heldout_measured']))
                np.testing.assert_allclose(errors, record['heldout_by_frequency'])
                np.testing.assert_allclose(np.sqrt(np.mean(errors**2)), record['heldout_relative_error'])
    write(OUT/'review.json', dict(prefix_identical_through_step=25, incoming_damping=film['restart']['next_damping'],
                                  neighbour_failures=trace, postcheck=rows, choice_wall_upper_bound=elapsed,
                                  interpretation='No valid comparison. Raw scores are descriptive only.'))
    save_film(film)
    state.update(postcheck='Failed geometry at 2–3 GHz, no active choice. See review.json.',
                 sha256=hashes())
    state['source_sha256'][str(Path(__file__).relative_to(Path.cwd()))] = digest(__file__)
    write(OUT/'state.json', state)
    assert read(OUT/'state.json')['sha256'] == hashes()


if __name__ == '__main__':
    main()
