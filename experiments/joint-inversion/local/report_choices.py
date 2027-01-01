"""Whole-contour comparisons and per-stage checks on completed joint experiments."""
import json
import sys
from pathlib import Path
import numpy as np


def read(f):
    return json.loads(f.read_text())


def table(header):
    print('\n| '+header+' |')
    print('|---|'+'---:|'*(header.count('|')))


def line(*items):
    print('| '+' | '.join(map(str,items))+' |')


def report(root, candidate):
    state = read(root/'state.json')
    assert state['status'] in ('errors','complete')
    methods, draws = state['methods'], state['draws']
    cases = read(root/'cases.json')
    n = len(cases)
    blocks, labels = [], []
    for case in cases:
        for d in range(draws):
            path = root/f'draw_{d}'/case['case_id']/'block.json'
            block = read(path)
            assert set(block['paths']) == set(methods)
            blocks.append(block)
            labels.append(f'[{case["family"]} {case["index"]}/{d}](../../../../{path})')
    ix = np.random.default_rng(20261231).integers(n,size=(5000,n))

    def ci(x):
        a = np.asarray(x).reshape(n,draws).mean(1)
        lo, hi = np.quantile(a[ix].mean(1), [.025,.975])
        return f'{a.mean():.5f} [{lo:.5f}, {hi:.5f}]'

    def quant(x):
        return ' / '.join(f'{q:.4f}' for q in np.quantile(x,[.5,.9]))

    print(f'# {n} shapes × {draws} draws · [State](../../../../{root}/state.json)')
    print(f'\nWall {state["wall_seconds"]:.2f} s including setup {state["setup_seconds"]:.2f} s. Peak worker {state["peak_worker_kib"]/1024:.0f} MiB. '
          'Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. '
          'Intervals resample paired shapes 5,000 times after averaging draws. Exploratory 95% intervals are unadjusted. Primary comparisons below use 97.5% when specified. '
          'A zero observed difference in failures cannot establish a rare event bound.')
    table('Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Factors / RHS | Deadline stops / late')
    loss, fail, times, paths = {}, {}, {}, {}
    for m in methods:
        runs = paths[m] = [b['paths'][m] for b in blocks]
        scores = [r['scores'] for r in runs]
        loss[m] = np.array([s['E'] for s in scores])
        fail[m] = np.array([s['failure'] for s in scores],int)
        times[m] = np.array([r['seconds'] for r in runs])
        good = [s for s in scores if s['status']=='ok']
        def avg(k):
            return np.mean([r[k] for r in runs])
        reveals = np.mean([sum(a['action']=='reveal' for a in r['actions']) for r in runs])
        line(m,f'{loss[m].mean():.5f}',quant(loss[m]),f'{fail[m].sum()} / {len(runs)-len(good)}',
             f'{np.mean([s["rel_q"] for s in good]):.4f}',f'{np.mean([s["boundary95_mm"] for s in good]):.2f}',
             f'{avg("pairs"):.2f} / {avg("reads"):.2f} / {reveals:.2f}',f'{times[m].mean():.4f}',quant(times[m]),
             f'{avg("fit_seconds"):.4f} / {avg("selection_seconds"):.4f}',f'{avg("factors"):.1f} / {avg("rhs"):.1f}',
             f'{sum(r["deadline_stop"] for r in runs)} / {sum(times[m]>state["limit"])}')
    print('\nCalls count separately requested sweeps. Simulation time is excluded. '
          'Gain and seconds saved are reference minus method. Failure change is method minus reference.')
    table('Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved')
    baseline = 'five' if 'five' in methods else 'directstop_five'
    for m,ref in [(m,baseline) for m in methods if m!=baseline]+[(candidate,m) for m in methods if m not in (baseline,candidate)]:
        line(ref,m,ci(loss[ref]-loss[m]),f'{1-loss[m].mean()/loss[ref].mean():.1%}',ci(fail[m]-fail[ref]),
             ci(times[ref]-times[m]),f'{1-times[m].mean()/times[ref].mean():.1%}')
    if all(format(i,'03b') in loss for i in range(8)):
        for f in ('0','1'):
            print('\nPosition × order gain at frequency switch '+f+' is '+ci(loss['10'+f]+loss['01'+f]-loss['00'+f]-loss['11'+f])+'.')
    print('\n## Work within stages\n\nCounts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. '
          'Rejected proposals include infeasible moves. Duplicate entry time is per case. '
          'Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. '
          'This is a retrospective comparison only. Decisions are timed separately from the fit.')
    table('Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value')
    for m,runs in paths.items():
        stages = [s for r in runs for s in r['stages']]
        trials = [t for s in stages for t in s.get('trace',[])]
        accepted = [t for t in trials if 'q' in t]
        change = [r['stages'][-1]['penultimate_E']-r['scores']['E'] for r in runs if r['stages'] and 'penultimate_E' in r['stages'][-1] and r['answer'] and r['answer']['count']==5 and 'error' not in r]
        first = [next((a['at']+a['seconds'] for a in r['actions'] if a['action']!='reveal'),0.) for r in runs]
        residual = [r['answer']['loss']/(2*r['answer']['count']*r['answer']['links']) for r in runs if r['answer']]
        line(m,round(np.mean([r['warmup_seconds'] for r in runs])*1000,1),f'{len(accepted)} / {len(trials)}',
             sum(t['cost']>.999*t['before'] for t in accepted),f'{sum(bool(s.get("duplicate")) for s in stages)} / {sum(bool(s.get("reused")) for s in stages)}',
             *[round(sum(s.get(k,0) for s in stages)*1000/len(runs),2) for k in ('duplicate_seconds','fine_seconds')],
             f'{np.mean(change):+.5f} / {len(change)}' if change else '—',round(np.mean(first)*1000,1) if any(first) else '—',round(np.median(residual),3))
    table('Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials')
    for m in dict.fromkeys([baseline,candidate]):
        for j in range(1,6):
            stages = [s for r in paths[m] for s in r['stages'] if s['count']==j and 'trace' in s]
            if not stages:
                continue
            trials = [t for s in stages for t in s['trace']]
            accepted = [t for t in trials if 'q' in t]
            last = [next((i for i,t in enumerate(s['trace'][::-1]) if 'q' in t),len(s['trace'])) for s in stages]
            tail = [s['trace'][-1-i] for i,s in zip(last,stages) if i<len(s['trace'])]
            line(m,j,f'{len(accepted)} / {len(trials)}',sum(t['cost']>.999*t['before'] for t in accepted),
                 sum(i==len(s['trace']) and i>0 for i,s in zip(last,stages)),round(np.mean([s['seconds'] for s in stages])*1000,2),
                 sum(t['cost']>.999*t['before'] for t in tail),sum(last))
    print('\n## Actual choices\n\nCounts include only executed stages. Changes are relative to the five-pair nominal schedule. '
          'First choice above means elapsed time through the first adaptive decision, excluding acquisition.')
    table('Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap °')
    for m,runs in paths.items():
        line(m,sum(len(r['links'])==5 and r['links'][4]!=[288.,48.] for r in runs),
             sum(r['frequencies']!=list(range(400000000,1200000001,200000000)) and len(r['links'])==5 for r in runs),
             sum(any(s.get('free',0)>[6,12,16,22,28][s['count']-1] and 'trace' in s for s in r['stages']) for r in runs),
             sum(bool(r['answer'] and r['answer']['count']==5 and not r['answer']['partial']) for r in runs),
             round(np.mean([r['snr_db'] for r in runs]),2),round(min(a['gap'] for r in runs for a in r['actions'] if a['action']=='reveal'),2))
    print('\n## Failures and paired examples\n\nEach row shows the available stage losses, final residual per real value and relative material error. '
          'High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.')
    table('Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted')
    delta = loss[baseline]-loss[candidate]
    picks = {delta.argmin():'worst',np.abs(delta-np.median(delta)).argmin():'typical',delta.argmax():'win'}
    for i,label in enumerate(labels):
        for m in methods:
            if not fail[m][i] and not (i in picks and m in (baseline,candidate)):
                continue
            r = paths[m][i]
            a = r['answer']
            tr = [t for s in r['stages'] for t in s.get('trace',[])]
            line(label,m,('failed ' if fail[m][i] else '')+picks.get(i,''),' → '.join(f'{c["E"]:.3f}' for c in r['checkpoints']),
                 f'{a["loss"]/(2*a["count"]*a["links"]):.2f}' if a else '—',round(r['scores'].get('rel_q',-1),4),
                 f'{sum("q" in t for t in tr)} / {len(tr)}',round(r['seconds'],4),r.get('interrupted_phase','—'))
    print('\n## Shape families')
    table('Family | Method | Mean loss | Fail | Median s | p90 s')
    for family in sorted({c['family'] for c in cases}):
        mask = np.repeat([c['family']==family for c in cases],draws)
        for m in dict.fromkeys([baseline,candidate]):
            line(family,m,round(loss[m][mask].mean(),5),fail[m][mask].sum(),*np.round(np.quantile(times[m][mask],[.5,.9]),4))

    if 'cache_five' in methods and 'cache_111' in methods and '111' in methods:
        print('\n## Matched reuse\n\nExclude pairs interrupted by the clock from exact path checks only. '
              'The primary tables above include every return.')
        table('Base | Uninterrupted pairs | Exactly equal accepted paths | Mean factors saved | Mean s saved [95%], all pairs')
        for m in ('five','111'):
            other = 'cache_'+m
            pairs = [(a,b) for a,b in zip(paths[m],paths[other]) if not (a['deadline_stop'] or b['deadline_stop'] or 'error' in a or 'error' in b)]
            def trajectory(r):
                return [r['warmup']['q'], r['links'], r['frequencies'], [t['q'] for s in r['stages'] for t in s.get('trace',[]) if 'q' in t]]
            line(m,len(pairs),sum(trajectory(a)==trajectory(b) for a,b in pairs),
                 round(np.mean([a['factors']-b['factors'] for a,b in pairs]),2),ci(times[m]-times[other]))
    print('\n## Decision execution\n\nCounts of returned decisions, consumed choices and duplicate exposures. '
          'A position or frequency choice is consumed when its data enter the next fit. An order choice is consumed on stage entry.')
    table('Method | Decided | Consumed | Duplicate exposures | Invalid final polygons | Reused probes')
    for m,runs in paths.items():
        decided = used = dup = invalid = probes = 0
        for r in runs:
            seen = set()
            for a in r['actions']:
                if a['action']=='reveal':
                    for f in a['frequencies']:
                        k = tuple(a['pair']),f
                        dup += int(k in seen)
                        seen.add(k)
                    continue
                action = a['action']
                j = int(action[-1]) if action.startswith('order') else 3
                if action=='position' and a['checkpoint']==-1:
                    j = 1
                if not any(k in a for k in ('pair','free','frequencies')):
                    continue
                decided += 1
                for s in r['stages']:
                    if s['count']!=j or 'entry_loss' not in s:
                        continue
                    if action.startswith('order'):
                        assert a['free']==s['free']
                    elif action=='frequency':
                        assert a['frequencies']==r['frequencies'] and list(a['frequencies'][:j])==s['frequencies']
                    else:
                        assert np.max(np.abs(np.array(a['pair'])-r['links'][-1]))<1.e-6
                    used += 1
            invalid += int(bool(r['checkpoints']) and not r['checkpoints'][-1]['valid'])
            probes += sum(s.get('probe_hit',False) for s in r['stages'])
            if len(r['links'])==5 and r['reads']==25:
                assert all((tuple(l),f) in seen for l in r['links'] for f in r['frequencies'])
            assert len(seen)==r['reads']<=25 and r['pairs']<=5
        line(m,decided,used,dup,invalid,probes)
    print('\n## Matched variants\n\nWarm state drift is the maximum absolute difference in each coordinate group over all cases. '
          'Gains are paired means. Positive is better. New failures count previously passing cases.')
    table('Reference | Method | Loss gain [95%] | New fails | Saved s [95%] | Warm centre or radius mm | Warm log material | Changed links / ladder')
    for ref,m in [('early_111','jump_111'),('early_111','stop_111'),('jump_111','both_111'),('stop_111','both_111'),('cache_five','light_five'),('cache_111','light_111'),('detail_111','early_111'),
                  ('cache_111','detail_111'),('light_111','early_111'),('light_five',candidate),('cache_111',candidate)]:
        if ref not in methods or m not in methods or ref==m:
            continue
        pairs = list(zip(paths[ref],paths[m]))
        diff = np.abs([np.subtract(a['warmup']['q'],b['warmup']['q']) for a,b in pairs if 'warmup' in a and 'warmup' in b])
        if len(diff):
            line(ref,m,ci(loss[ref]-loss[m]),sum(fail[m]>fail[ref]),ci(times[ref]-times[m]),
                 f'{diff[:,:3].max()*1000:.5g}',f'{diff[:,-1].max():.5g}',
                 f'{sum(a["links"]!=b["links"] for a,b in pairs)} / {sum(a["frequencies"]!=b["frequencies"] for a,b in pairs)}')
    if 'early_111' in methods and 'stop_111' in methods:
        table('Method | Plateau stops | Final trials | Final ms | Tiny accepts | Time saved s [95%] vs matched no stop')
        for m, ref in [('stop_111','early_111'),('both_111','jump_111')]:
            if m not in methods or ref not in methods:
                continue
            stages = [s for r in paths[m] for s in r['stages'] if s['count']==5 and 'trace' in s]
            trials = [t for s in stages for t in s['trace']]
            line(m,sum(s.get('plateau',False) for s in stages),len(trials),round(np.mean([s['seconds'] for s in stages])*1000,2),
                 sum('q' in t and t['cost']>.999*t['before'] for t in trials),ci(times[ref]-times[m]))
    if all('stop_'+format(i,'03b') in methods for i in range(8)):
        print('\n## Did the switches affect one another?\n\nCompare the paired cases with the same frequency switch. '
              'Release is compared at stage three, the first fit using the extra pair. '
              'A changed decision does not establish an accuracy gain.')
        table('Frequency switch | Position × order gain [95%] | Earlier order changed last pair | Earlier order changed ladder | Position changed stage three release | Position changed stage four release')
        for f in ('0','1'):
            m00,m10,m01,m11 = ['stop_'+k+f for k in ('00','10','01','11')]
            def changed(left,right,fn):
                return sum(fn(a)!=fn(b) for a,b in zip(paths[left],paths[right]) if len(a['stages'])>=4 and len(b['stages'])>=4)
            line(f,ci(loss[m10]+loss[m01]-loss[m00]-loss[m11]),
                 changed(m10,m11,lambda r:r['links'][-1]),changed(m10,m11,lambda r:r['frequencies']),
                 *[changed(m01,m11,lambda r:r['stages'][j].get('free')) for j in (2,3)])
    if 'independent_110' in methods:
        print('\n## Paired comparisons with the full joint fit\n\nLoss intervals here use 97.5% for two primary rivals. '
              'Other contrasts are descriptive. Planning N uses the observed paired SD and 5% of the reference mean, rounded up to four shapes. '
              'New failures count independent shapes with any newly failed draw. The one-sided 95% exact upper bound for this event conservatively bounds excess failure rate.')
        from scipy.stats import beta
        table('Reference | Gain [97.5%] | SD | Planning N | Newly failing shapes | Upper bound | Fixed old failures / new failures in draws')
        for m in methods:
            if m==candidate:
                continue
            d = (loss[m]-loss[candidate]).reshape(n,draws).mean(1)
            sd = d.std(ddof=1)
            lo,hi = np.quantile(d[ix].mean(1),[.0125,.9875])
            diff = fail[candidate]-fail[m]
            k = int((diff.reshape(n,draws)>0).any(axis=1).sum())
            upper = beta.ppf(.95,k+1,n-k) if k<n else 1.
            line(m,f'{d.mean():.5f} [{lo:.5f}, {hi:.5f}]',f'{sd:.5f}',int(4*np.ceil((3.1*sd/(.05*loss[m].mean()))**2/4)),
                 k,f'{upper:.2%}',f'{(diff<0).sum()} / {(diff>0).sum()}')
    if 'before_111' in methods:
        print('\n## Early acquisition checks\n\nThe fifth pair precedes the fit. Feedback from fitted order to position is structurally absent. '
              'Check that the scored location enters the warm-up and that every completed fifth stage uses all 25 readings.')
        table('Method | Warm median loss | Stage one over .25 | Changed Tx/Rx | Distinct frequency lists | Stage five plateau stops | Mean final ms')
        for m in methods:
            runs = paths[m]
            for r in runs:
                if m.startswith('before_') and r['checkpoints']:
                    assert r['checkpoints'][0]['links']==5
                if r['answer'] and r['answer']['count']==5:
                    assert r['reads']==25
            last = [s for r in runs for s in r['stages'] if s['count']==5 and 'seconds' in s]
            line(m, round(np.median([r['warmup']['E'] for r in runs if 'warmup' in r]),4),
                 sum(not r['checkpoints'] or r['checkpoints'][0]['E']>=.25 for r in runs),
                 sum(len(r['links'])==5 and r['links'][-1]!=[288.,48.] for r in runs),
                 len({tuple(r['frequencies']) for r in runs}),sum(s.get('plateau',False) for s in last),
                 round(1000*np.mean([s['seconds'] for s in last]),2))
        if 'before_000' in methods:
            paired = [(a,b) for a,b in zip(paths['directstop_five'],paths['before_000']) if
                      not (a['deadline_stop'] or b['deadline_stop'] or 'error' in a or 'error' in b)]
            assert all(a['scores']==b['scores'] for a,b in paired)
            print(f'\nAll {len(paired)} uninterrupted all-off scores exactly matched direct fixed.')
            for f in ('0','1'):
                print('\nPosition × order interaction for frequency switch '+f+' is '+
                      ci(loss['before_10'+f]+loss['before_01'+f]-loss['before_00'+f]-loss['before_11'+f])+'.')
    print('\n## Paired shape loss\n\nAn asterisk marks a failure. Links include all trial traces and measured times.')
    table('Shape / draw | '+' | '.join(methods))
    for i,label in enumerate(labels):
        line(label,*[f'{loss[m][i]:.4f}'+(' ∗' if fail[m][i] else '') for m in methods])


if __name__ == '__main__':
    report(Path(sys.argv[1]),sys.argv[2])
