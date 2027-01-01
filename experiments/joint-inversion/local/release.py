"""R03. Identical deadline checks on both release schedules and all controls."""
from time import perf_counter
START = perf_counter()
import argparse
from contextlib import contextmanager, nullcontext
import random
import subprocess
import traceback
import numpy as np
from ring import (A, Budget, DOC, FIRST, FREQ, L, M, N, ROOT, S, Simulator, Work, choose,
                  digest, key, polygon, read, rss, setup, timely, write)
from timing import HARD, HERE, evaluate, summarize, uniform

LIMIT = .9265184944088105
RESERVE = .05
FOLDERS = [ROOT/'2027-01-01_compare_link_and_mode_timing', ROOT/'2027-01-01_repeat_on_paired_noise']


class Deadline(Exception):
    pass


@contextmanager
def guard(model, check, retained):
    """Interrupt between field evaluations. Track the same acceptance test as checked_fit."""
    evaluate, step = model.evaluate, model.step
    last_cost = None

    def proposal(x, values, damping):
        nonlocal last_cost
        check()
        last_cost = values[1] if damping else None
        return step(x, values, damping)

    def observe(x, *args, fine=False):
        check()
        values = evaluate(x,*args,fine=fine)
        if last_cost is not None and not fine and values[1]<last_cost:
            retained.update(q=x.copy(),loss=values[0])
        return values

    def fields(*args, **kw):
        check()
        return original(*args, **kw)

    physics = model.model(28)
    original = physics.solve
    model.evaluate, model.step, physics.solve = observe, proposal, fields
    try:
        yield
    finally:
        model.evaluate, model.step, physics.solve = evaluate, step, original


def path(method, reveal, driver, out, *, cap=5, limit=LIMIT, bound_warmup=False):
    start = perf_counter()
    acquisition = 0.
    links, data, cp, actions = [], [], [], []
    work = Work()
    budget = Budget(cap,5*cap)
    all_fixed = method.startswith('fixed')
    adaptive = method=='adaptive'
    sites = FIRST if adaptive else uniform(cap)
    if method.startswith('fixed_quarter'):
        sites = [(a,a) for a in (0.,90.,180.,270.,45.)]
    joint = method in ('frozen','fixed_quarter_freq') or (len(method)==3 and method.isdigit() and method!='000')
    if joint:
        import decisions as policy
    pos, order, freq = (x=='1' for x in ('111' if method=='frozen' else '001' if method=='fixed_quarter_freq' else method if joint else '000'))
    selected = tuple(FREQ[:1] if freq else FREQ)
    bands = list(driver.BANDS)
    if order:
        driver.BANDS = bands
    out.update(checkpoints=cp, actions=actions, deadline_stop=False, links=links, fit_seconds=0., selection_seconds=0.)

    def clock():
        return perf_counter()-start-acquisition

    def check():
        if clock()>=limit-RESERVE:
            raise Deadline

    def decide(label, fn, *args):
        check()
        work.phase = label
        action = dict(action=label,checkpoint=len(cp)-1,at=clock())
        actions.append(action)
        tick = perf_counter()
        try:
            with work.instrument():
                action.update(fn(*args))
        finally:
            action.update(seconds=perf_counter()-tick,work=work.totals())
            out['selection_seconds'] += action['seconds']
        return action

    def outside(pair, subset=None):
        nonlocal acquisition
        tic = perf_counter()
        y = reveal(pair,subset or selected) if freq else reveal(pair)
        acquisition += perf_counter()-tic
        return y

    def acquire(pair):
        check()
        data.append(budget.request(pair,outside))
        links.append(tuple(np.array(key(pair))/1.e6))
        assert len(links)==len(budget.exposed)
        actions.append(dict(action='reveal',pair=links[-1],gap=A.C.gap(pair),at=clock(),
                            frequencies=selected,reads=sum(map(len,data)),remaining=cap-len(data)))

    def checkpoint(q,j,loss,**extra):
        valid = polygon(L.stage_model(5).state(q)).is_valid
        cp.append(dict(q=q,count=j,links=len(links),loss=loss,valid=valid,free=driver.BANDS[j-1],
                       work=work.totals(),returned=clock(),**extra))

    try:
        for pair in sites[:cap if all_fixed else 3]:
            acquire(pair)
        tic = perf_counter()
        work.phase = 'warmup'
        with work.instrument():
            if bound_warmup:
                from unittest.mock import patch
                from ring import a4_fields
                factor = a4_fields.lu_factor

                def timed_factor(*args, **kwargs):
                    check()
                    return factor(*args, **kwargs)

                try:
                    with patch.object(a4_fields,'lu_factor',timed_factor):
                        warm = M.warmup(M.initial(),S.AnglePairs(links),np.column_stack(data))
                finally:
                    out['warmup_seconds'] = perf_counter()-tic
            else:
                warm = M.warmup(M.initial(),S.AnglePairs(links),np.column_stack(data))
        q = warm['q']
        out.update(warmup=warm,warmup_seconds=perf_counter()-tic)
        j = 1
        while True:
            check()
            if j==2 and method.startswith('early') and len(links)==3:
                acquire(sites[3])
            if j==2 and freq:
                selected = decide('frequency',policy.select_frequencies,q,links)['frequencies']
                for i,pair in enumerate(links):
                    check()
                    rest = outside(pair,selected[1:])
                    data[i] = np.r_[data[i],rest]
                    actions.append(dict(action='reveal',pair=pair,at=clock(),frequencies=selected[1:],
                                        reads=sum(map(len,data)),remaining=cap-len(data)))
            if j>=3 and order:
                if len(links)==3:
                    bands[j-1] = decide(f'order_{j}',policy.select_order,selected[:j],q,links,
                                        bands[j-2],M.BANDS[j-1])['free']
                else:
                    bands[j-1] = M.BANDS[j-1]
            retained = {}
            work.phase = f'fit_{len(links)}_{j}'
            tic = perf_counter()
            try:
                scope = policy.stage_context(selected[:j]) if freq else nullcontext()
                with scope, work.instrument(), guard(L.stage_model(j),check,retained):
                    end = N.stage(driver,q,S.AnglePairs(links),np.column_stack(data)[:j])
            except Deadline:
                if retained:
                    checkpoint(retained['q'],j,retained['loss'],partial=True)
                raise
            q = np.array(end['q'])
            checkpoint(q,j,end['M'],partial=False,seconds=perf_counter()-tic,stop=end['stop'],
                       passes=end['passes'],fine=end['M_fine'],steps=end['steps'],trials=end['trials'])
            if j<5:
                j += 1
                continue
            if len(links)==cap:
                break
            if pos:
                state = cp[0]['q'] if method=='frozen' else q
                action = decide(f'position_{len(links)+1}',policy.select_position,selected,
                                state,links,sites[len(links)])
                acquire(action['pair'])
            elif adaptive:
                work.phase = f'choose_{len(links)+1}'
                tic = perf_counter()
                action = dict(action='choose',checkpoint=len(cp)-1,at=clock())
                actions.append(action)
                try:
                    with work.instrument(), guard(L.stage_model(j),check,{}):
                        action.update(choose(links,end))
                finally:
                    action.update(seconds=perf_counter()-tic,work=work.totals())
                    out['selection_seconds'] += action['seconds']
                acquire(action['pair'])
            else:
                acquire(sites[len(links)])
    except Deadline:
        out.update(deadline_stop=True,interrupted_phase=work.phase)
    except Exception:
        out.update(error=traceback.format_exc())
    finally:
        answer = timely(cp,limit)
        elapsed = clock()
        out.update(answer=answer,seconds=elapsed,fit_seconds=elapsed-out['selection_seconds'],
                   pairs=len(links),reads=sum(map(len,data)),frequencies=selected,acquisition_seconds=acquisition,
                   peak_rss_kib=rss(),work=work.breakdown(),**work.totals())
        if elapsed>limit:
            out.update(error=f'Online overrun {elapsed}')


def run(draw,resume):
    folder = FOLDERS[draw]
    state = folder/'state.json'
    methods = read(folder/'methods.json')
    cases = setup()
    hashes = {str(p):digest(p) for p in [HERE/'ring.py',HERE/'timing.py',HERE/'release.py',
                                      DOC/'smoke.json',folder/'cases.csv',folder/'methods.json']}
    if state.exists() and (not resume or read(state)['sha256']!=hashes or read(state)['status']=='complete'):
        raise FileExistsError(state)
    info = dict(status='running',started=N.utc(),draw=draw,sha256=hashes,limit=LIMIT,failures=[],
                revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),completed=[])
    hold = N.private(M)
    hold.BANDS = N.HOLD
    for j in range(1,6):
        for fine in (False,True):
            L.stage_model(j).fields(M.circle(),S.AnglePairs(FIRST),fine=fine,jacobian=True)
    info.update(setup_seconds=perf_counter()-START)
    rng = random.Random(2027010104)
    rng.shuffle(cases)
    rows = []
    for case in cases:
        ident = case['case_id']
        info.update(current=ident)
        write(state,info)
        dest = folder/ident/'block.json'
        order = rng.sample(methods,len(methods))
        if not dest.exists():
            sim = Simulator(case)
            if draw:
                sim.case += ':1'
            else:
                prior = read(ROOT/'2027-01-01_time_paired_fits'/ident/'block.json')
                for rec in prior['acquisitions']:
                    sim.cache[key(rec['pair'])] = {k:np.array([complex(a['real'],a['imag']) for a in v])
                                                   if k!='pair' else v for k,v in rec.items()}
            paths = {}
            for method in order:
                paths[method] = r = {}
                path(method,sim.reveal,hold if method.endswith('hold') else M,r)
            for r in paths.values():
                r['scores'] = evaluate(r,sim.truth)
                clean = np.column_stack([sim.cache[key(p)]['clean'] for p in r['links']])
                noise = np.column_stack([sim.cache[key(p)]['noise'] for p in r['links']])
                r['snr_db'] = 20*np.log10(np.linalg.norm(clean)/np.linalg.norm(noise))
                diff = np.abs(np.diff(r['links'],axis=0))
                r['tx_rx_travel_m'] = S.RING_RADIUS*np.deg2rad(np.minimum(diff,360-diff).sum(axis=0))
            write(dest,dict(case_id=ident,paths=paths,order=order,acquisitions=list(sim.cache.values())))
        paths = read(dest)['paths']
        for method,r in paths.items():
            if 'error' in r:
                info['failures'].append([ident,method,r['error']])
            rows.append(dict(case_id=ident,method=method,**r['scores'],
                             **{k:r[k] for k in ('pairs','reads','seconds','factors','rhs')}))
        info['completed'].append(ident)
        print(ident,round(perf_counter()-START,2),'errors',len(info['failures']),flush=True)
        write(state,info)
    comparisons = [('fixed',m) for m in methods if m!='fixed']+[('adaptive','early_hold'),('late','early_hold')]
    summary = summarize(folder,5,LIMIT,rows,comparisons)
    info.update(status='failed' if info['failures'] else 'complete',ended=N.utc(),
                wall_seconds=perf_counter()-START,peak_rss_kib=rss())
    write(state,info)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--draw',type=int,required=True,choices=(0,1))
    parser.add_argument('--resume',action='store_true')
    args = parser.parse_args()
    run(args.draw,args.resume)
