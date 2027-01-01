"""One-start position, mode and frequency rules. No simulator state enters these scores."""
from contextlib import contextmanager
from unittest.mock import patch

import numpy as np

import ring
from menu import DEFAULT, MENU, model
from ring import A, D, L, M, S, Simulator, T, key, noise


class MenuSimulator(Simulator):
    """The cache stays in the harness. Return only the rows requested on each sweep."""
    def reveal(self, link, freqs=DEFAULT):
        from time import perf_counter
        stamp = perf_counter()
        k = key(link)
        if k not in self.cache:
            pair = np.array(k)/1.e6
            with patch.object(S,'FREQUENCIES_HZ',MENU):
                clean = self.ring.signal(S.AnglePairs([pair]))[:,0]
            eps = np.array([noise(self.case,pair,f) for f in MENU])
            self.cache[k] = dict(pair=pair,frequencies=MENU,clean=clean,noise=eps,data=clean+eps)
        observed = self.cache[k]['data'][[MENU.index(f) for f in freqs]]
        self.seconds += perf_counter()-stamp
        return observed.copy()


@contextmanager
def stage_context(freqs):
    """Bind only this single-threaded experiment's current prefix and LU labels."""
    active = model(freqs)
    with patch.object(ring,'FREQ',freqs), patch.object(L,'stage_model',lambda j: active):
        yield active


def design(freqs,q,links):
    with patch.object(ring,'FREQ',freqs):
        _, jac = model(freqs).fields(q,S.AnglePairs(links),jacobian=True)
    return np.concatenate((jac.real,jac.imag),axis=1)/T.ETA


def precision(rows):
    matrix = rows.reshape(-1,28)
    prior = model(DEFAULT).prior(28)
    return matrix.T@matrix + np.diag(prior**-2)


def volume(h):
    sign, logdet = np.linalg.slogdet(h)
    if not np.all(sign>0):
        raise ValueError('Nonpositive precision')
    return logdet - np.log(h[..., -1,-1])


def select_frequencies(q,links):
    rows = design(MENU,q,links)
    h = precision(rows[0])
    freqs, scores = [MENU[0]], []
    for i in range(1,9,2):
        candidates = rows[i:i+2]
        updated = h + candidates.swapaxes(-1,-2) @ candidates
        gains = volume(updated)-volume(h)
        winner = int(gains.argmax())
        freqs.append(MENU[i+winner])
        scores.append(gains)
        h = updated[winner]
    return dict(frequencies=tuple(freqs),gains=scores)


def select_order(freqs,q,links,previous,requested):
    prior = model(DEFAULT).prior(28)
    h = precision(design(freqs,q,links))
    indices = np.setdiff1d(M.held_indices(previous),M.held_indices(requested))
    reduction = 1.-np.diag(np.linalg.inv(h))[indices]/prior[indices]**2
    return dict(previous=previous,requested=requested,indices=indices,reduction=reduction,
                free=requested if reduction.mean()>=.5 else previous)


def select_position(freqs,q,links,nominal):
    h = precision(design(freqs,q,links))
    physics = model(freqs).model(28)
    def gains(pairs):
        with patch.object(ring,'FREQ',freqs):
            jac = A.C.jacobian_rows(physics,q,pairs,T.ETA)[0]
        return volume(h+jac.swapaxes(-1,-2)@jac)-volume(h)
    start = np.asarray(nominal)+[-5.,5.]
    diff = np.eye(2)*.01
    values = gains(np.vstack((nominal,start,start+diff,start-diff))%360)
    gradient = (values[2:4]-values[4:])/.02
    proposal = (start+15*np.tanh(gradient*180/np.pi))%360
    scores = [*values[:2],gains([proposal])[0]]
    choices = np.vstack((nominal,start,proposal))%360
    best = int(np.argmax(scores))
    if key(choices[best]) in set(map(key,links)):
        best = 0
    pair = choices[best]
    return dict(pair=pair,gap_deg=A.C.gap(pair),gain=scores[best],scores=scores,
                candidates=choices,gradient=gradient,selected=best)
