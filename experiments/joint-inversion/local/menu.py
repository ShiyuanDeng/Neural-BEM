"""Private frequency subsets for the paired ring experiments."""
from time import perf_counter
START = perf_counter()
from functools import lru_cache
import subprocess
import traceback
from unittest.mock import patch

import numpy as np

import check
import ring
from ring import D, L, M, N, ROOT, S, Simulator, Work, rss, setup, write

MENU = tuple(range(400000000,1200000001,100000000))
DEFAULT = MENU[::2]
EXTRA = MENU[1::2]
assert DEFAULT == tuple(ring.FREQ)


@lru_cache(None)
def model(freqs):
    """Reuse the identical ladder when the frequencies match the original."""
    if freqs == DEFAULT[:len(freqs)]:
        return L.stage_model(len(freqs))
    private = M.W.wider_model()

    @lru_cache(None)
    def instance(size, fine=False):
        assert size==28
        with patch.object(S,'FREQUENCIES_HZ',freqs):
            return private.DetailedModel(96 if fine else 48,frequencies=range(len(freqs)))
    private.model = instance
    return private


def main():
    dest = ROOT/'2027-01-01_check_intermediate_frequencies'/'check.json'
    if dest.exists():
        raise FileExistsError(dest)
    cases = setup()[:3]
    info = dict(started=N.utc(),status='running',frequencies=MENU,checks={},
                revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    write(dest,info)
    try:
        with patch.object(S,'FREQUENCIES_HZ',EXTRA), patch.object(check,'FREQ',EXTRA):
            for case in cases:
                result = check.physics(Simulator(case))
                info['checks'][case['case_id']] = result
                assert max(result[k] for k in ('modal_sd','independent_sd','reciprocal_sd')) < .01
                write(dest,info)
        q = M.circle()
        pairs = S.AnglePairs(check.TEST)
        values,jac = model(MENU).fields(q,pairs,jacobian=True)
        info['orders'] = []
        for freqs in [EXTRA,(MENU[0],MENU[1],MENU[4],MENU[5],MENU[8])]:
            work = Work()
            with patch.object(ring,'FREQ',freqs),work.instrument():
                y,j = model(freqs).fields(q,pairs,jacobian=True)
            idx = [MENU.index(f) for f in freqs]
            err = [abs(y-values[idx]).max(),abs(j-jac[idx]).max()]
            info['orders'].append(dict(frequencies=freqs,errors=err,work=work.breakdown()))
            assert max(err)<1.e-9 and work.totals()['factors']==len(freqs)
            assert {w['hz'] for w in work.breakdown()}==set(freqs)
        assert tuple(S.FREQUENCIES_HZ)==tuple(ring.FREQ)==DEFAULT
        info.update(status='complete')
    except Exception:
        info.update(status='failed',error=traceback.format_exc())
        raise
    finally:
        info.update(wall_seconds=perf_counter()-START,peak_rss_kib=rss(),ended=N.utc())
        write(dest,info)


if __name__ == '__main__':
    main()
