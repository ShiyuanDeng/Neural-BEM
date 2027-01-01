"""Audit saved data, paired regression outcomes and shape failures after fitting."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys
import subprocess

import numpy as np


def read(path):
    return json.loads(path.read_text())


def key(pair):
    return tuple(int(round(v*1e6))%360000000 for v in pair)


def check(split):
    assert split in ('new','regression','early','before')
    candidate = 'before_111' if split in ('early','before') else 'stop_111'
    base = Path('results/joint_inversion')
    suffix = {'early':'early_new','before':'before_dev'}.get(split,'locked_'+split)
    root = base/('2027-01-01_'+suffix)
    state = read(root/'state.json')
    assert state['status'] in ('complete','errors')
    for path, sha in state['hashes'].items():
        path = Path(path)
        if path.is_absolute():
            path = Path('experiments/joint-inversion/local')/path.name
        if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
            old = subprocess.check_output(['git','show',state['revision']+':'+str(path)])
            assert hashlib.sha256(old).hexdigest()==sha
    cases = read(root/'cases.json')
    assert len(cases)==(160 if split in ('new','early') else 32)
    refinement, blocks, shared, calls, labels = [], [], 0, 0, []
    outcomes = Counter()
    for case in cases:
        ident = case['case_id']
        refinement.append(read(root/'checks'/(ident+'.json'))['refinement_sd'])
        clean = {}
        for draw in (0,1):
            suffix = Path(f'draw_{draw}')/ident/'block.json'
            b = read(root/suffix)
            assert b['draw']==draw and b['case_id']==ident and set(b['order'])==set(state['methods'])
            blocks.append(b)
            labels.append(f'[{case["family"]} {case["index"]}/{draw}](../../../../{root/suffix})')
            observed = set()
            for sample in b['acquisitions']:
                pair = key(sample['pair'])
                for f,y,eps,total in zip(sample['frequencies'],sample['clean'],sample['noise'],sample['data'],strict=True):
                    seed = repr((2027010102,ident+(':pose29' if split=='before' else '')+(':1' if draw else ''),pair,int(f),0)).encode()
                    g = np.random.default_rng(int.from_bytes(hashlib.sha256(seed).digest(),'big'))
                    a,c = g.normal(size=2)
                    assert complex(**eps)==4.445e-4*complex(a,c)
                    assert complex(**y)+complex(**eps)==complex(**total)
                    assert abs(clean.setdefault((pair,f),complex(**y))-complex(**y))<1.e-10
                    observed.add((pair,f))
            for m,r in b['paths'].items():
                exposed = [(key(a['pair']),f) for a in r['actions'] if a['action']=='reveal' for f in a['frequencies']]
                assert len(exposed)==len(set(exposed))==r['reads']<=25 and set(exposed)<=observed
                assert len({p for p,_ in exposed})==r['pairs']<=5
                assert r['seconds']<=state['limit'] or r['scores']['E']==1
                assert r['answer']==next((c for c in reversed(r['checkpoints']) if c['valid'] and c['returned']<=state['limit']),None)
                for label,kind in [('factors','factor'),('rhs','rhs')]:
                    assert sum(w['count'] for w in r['work'] if w['kind'].endswith(kind))==r[label]
                assert any(w['kind']=='modal_factor' for w in r['work']) or 'warmup' not in r
                calls += sum(a['action']=='reveal' for a in r['actions'])
            if split=='regression':
                for cohort,m in [('fresh_validation','adaptive'),('repair_validation','five')]:
                    old = read(base/('2027-01-01_'+cohort)/suffix)
                    for a in old['acquisitions']:
                        for f,y in zip(a['frequencies'],a['clean']):
                            k = key(a['pair']),f
                            if k in clean:
                                assert abs(clean[k]-complex(**y))<1.e-10
                                shared += 1
                    failed = old['paths'][m]['scores']['failure']
                    for method,r in b['paths'].items():
                        outcomes[cohort,method,failed,r['scores']['failure']] += 1
    assert max(refinement)<.1
    print(f'# {split.capitalize()} data checks and failure paths')
    print(f'\n{len(blocks)} paired cases. Maximum 96 to 128 refinement change {max(refinement):.6g} noise standard deviations. '
          f'Checked every keyed noise draw, sum, returned checkpoint, work total and exposure cap. {calls} requested sweeps across arms. '
          f'Simulation {sum(b["simulation_seconds"] for b in blocks):.2f} s and scoring {sum(b["scoring_seconds"] for b in blocks):.2f} s summed across workers. '
          'Neither is physical acquisition time.')
    if split=='regression':
        print(f'\n{shared} shared clean entries checked against saved runs, counting cached menu entries and both comparisons.')
        print('\n| Prior reference | Current | Kept success | Recovered | Still failed | Newly failed |\n|---|---|---:|---:|---:|---:|')
        for cohort in ('fresh_validation','repair_validation'):
            for m in state['methods']:
                values = [str(outcomes[cohort,m,a,b]) for a,b in [(0,0),(1,0),(1,1),(0,1)]]
                print('| '+' | '.join([cohort,m]+values)+' |')
    joint = [b['paths'][candidate] for b in blocks]
    bad = [r for r in joint if r['scores']['failure']]
    print(f'\n{len(bad)} failed draws on {sum(any(x["scores"]["failure"] for x in joint[i:i+2]) for i in range(0,len(joint),2))} independent shapes. '
          f'{sum(r["scores"].get("rel_q",0)>.2 for r in bad)} failures exceeded the material threshold. '
          f'{sum(r["deadline_stop"] for r in bad)} reached the clock allowance. '
          f'{sum(bool(r["checkpoints"]) and r["checkpoints"][0]["E"]>=.25 for r in bad)} failed draws had at least .25 loss by the first checkpoint.')
    print('\n## Every joint failure\n\nStage loss is measured after each completed or retained fit. Invalid polygons score one in this sequence. '
          'A valid earlier checkpoint may still be returned. The first drift flag marks an increase of .03 or more from warm-up or the previous valid stage. '
          'These are symptoms, not proofs of a unique cause.')
    print('\n| Case | Loss by stage | Return | Material | Diagnostic | Final accepted / tried | Final ms | Total ms |\n|---|---|---:|---:|---|---:|---:|---:|')
    for label,b in zip(labels,blocks):
        r = b['paths'][candidate]
        s = r['scores']
        if not s['failure']:
            continue
        cp = r['checkpoints']
        symptoms = []
        if r.get('error'):
            symptoms.append('execution error')
        if r['deadline_stop']:
            symptoms.append('clock at '+r['interrupted_phase'])
        if cp and not cp[-1]['valid']:
            symptoms.append('invalid endpoint, used fallback')
        if s.get('rel_q',0)>.2:
            symptoms.append('material >20%')
        last = r.get('warmup',{}).get('E',1)
        for c in cp:
            if not c['valid']:
                continue
            if c['E']-last >= .03:
                symptoms.append(f'drift at {c["count"]}')
                break
            last = c['E']
        if cp and min(c['E'] for c in cp)>=.25:
            symptoms.append('never cleared .25')
        if r['answer']:
            c = r['answer']
            symptoms.append(f'residual {c["loss"]/(2*c["count"]*c["links"]):.2f} per value')
        stage = r['stages'][-1] if r['stages'] else {}
        trials = stage.get('trace',[])
        print('| '+' | '.join([label,' → '.join(f'{c["E"]:.3f}' for c in cp),f'{s["E"]:.4f}',
              str(round(s['rel_q'],4)) if 'rel_q' in s else '—',', '.join(symptoms),
              f'{sum("q" in t for t in trials)} / {len(trials)}',str(round(1000*stage.get('seconds',0),1)),str(round(1000*r['seconds'],1))])+' |')


if __name__ == '__main__':
    check(sys.argv[1])
