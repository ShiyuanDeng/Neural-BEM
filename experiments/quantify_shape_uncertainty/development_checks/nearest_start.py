"""Development seeds only: start a family refit from the family outline nearest to the stored outline, against the plain crop."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from experiments.fit_space_time_shapes.parallel import one_thread
one_thread()
import numpy as np
from experiments.tell_missed_from_ambiguous import label as L, line_fit as X, line_scene as S, checks as C
sys.path.insert(0, str(Path(__file__).parent))
import family_refit as F

ORDERS = np.array([-2, -1, 0, 1])


def nearest(state, rounds=40, nodes=512, fine=4096):
    """The outline of orders -2..1 nearest to the stored one: closest points, then linear least squares, repeated."""
    c, band = state.coefficients, len(state.coefficients)//2
    orders = np.arange(-band, band+1)
    t = 2*np.pi*np.arange(nodes)/nodes
    z = np.exp(1j*np.outer(t, orders))@c
    weight = np.sqrt(np.abs(np.exp(1j*np.outer(t, orders))@(1j*orders*c)))
    a = c[band-2:band+2].copy()
    tau = 2*np.pi*np.arange(fine)/fine
    table = np.exp(1j*np.outer(tau, ORDERS))
    for _ in range(rounds):
        at = np.abs(z[:, None]-(table@a)[None, :]).argmin(axis=1)
        a = np.linalg.lstsq(weight[:, None]*table[at], weight*z, rcond=None)[0]
    gap = np.abs(z[:, None]-(table@a)[None, :]).min(axis=1).max()
    a = a*np.exp(-1j*ORDERS*np.angle(a[3]))
    return np.array([a[2].real, a[2].imag, a[3].real, a[1].real, a[1].imag, a[0].real, a[0].imag, np.log(state.permittivity)]), gap


def one(task):
    folder, case, index = task
    kept = L.prepare(folder, case)
    record = json.loads((Path(folder)/f'start_{index:04d}.json').read_text())
    state = S.State.from_record(record['state'])
    context = X.physics(X.DEFAULT)
    crop = F.project(state, 'no_c2')
    near, gap = nearest(state)
    first = [F.evaluate(q, 'no_c2', kept['traces'], kept['data'], kept['eta'], context, jacobian=False) for q in (crop, near)]
    out = F.minimise(near, 'no_c2', kept['traces'], kept['data'], kept['eta'])
    return dict(seed=case[0], layout=case[1], index=index, stored=record['misfit'], crop_S=None if first[0] is None else first[0][0],
                near_S=None if first[1] is None else first[1][0], gap_mm=1e3*gap, fit=out)


if __name__ == '__main__':
    run, out, workers = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
    cases = [(int(a), b) for a, b in (item.split(':') for item in sys.argv[4:])]
    tasks = []
    for case in cases:
        folder = L.case_folder(run, case)
        tasks += [(str(folder), case, r['index']) for r in L.read_records(folder, 200) if C.passes(r)]
    with ProcessPoolExecutor(workers) as pool, out.open('w') as handle:
        for line in pool.map(one, tasks):
            handle.write(json.dumps(line)+'\n')
