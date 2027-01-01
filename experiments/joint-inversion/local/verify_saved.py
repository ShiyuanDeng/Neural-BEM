"""Finish R00 from the preserved trajectory. Never optimize the outline here."""
from time import perf_counter
START = perf_counter()
import traceback
import numpy as np
import shapely
from ring import (FIRST, L, M, N, ROOT, S, T, Simulator, choose, digest, metrics, read,
                  rss, setup, timely, write)

source = ROOT/'2027-01-01_check_local_solver/check.json'
path = ROOT/'2027-01-01_check_invalid_endpoint/check.json'


def check(out):
    circle = Simulator(setup()[0])
    d = read(source)
    r = d['trace']
    cp = r['checkpoints']
    assert (r['pairs'],r['reads'],len(cp)) == (4,20,6) and r['seconds'] < 30
    assert r['answer'] == timely(cp,30) == cp[-2] and not cp[-1]['valid']
    assert all(p['returned'] < q['returned'] for p,q in zip(cp,cp[1:]))
    assert d['zero'] < 1.e-10 and 'passed' in d['budget']
    assert (d['hand']['factors'],d['hand']['rhs']) == (5,60)
    for name,suffix in [('factors','factor'),('rhs','rhs')]:
        assert r[name] == sum(w['count'] for w in r['work'] if w['kind'].endswith(suffix))
    assert any(w['kind']=='modal_factor' for w in r['work'])
    assert all(max(row[k] for k in ('modal_sd','independent_sd','reciprocal_sd')) < .01
               for row in d['physics'].values())
    for obj in d['derivatives'].values():
        for row in obj.values():
            assert row['field_error_sd'] < .01
            assert all(max(max(pair) for pair in row[k][-2:]) < .001 for k in ('shape','material','tx','rx'))
    data = np.column_stack([circle.reveal(p) for p in r['links']])
    out['checkpoints'] = []
    for p in cp:
        q = np.array(p['q'])
        j,n = p['count'], p['links']
        pairs = S.AnglePairs(r['links'][:n])
        losses = [L.stage_model(j).evaluate(q,pairs,data[:j,:n],T.ETA,fine=f)[0] for f in (False,True)]
        np.testing.assert_allclose(losses,[p['loss'],p['fine']],rtol=1.e-8)
        z = L.stage_model(5).state(q).points(16384)
        poly = shapely.Polygon(np.c_[z.real,z.imag])
        assert poly.is_valid == p['valid']
        out['checkpoints'].append(dict(losses=losses,geometry=shapely.is_valid_reason(poly)))
    pick = next(a for a in r['actions'] if a['action']=='choose')
    end = cp[pick['checkpoint']]
    out['sentinels'] = []
    for sentinel in (1234.+7j,-9888.-2j):
        masked = data.copy()
        masked[:,3:] = sentinel
        seen = masked[:,:3].copy()
        q = np.array(end['q'])
        loss = L.stage_model(5).evaluate(q,S.AnglePairs(FIRST),seen,T.ETA)[0]
        repeat = choose(FIRST,dict(q=q,N=2*seen.size,M=loss,valid=True))
        out['sentinels'].append(repeat)
        np.testing.assert_array_equal(repeat['pair'],pick['pair'])
        np.testing.assert_allclose(repeat['gain'],pick['gain'],rtol=1.e-12)
    x = M.circle()
    truth = L.stage_model(5).state(x)
    assert metrics(x,truth)['iou'] == 1.
    x[0] += .065
    intersection = 2*np.pi/3-np.sqrt(3)/2
    out['translated_iou'] = metrics(x,truth)['iou']
    np.testing.assert_allclose(out['translated_iou'],intersection/(2*np.pi-intersection),atol=1.e-6)
    out['invalid'] = metrics(cp[-1]['q'],circle.truth)
    assert out['invalid']['status']=='invalid'
    out['score'] = metrics(r['answer']['q'],circle.truth)
    assert out['score']['status']=='ok'


if __name__ == '__main__':
    if path.exists():
        raise FileExistsError(path)
    out = dict(source=source,sha256=digest(source),started=N.utc())
    try:
        check(out)
        out.update(status='passed')
    except Exception:
        out.update(status='failed',error=traceback.format_exc())
        raise
    finally:
        out.update(ended=N.utc(),wall_seconds=perf_counter()-START,peak_rss_kib=rss())
        write(path,out)
        print(out['status'],out.get('score'),out['wall_seconds'],out['peak_rss_kib'])
