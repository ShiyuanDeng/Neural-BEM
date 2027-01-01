"""R00. Check the local instrument, Jacobian, acquisition boundary and counters."""
from time import perf_counter
START = perf_counter()
import traceback
import subprocess
import numpy as np

from ring import (A, D, FREQ, L, M, N, ROOT, S, T, Budget, Simulator, Work, choose,
                  metrics, noise, rss, run_path, setup, timely, write, FIRST)

OUT = ROOT/'2027-01-01_check_local_solver'
TEST = np.asarray([(13., 77.), (112., 158.), (201., 312.)])


def nodal(curve, contrast, pairs):
    acquisition = D.acquisition(pairs)
    return np.array([D.nodal.solve(curve, S.wavenumber(f)*S.LENGTH, contrast, acquisition, 512,
                                   execution_backend='cpu').prediction for f in FREQ])


def relative(x, ref):
    return [np.linalg.norm(x0-r0)/np.linalg.norm(r0)
            for x0, r0 in ((x.real, ref.real), (x.imag, ref.imag))]


def derivatives(sim):
    coeff = sim.truth.coefficients
    band = len(coeff)//2
    phase = np.angle(coeff[band+1])
    lifted = np.zeros(15, complex)
    for k in range(-band, band+1):
        if abs(k) <= 7:
            lifted[7+k] = coeff[band+k]*np.exp(-1j*k*phase)
        else:
            assert abs(coeff[band+k]) < 1.e-12
    basis = N.H.MF.basis()
    q = np.r_[np.linalg.lstsq(np.vstack((basis.real,basis.imag)),np.r_[lifted.real,lifted.imag],rcond=None)[0],
              np.log(sim.truth.permittivity)]
    np.testing.assert_allclose(basis@q[:-1], lifted, atol=1.e-12)
    model = L.stage_model(5)
    pairs = S.AnglePairs(TEST)
    result = {}
    for fine in (False, True):
        y, jac = model.fields(q, pairs, fine=fine, jacobian=True)
        result['nodes_96' if fine else 'nodes_48'] = tests = {}
        tests['field_error_sd'] = abs(y-D.fields(sim.curve, 4., pairs, D.context(64))).max()/T.ETA
        for name, v, step in [('shape', np.r_[.3,-.2,.7,.1,.2,-.1,.2,np.zeros(21)], 1.e-5),
                              ('material', np.eye(28)[-1], 1.e-4)]:
            def field(h):
                return model.fields(q+h*v, pairs, fine=fine)[0]
            tests[name] = [relative((field(h)-field(-h))/(2*h), jac@v) for h in step*np.array([1.,.3,.1])]
        for index, name in enumerate(['tx','rx']):
            def moved(h):
                return S.AnglePairs(TEST+np.eye(2)[index]*np.rad2deg(h))
            def field(h):
                return model.fields(q, moved(h), fine=fine)[0]
            def modal(h):
                return D.fields(sim.curve, 4., moved(h), D.context(64))
            ref = (modal(1.e-5)-modal(-1.e-5))/2.e-5
            tests[name] = [relative((field(h)-field(-h))/(2*h), ref) for h in (1.e-3,1.e-4,1.e-5)]
    return result


def physics(sim):
    pairs = S.AnglePairs(np.vstack((TEST,[0.,0.])))
    a, b = [D.fields(sim.curve, 4., pairs, D.context(k)) for k in (64,96)]
    c = nodal(sim.curve, 4., pairs)
    reverse = D.acquisition(pairs)
    rev = D.PointSourceAcquisition(reverse.receivers, reverse.sources, paired=True, allow_coincident_scattered=True)
    r = np.array([D.nodal.solve(sim.curve, S.wavenumber(f)*S.LENGTH, 4., rev, 512,
                              execution_backend='cpu').prediction for f in FREQ])
    return dict(modal_sd=np.max(abs(a-b))/T.ETA, independent_sd=np.max(abs(a-c))/T.ETA,
                reciprocal_sd=np.max(abs(c-r))/T.ETA, peak=np.max(abs(a)))


def reject(func):
    try:
        func()
    except ValueError:
        return True
    return False


def check(sim, out):
    circle = sim[0]
    pairs = S.AnglePairs(TEST)
    np.testing.assert_allclose(abs(pairs.positions()),.3)
    np.testing.assert_allclose(S.LENGTH*abs(circle.curve.coefficients[-1]),.05)
    out['zero'] = np.max(abs(nodal(circle.curve, 1., pairs)))
    out['physics'] = {}
    for s in sim:
        out['physics'][s.case] = physics(s)
    out['derivatives'] = {s.case: derivatives(s) for s in sim[:2]}
    work = Work()
    with work.instrument():
        L.stage_model(5).fields(M.circle(), pairs, jacobian=True)
    out['hand'] = dict(**work.totals(), by_size=work.breakdown())
    assert work.totals() == dict(factors=5, rhs=60)
    budget = Budget(1, 5)
    x = budget.request(TEST[0], circle.reveal)
    np.testing.assert_array_equal(x, budget.request(TEST[0], circle.reveal))
    assert len(budget.exposed) == 1
    assert reject(lambda: budget.request(TEST[1], circle.reveal))
    assert reject(lambda: Budget(2, 4).request(TEST[0], circle.reveal))
    assert not timely([dict(returned=.101, valid=True)], .1)
    assert noise(circle.case, TEST[0], FREQ[0]) != noise(circle.case, TEST[0][::-1], FREQ[0])
    out['budget'] = 'repeat, exposure, late-only and ordered noise checks passed'
    out['trace'] = record = {}
    run_path(circle.reveal, FIRST, 4, choose, 30., record)
    assert record['reads']==20 and record['pairs']==4 and len(record['checkpoints'])==6
    assert record['answer']['links']==4 and record['seconds'] < 30
    assert any(x['kind']=='modal_factor' for x in record['work'])
    pick = next(x for x in record['actions'] if x['action']=='choose')
    end = record['checkpoints'][pick['checkpoint']]
    source = np.column_stack([circle.reveal(p) for p in record['links']])
    out['sentinels'] = []
    for sentinel in (1234.+7j, -9888.-2j):
        masked = source.copy()
        masked[:,3:] = sentinel
        data = masked[:,:3].copy()
        loss = L.stage_model(5).evaluate(end['q'],S.AnglePairs(FIRST),data,T.ETA)[0]
        repeat = choose(FIRST,dict(q=end['q'], N=2*data.size, M=loss, valid=True))
        out['sentinels'].append(repeat)
        np.testing.assert_array_equal(repeat['pair'],pick['pair'])
        np.testing.assert_allclose(repeat['gain'],pick['gain'],rtol=1.e-12)
    out['score'] = metrics(record['answer']['q'],circle.truth)
    assert out['score']['status']=='ok'
    assert out['zero'] < 1.e-10
    for row in out['physics'].values():
        assert max(row[k] for k in ('modal_sd','independent_sd','reciprocal_sd')) < .01
    for obj in out['derivatives'].values():
        for row in obj.values():
            assert row['field_error_sd'] < .01
            assert all(max(max(pair) for pair in row[k][-2:]) < .001 for k in ('shape','material','tx','rx'))


if __name__ == '__main__':
    path = OUT/'check.json'
    if path.exists():
        raise FileExistsError(path)
    rows = setup()
    out = dict(started=N.utc(), revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
               setup_seconds=perf_counter()-START, status='running')
    try:
        check([Simulator(row) for row in rows[:3]], out)
        out.update(status='passed')
    except Exception:
        out.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        out.update(ended=N.utc(), wall_seconds=perf_counter()-START, peak_rss_kib=rss())
        write(path, out)
        print(path, out['status'], out['wall_seconds'])
