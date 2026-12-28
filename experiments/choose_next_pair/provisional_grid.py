"""Rank the grid at a physically possible but untrusted fit. Replay on exact saved prefixes only."""
import argparse
import json
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
import torch

from bem_inverse.io import digest, portable, read, write
from experiments.benchmark import campaign as B

from . import checked_fit as K
from . import checked_rule as G
from . import compare_continuous as original
from . import continuous as C
from . import scene as S

SOURCE = B.ROOT/'results/active_sensing/2026-12-28_checked_ring_pairs'


def choose(fit, measured, data, eta):
    """Use a single provisional centre only when it is physical and its original fit flag is bad."""
    normal = G.choose(fit, measured, data, eta)
    if normal['reason'] not in ('data check failed', 'fit stalled'):
        return normal
    q = np.asarray(fit['q'], float)
    if K.problem(q):
        return normal
    if q.shape != (S.NUMBERS,) or fit['N'] != 2*np.size(data):
        raise ValueError('Wrong measured history.')
    value, jac = K.fields(q, S.AnglePairs(measured), jacobian=True)
    measured_cost = np.sum(np.abs((value-data)/eta)**2)
    if not np.isfinite(measured_cost) or not np.isclose(measured_cost, fit['M'], rtol=1.e-8, atol=1.e-7):
        raise ValueError('Stale fit on a different measured prefix.')
    A = np.concatenate((jac.real, jac.imag), axis=0).reshape(-1, S.NUMBERS)/eta
    score = C.MeanGain(K.model(S.NUMBERS), [q], [A], eta)
    pick = C.search(score, measured, 'grid')
    return dict(pick, reason='provisional centre', warning=normal['reason'], M=measured_cost,
                passes=fit['passes'], stationary=fit['stationary'], alternatives=0)


def path_key(pairs):
    return tuple(map(tuple, S.AnglePairs(pairs).degrees))


def replay(initial, saved, eta):
    """The lookup happens after the decision. No field is generated to fill a gap."""
    row = initial
    for n in (4, 5, 6):
        data = np.array(row['real'])+1j*np.array(row['imag'])
        pick = choose(row['fit'], row['pairs'], data, eta)
        next_row = saved.get(path_key(row['pairs']+[pick['pair']]))
        if next_row is not None and next_row['previous_id'] != row['fit_id']:
            raise ValueError('A continuation must use the same previous fit.')
        yield n, row, pick, next_row
        if next_row is None:
            break
        row = next_row


def report_previous(check):
    """For reporting only. Both resolutions must strictly favour the previous answer."""
    return check['reversal'] is not None and bool(np.all(np.array(check['previous'])+1 < check['current']))


def run(out):
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    started = perf_counter()
    inputs = [SOURCE/name for name in ('run.json', 'steps.jsonl', 'previous.json')]
    sources = [Path(__file__).with_name(name+'.py') for name in
               ('provisional_grid', 'checked_rule', 'checked_fit', 'model', 'rules', 'continuous')]
    out.mkdir(parents=True, exist_ok=False)
    info = dict(started=original.utc(), status='running', cpu_threads=1, workers=0,
                sha256={str(f.relative_to(B.ROOT)): digest(f) for f in inputs+sources+[G.LAYOUT]})
    write(out/'run.json', info)
    try:
        settings, checks = read(inputs[0]), read(inputs[2])
        if settings['status'] != 'complete' or checks['steps_sha256'] != digest(inputs[1]):
            raise ValueError('Inconsistent saved data.')
        rows = [json.loads(line) for line in inputs[1].read_text().splitlines()]
        old = {(x['shape'], x['repeat'], x['n']): x for x in rows if x['policy']=='old_grid'}
        by_id = {(x['shape'], x['repeat'], x['fit_id']): x for x in rows if not x['reused']}
        previous = {(x['shape'], x['repeat'], x['fit_id']): report_previous(x) for x in checks['comparisons']}

        def guarded(row):
            s, i = row['shape'], row['repeat']
            return by_id[s, i, row['previous_id']] if previous[s, i, row['fit_id']] else row

        def errors(block):
            n = len(block)
            if n != 36:
                raise ValueError('Incomplete policy.')
            return dict(mean=np.mean([x['capped_area'] for x in block]),
                        with_reporting_check=np.mean([guarded(x)['capped_area'] for x in block]),
                        replacements=sum(guarded(x)['fit_id'] != x['fit_id'] for x in block))

        events, supported = [], []
        with (out/'choices.jsonl').open('x') as handle:
            for first in [x for x in rows if x['policy']=='shared']:
                s, i = first['shape'], first['repeat']
                if perf_counter()-started > 300:
                    raise TimeoutError('Replay time limit.')
                saved = {path_key(x['pairs']): x for (a, b, _), x in by_id.items() if a==s and b==i}
                for n, before, pick, after in replay(first, saved, settings['noise']):
                    reference = old[s, i, n]
                    event = dict(shape=s, repeat=i, n=n, fit_id=before['fit_id'], pick=pick,
                                 supported=after is not None, next_id=after['fit_id'] if after else None,
                                 matches_old_grid=before['pairs']+[pick['pair']]==reference['pairs'])
                    if after:
                        supported.append(after)
                    events.append(event)
                    handle.write(json.dumps(portable(event), allow_nan=False)+'\n')
                    handle.flush()
        failed = [x for x in events if x['n']==4 and x['pick']['reason']=='provisional centre']
        results = {p: errors([x for x in rows if x['policy']==p]) for p in settings['policies']}
        if len(supported) == 36:
            results['provisional_grid'] = errors(supported)
        summary = dict(attempts=len(events), supported=len(supported),
                       complete=sum(x['n']==6 for x in supported), failed_starts=len(failed),
                       first_matches=sum(x['matches_old_grid'] for x in failed),
                       matched_prefixes=sum(x['matches_old_grid'] for x in events),
                       policies=results, within_margin=bool(len(supported)==36 and
                           results['provisional_grid']['mean'] <= results['old_grid']['mean']+.0025))
        write(out/'summary.json', summary)
        print(json.dumps(portable(summary), indent=2))
        info['status'] = 'complete'
    except Exception:
        info.update(status='failed', failure=traceback.format_exc())
        raise
    finally:
        write(out/'run.json', dict(info, ended=original.utc(), seconds=perf_counter()-started))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    run(parser.parse_args().out)
