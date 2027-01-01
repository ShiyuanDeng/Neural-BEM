"""An acquisition score at the initial circle. No fitted-state update or candidate data."""
from unittest.mock import patch
import numpy as np

import decisions
import ring
from menu import DEFAULT, model
from ring import A, M, S, T


def select(links, measured, nominal):
    freqs = DEFAULT[:2]
    q = M.circle()
    active = model(freqs)
    with patch.object(ring, 'FREQ', freqs):
        values, jac = active.fields(q, S.AnglePairs(links), jacobian=True)
        residual = measured-values
        vector = np.concatenate((residual.real, residual.imag), axis=1).ravel()/T.ETA
        rows = np.concatenate((jac.real, jac.imag), axis=1).reshape(-1,len(q))/T.ETA
        h = decisions.precision(rows)
        direction = rows.T@vector
        direction -= h[:, -1]*(direction[-1]/h[-1, -1])
        direction[-1] = 0.
        prior_var = direction@np.linalg.solve(h,direction)
        physics = active.model(28)

        def score(pairs):
            j = A.C.jacobian_rows(physics,q,pairs,T.ETA)[0]
            updated = h+j.swapaxes(-1,-2)@j
            future = np.linalg.solve(updated, np.broadcast_to(direction,(len(pairs),len(q)))[...,None])
            return (prior_var-future[...,0]@direction)/max(prior_var,1.e-20)

        anchor = np.asarray(nominal)
        delta = .01*np.eye(2)
        initial = score(np.vstack((anchor,anchor+delta,anchor-delta))%360)
        gradient = (initial[1:3]-initial[3:])/.02
        proposal = (anchor+12*np.tanh(gradient*180/np.pi))%360
        scores = np.array([initial[0],score([proposal])[0]])
        assert np.isfinite(scores).all()
        winner = int(scores[1]>scores[0])
        pair = (anchor,proposal)[winner]
        return dict(pair=pair, selected=winner, scores=scores, gradient=gradient,
                    prior_var=prior_var, candidates=[anchor,proposal], gap_deg=A.C.gap(pair))
