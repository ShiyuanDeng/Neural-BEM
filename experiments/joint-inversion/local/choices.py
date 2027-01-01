"""Bounded joint decisions, one centred trajectory. Only the harness sees the truth."""
from time import perf_counter
START = perf_counter()
from contextlib import contextmanager
from dataclasses import replace
import os
import random
import subprocess
import sys
import traceback
from multiprocessing import get_context
from unittest.mock import patch

import numpy as np
import decisions as policy
import early_pair
from fresh import cases, geometry, evaluate, Fresh, D, FIRST, L, M, N, ROOT, S, T, LIMIT, MENU, read, write, digest, key, rss, HERE
from menu import DEFAULT, model
from release import Deadline, RESERVE
from repair import FIVE
from ring import Work, a4_fields, polygon, timely, noise

METHODS = ['five'] + [format(i, '03b') for i in range(8)] + ['frozen']


def frequencies(q, links, cautious):
    rows = policy.design(MENU, q, links)
    h = policy.precision(rows[:3:2])
    selected, scores = list(DEFAULT[:2]), []
    for i in (3, 5, 7):
        v = rows[i:i+2]
        full = h + v.transpose(0, 2, 1) @ v
        gain = policy.volume(full) - policy.volume(h)
        utility = gain / np.sqrt([1., 2.]) if cautious and i==3 else gain
        best = int(utility.argmax())
        selected.append(MENU[i+best])
        scores.append(gain)
        h = full[best]
    return dict(frequencies=tuple(selected), gains=scores, cautious=cautious)


def release_order(active, q, pairs, data, base, higher, threshold):
    y, jac = active.fields(q, pairs, jacobian=True)
    rows = np.concatenate((jac.real, jac.imag), axis=1)/T.ETA
    h = policy.precision(rows)
    cols = np.setdiff1d(M.held_indices(base), M.held_indices(higher))
    prior = active.prior(28)
    reduction = 1 - np.diag(np.linalg.inv(h))[cols]/prior[cols]**2
    residual = np.linalg.norm(y-data)**2/(2*data.size*T.ETA**2)
    early = residual > 1.21 and reduction.mean() >= threshold
    return dict(free=higher if early else base, reduction=reduction, residual=residual, threshold=threshold)


@contextmanager
def trace(active, stage, check, steps, reuse=False, plateau=False):
    """Track damped proposals and actual acceptances, including unfinished stages."""
    step, evaluate = active.step, active.evaluate
    start = perf_counter()
    trials = stage['trace'] = []
    cache = []

    def propose(x, values, damping):
        check()
        if plateau and not damping and trials and 'fine_seconds' not in stage:
            t = trials[-1]
            if 'q' in t and t['cost']>.999*t['before']:
                stage['plateau'] = True
                return None, 0.
        if damping:
            trials.append(dict(before=values[1], damping=damping, at=perf_counter()-start))
        move, drop = step(x, values, damping)
        if damping:
            trials[-1].update(prediction=drop, solved=move is not None, end=perf_counter()-start)
        return move, drop

    def measure(x, *args, fine=False):
        check()
        duplicate = not trials and not fine and cache and np.array_equal(cache[0], x)
        if duplicate:
            stage['duplicate'] = True
        tic = perf_counter()
        values = cache[1] if reuse and duplicate else evaluate(x, *args, fine=fine)
        if fine:
            stage['fine_seconds'] = perf_counter()-tic
        elif not trials:
            if duplicate:
                stage.update(duplicate_seconds=perf_counter()-tic, reused=reuse)
            else:
                cache.extend((x.copy(), values))
                stage.update(entry=values[1], entry_loss=values[0])
        else:
            trial = trials[-1]
            trial.update(cost=values[1], end=perf_counter()-start)
            if values[1] < trial['before']:
                trial.update(q=x.copy(), loss=values[0])
        return values

    with patch.object(active, 'step', propose), patch.object(active, 'evaluate', measure), \
         patch.object(active, 'SETTINGS', replace(active.SETTINGS, most_steps=steps, most_trials=12)):
        try:
            yield
        finally:
            stage.update(seconds=perf_counter()-start)


@contextmanager
def reuse_probe(active, q, pairs, stage, enabled):
    """Scope the order probe to this prefix. The fitter never mutates field arrays."""
    if not enabled:
        yield
        return
    fields = active.fields
    saved = []

    def same(x, sites, fine=False, jacobian=False):
        if not fine and jacobian and sites is pairs and np.array_equal(x, q):
            if saved:
                stage['probe_hit'] = True
                return saved[0]
            saved.append(fields(x, sites, jacobian=True))
            return saved[0]
        return fields(x, sites, fine=fine, jacobian=jacobian)

    with patch.object(active, 'fields', same):
        yield


def fit(method, reveal):
    start = perf_counter()
    acquisition = 0.
    actions, stages, checkpoints, links, data = [], [], [], [], []
    work = Work()
    out = dict(actions=actions, stages=stages, checkpoints=checkpoints, links=links,
               selection_seconds=0., deadline_stop=False)
    variant, _, method = method.rpartition('_')
    assert variant in ('', 'cache', 'short', 'light', 'detail', 'early', 'jump', 'stop', 'both', 'direct', 'directstop', 'independent', 'before')
    before = variant == 'before'
    reuse = bool(variant)
    earlier = before or variant in ('detail','early','jump','stop','both')
    cautious = variant in ('jump','both')
    plateau = before or variant in ('stop','both','directstop','independent')
    cutoff = 12 if before or variant in ('light','early','jump','stop','both','direct','directstop','independent') else T.TRACE_CUTOFF
    out['cutoff'] = cutoff
    warm_steps = 3 if variant == 'short' else 6
    fixed = method == 'five'
    pos, order, freq = [x == '1' for x in ('000' if fixed else '111' if method == 'frozen' else method)]
    selected = DEFAULT
    bands = [6,12,22,28,28] if (before and not order) or variant in ('direct','directstop') else list(M.BANDS)
    driver = N.private(M)
    driver.BANDS = bands

    def clock():
        return perf_counter()-start-acquisition

    def check():
        if clock() >= LIMIT-RESERVE:
            raise Deadline

    def choose(label, fn, *args):
        check()
        work.phase = label
        act = dict(action=label, at=clock(), checkpoint=len(checkpoints)-1)
        actions.append(act)
        try:
            with work.instrument():
                act.update(fn(*args))
        finally:
            act.update(seconds=clock()-act['at'], work=work.totals())
            out['selection_seconds'] += act['seconds']
        return act

    def acquire(pair, subset):
        nonlocal acquisition
        check()
        pair = tuple(np.array(key(pair))/1.e6)
        if pair not in links:
            assert len(links) < 5
            links.append(pair)
            data.append({})
        sample = data[links.index(pair)]
        assert not set(sample).intersection(subset) and len(subset)+sum(map(len, data)) <= 25
        tic = perf_counter()
        values = reveal(pair, subset)
        acquisition += perf_counter()-tic
        sample.update(zip(subset, values, strict=True))
        actions.append(dict(action='reveal', pair=pair, frequencies=subset, at=clock(),
                            reads=sum(map(len, data)), gap=policy.A.C.gap(pair)))

    def checkpoint(x, loss, partial):
        valid = polygon(L.stage_model(5).state(x)).is_valid
        checkpoints.append(dict(q=x, loss=loss, valid=valid, count=j, free=bands[j-1],
                                links=len(links), partial=partial, returned=clock(), work=work.totals()))

    try:
        for pair in FIVE[:5 if fixed else 4]:
            acquire(pair, selected if fixed else selected[:2])
        if before:
            y0 = np.array([[s[f] for s in data] for f in DEFAULT[:2]])
            fifth = FIVE[-1]
            if pos:
                fifth = choose('position', early_pair.select, links, y0, fifth)['pair']
            acquire(fifth, DEFAULT[:2])
        work.phase = 'warmup'
        operations = D._Warmup.operations

        def limited(*args, **kwargs):
            first = operations(*args, **kwargs)[0]
            return [replace(first, stage=replace(first.stage, iterations=warm_steps),
                            optimizer=replace(first.optimizer, avoid_terminal_linearization=True) if reuse else first.optimizer)]

        def timed(*args, **kwargs):
            check()
            return factor(*args, **kwargs)

        tic = clock()
        try:
            with work.instrument(), patch.object(D._Warmup, 'operations', limited):
                factor = a4_fields.lu_factor
                with patch.object(a4_fields, 'lu_factor', timed), patch.object(T, 'TRACE_CUTOFF', cutoff):
                    warm = M.warmup(M.initial(), S.AnglePairs(links), np.array([[s[DEFAULT[0]] for s in data]]))
        finally:
            out['warmup_seconds'] = clock()-tic
        out['warmup'] = warm
        q = warm['q']
        for j in range(1, 6):
            check()
            if j == 3 and not fixed:
                state = checkpoints[0]['q'] if method == 'frozen' else q
                if freq:
                    selected = choose('frequency', frequencies, state, links, cautious)['frequencies']
                pair = FIVE[-1]
                if pos and not before:
                    pair = choose('position', policy.select_position, selected, state, links, pair)['pair']
                for link in links:
                    acquire(link, selected[2:])
                if not before:
                    acquire(pair, selected)
            prefix = selected[:j]
            pairs = S.AnglePairs(links)
            y = np.array([[s[f] for s in data] for f in prefix])
            stage = dict(count=j, frequencies=prefix, links=len(links), at=clock())
            stages.append(stage)
            with policy.stage_context(prefix) as active, reuse_probe(active, q, pairs, stage, reuse and order and 2 <= j <= 4):
                if order and 2 <= j <= 4:
                    bands[j-1] = choose('order_'+str(j), release_order, active, q, pairs, y,
                                        M.BANDS[j-1], M.BANDS[j],
                                        .05 if j==3 and earlier else .2)['free']
                stage.update(free=bands[j-1])
                work.phase = 'stage_'+str(j)
                try:
                    with work.instrument(), trace(active, stage, check, 6, reuse, plateau and j==5):
                        end = N.stage(driver, q, pairs, y)
                except Deadline:
                    last = next((t for t in reversed(stage['trace']) if 'q' in t), None)
                    if last:
                        checkpoint(last['q'], last['loss'], True)
                    raise
                assert len(stage['trace']) == end['trials']
                assert sum('q' in t for t in stage['trace']) == end['steps']
                stage.update(stop='plateau' if stage.get('plateau') else end['stop'], fine=end['M_fine'], passes=end['passes'])
                q = np.array(end['q'])
                checkpoint(q, end['M'], False)
    except Deadline:
        out.update(deadline_stop=True, interrupted_phase=work.phase)
    except Exception:
        out.update(error=traceback.format_exc())
    out.update(answer=timely(checkpoints, LIMIT), pairs=len(links), reads=sum(map(len, data)),
               frequencies=selected, acquisition_seconds=acquisition, peak_rss_kib=rss(),
               work=work.breakdown(), **work.totals())
    out['seconds'] = clock()
    out['fit_seconds'] = out['seconds']-out['selection_seconds']
    if out['seconds'] > LIMIT:
        out['error'] = 'online overrun'
    return out


def folder(batch, split):
    return ROOT/f'2027-01-01_{batch}_{split}'


def offline(path, truth, sim):
    path['scores'] = evaluate(path, truth)
    seen = set()
    obs = []
    for a in path['actions']:
        if a['action'] == 'reveal':
            k = key(a['pair'])
            for f in a['frequencies']:
                assert (k, f) not in seen
                seen.add((k, f))
                obs.append((sim.cache[k], MENU.index(f)))
            assert len(seen) == a['reads']
    assert len(seen) == path['reads'] <= 25 and len({k for k, f in seen}) == path['pairs'] <= 5
    if obs:
        clean, eps = (np.linalg.norm([rec[name][i] for rec, i in obs]) for name in ('clean','noise'))
        path['snr_db'] = 20*np.log10(clean/eps)
    if 'warmup' in path:
        assert any(w['kind']=='modal_factor' and w['count']>0 for w in path['work'])
    for name in ('factors','rhs'):
        assert path[name] == sum(w['count'] for w in path['work'] if w['kind'].endswith(name.rstrip('s') if name=='factors' else name))
    def score(x):
        a = polygon(L.stage_model(5).state(np.asarray(x)))
        return 1-a.intersection(truth).area/a.union(truth).area if a.is_valid else 1.
    if 'warmup' in path:
        path['warmup']['E'] = score(path['warmup']['q'])
    for cp in path['checkpoints']:
        cp['E'] = score(cp['q'])
    final = path['stages'][-1] if path['stages'] else {}
    accepted = [t for t in final.get('trace',[]) if 'q' in t]
    if len(accepted) >= 2:
        final['penultimate_E'] = score(accepted[-2]['q'])


def worker(args):
    cpu, root, rows, methods, draws = args
    os.sched_setaffinity(0, {cpu})
    errors = []
    for row in rows:
        ident = row['case_id']
        curve, truth, err = geometry(row)
        ring = D.Ring(curve, 4.)
        ring.physics = D.context(96)
        tic = perf_counter()
        pairs = S.AnglePairs(FIVE)
        with patch.object(S, 'FREQUENCIES_HZ', MENU):
            y = ring.signal(pairs)
            diff = float(abs(y-D.fields(curve,4.,pairs,D.context(128))).max()/T.ETA)
        write(root/'checks'/(ident+'.json'), dict(vertex_error_m=err, refinement_sd=diff, seconds=perf_counter()-tic))
        assert diff < .1
        for draw in range(draws):
            order = random.Random(20270123+draw*100+int(row['index'])).sample(methods,len(methods))
            tag = ':pose29' if root.name=='2027-01-01_before_dev' else ''
            sim = Fresh(ring, ident+tag+(':1' if draw else ''))
            paths = {m:fit(m,sim.reveal) for m in order}
            tic = perf_counter()
            for m, path in paths.items():
                offline(path,truth,sim)
                if 'error' in path:
                    errors.append([ident, draw, m, path['error']])
            dest = root/f'draw_{draw}'/ident/'block.json'
            write(dest, dict(case_id=ident, draw=draw, cpu=cpu, paths=paths, order=order,
                             acquisitions=list(sim.cache.values()), simulation_seconds=sim.seconds,
                             scoring_seconds=perf_counter()-tic))
            for path in read(dest)['paths'].values():
                assert timely(path['checkpoints'],LIMIT) == path['answer']
            print(row['index'], draw, round(perf_counter()-START,2), len(errors), flush=True)
    return rss(), errors


def verification_cases(root, split):
    if split == 'regression':
        return cases('validation')
    assert split == 'new'
    import csv
    import hashlib
    seed = 20270201 if root.name=='2027-01-01_early_new' else 20270131
    with (root/'contours/manifest.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==len({r['sha256'] for r in rows})==160
    prior = set()
    for name in ('fresh_dev','fresh_smoke_checked','fresh_validation','repair_new'):
        prior.update(r['sha256'] for r in read(ROOT/('2027-01-01_'+name)/'cases.json'))
    if seed==20270201:
        prior.update(r['sha256'] for r in read(folder('locked','new')/'cases.json'))
    for i,row in enumerate(rows):
        src = root/'contours'/row['geometry_file']
        assert row['split']=='validation' and int(row['seed'])==seed and int(row['index'])==i
        assert digest(src)==row['sha256'] and row['sha256'] not in prior
        rng = np.random.default_rng([seed,3,i])
        row.update(case_id=hashlib.sha256(('fresh:'+row['sha256']).encode()).hexdigest()[:16],
                   source=str(src),radius=rng.uniform(.055,.075),offset=rng.uniform(.022,.038),
                   theta=rng.uniform(0,2*np.pi),rotation=rng.uniform(0,2*np.pi))
    return rows


def run(batch, split, methods):
    root = folder(batch, split)
    root.mkdir(parents=True,exist_ok=True)
    state = root/'state.json'
    state.touch(exist_ok=False)
    if batch in ('locked','early'):
        rows = verification_cases(root, split)
    else:
        assert split in ('dev','smoke')
        rows = cases(split)
    draws = 1 if split == 'smoke' else 2
    if batch=='before':
        assert split=='dev'
        for i,row in enumerate(rows):
            rng = np.random.default_rng([20270129,2,i])
            row.update(radius=rng.uniform(.055,.075),offset=rng.uniform(.022,.038),
                       theta=rng.uniform(0,2*np.pi),rotation=rng.uniform(0,2*np.pi))
    write(root/'cases.json',rows)
    info = dict(status='running',started=N.utc(),pid=os.getpid(),methods=methods,limit=LIMIT,draws=draws,
                revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),numpy=np.__version__,
                hashes={str(p):digest(p) for p in [root/'cases.json',*[HERE/(n+'.py') for n in
                        ['choices','early_pair','repair','fresh','release','ring','decisions','menu']]]})
    write(state,info)
    try:
        M.W.one_thread()
        for j in range(1,6):
            assert model(DEFAULT[:j]) is L.stage_model(j)
            for fine in (False,True):
                L.stage_model(j).fields(M.circle(),S.AnglePairs(FIRST),fine=fine,jacobian=True)
        random.Random(20270123).shuffle(rows)
        n = min(len(rows),16)
        info.update(setup_seconds=perf_counter()-START,workers=n)
        with get_context('fork').Pool(n) as pool:
            results = pool.map(worker,[(i,root,rows[i::n],methods,draws) for i in range(n)])
        assert len(list(root.glob('draw_*/*/block.json'))) == len(rows)*draws
        errors = [e for _,es in results for e in es]
        info.update(status='complete' if not errors else 'errors', errors=errors, peak_worker_kib=max(r for r,_ in results))
        if errors:
            print(errors[0])
    except BaseException as exc:
        info.update(status='failed',error=repr(exc))
        raise
    finally:
        info.update(wall_seconds=perf_counter()-START,ended=N.utc())
        write(state,info)


if __name__ == '__main__':
    extra = ['cache_five','cache_111','short_five','short_111'] if sys.argv[1]=='reuse' else []
    defaults = METHODS+extra
    if sys.argv[1]=='jump':
        defaults = ['five','light_five','direct_five','early_111','jump_111','stop_111','both_111']
    if sys.argv[1]=='separate':
        defaults = ['five','stop_five','directstop_five','independent_110'] + ['stop_'+m for m in METHODS[1:]]
    if sys.argv[1]=='before':
        defaults = ['directstop_five','stop_111'] + ['before_'+m for m in METHODS[1:]]
    run(sys.argv[1],sys.argv[2],sys.argv[3:] or defaults)
