"""Prototype on a DEVELOPMENT seed: the solver's J against central finite differences of F along the slider's own step."""
import json
import sys
from pathlib import Path
from time import perf_counter

from experiments.fit_space_time_shapes.parallel import one_thread

one_thread()

import numpy as np  # noqa: E402

from bem_inverse.continuation.geometry import FourierCurve  # noqa: E402

from experiments.tell_missed_from_ambiguous import checks as C  # noqa: E402
from experiments.tell_missed_from_ambiguous import label as L  # noqa: E402
from experiments.tell_missed_from_ambiguous import line_fit as X  # noqa: E402
from experiments.tell_missed_from_ambiguous import line_scene as S  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from refit_timing import linearise  # noqa: E402


def moved(state, space, a, log_step):
    curve = FourierCurve(space.curve.coefficients+space.derivatives@a)
    return X.state_from(curve, state.permittivity*np.exp(log_step))


def stacked(prediction, eta):
    flat = np.concatenate(list(prediction))/eta
    return np.concatenate((flat.real, flat.imag))


def main():
    run, case, index = Path(sys.argv[1]), (int(sys.argv[2]), sys.argv[3]), int(sys.argv[4])
    folder = L.case_folder(run, case)
    kept = L.prepare(folder, case)
    record = json.loads((folder/f'start_{index:04d}.json').read_text())
    state = S.State.from_record(record['state'])
    traces, data, eta = kept['traces'], kept['data'], kept['eta']
    clock = perf_counter()
    S_, r, J, space, update = linearise(state, traces, data, eta)
    print('S', S_, 'stored', record['misfit'], 'J shape', J.shape, 'seconds', perf_counter()-clock, 'labels', space.labels,
          'storage band', space.curve.band, 'rank', space.rank)
    for h in (1e-4, 1e-5, 1e-6):
        worst = 0.
        for i in range(J.shape[1]):
            a, e = np.zeros(J.shape[1]-1), 0.
            if i < J.shape[1]-1:
                a[i] = h
            else:
                e = h*100
            plus = stacked(X.predict(moved(state, space, a, e), traces, X.DEFAULT), eta)
            minus = stacked(X.predict(moved(state, space, -a, -e), traces, X.DEFAULT), eta)
            numeric = (plus-minus)/(2*(h if i < J.shape[1]-1 else e))
            error = np.linalg.norm(numeric-J[:, i])/np.linalg.norm(J[:, i])
            worst = max(worst, error)
            print(f'  step {h:g} column {i}: relative difference {error:.2e}, column norm {np.linalg.norm(J[:, i]):.3e}')
        print(f'step {h:g}: worst column {worst:.2e}')
    J_fine = linearise(state, traces, data, eta, fine=True)[2]
    print('J at twice the resolution: relative difference', np.linalg.norm(J_fine-J)/np.linalg.norm(J))
    print('column norms', np.linalg.norm(J, axis=0))
    print('eigenvalues of H', np.linalg.eigvalsh(J.T@J))


if __name__ == '__main__':
    main()
