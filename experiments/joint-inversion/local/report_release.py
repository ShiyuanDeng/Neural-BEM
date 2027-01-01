"""Tables for the two predeclared draws. Print the full case table for each."""
import sys
import numpy as np
from release import FOLDERS, LIMIT, HARD, DOC, read

folder = FOLDERS[int(sys.argv[1])]
state = read(folder/'state.json')
assert state['status'] in ('complete','failed')
methods = read(folder/'methods.json')
objects = read(DOC/'smoke.json')
paths = {r['shape']:read(folder/r['case_id']/'block.json')['paths'] for r in objects}
rng = np.random.default_rng(20261231)
print('## Matched clock results\n')
print('One CPU thread. Time cap %.6f s, five links, 25 readings. Wall %.2f s. Peak process RSS %.1f MiB.'%(LIMIT,state['wall_seconds'],state['peak_rss_kib']/1024))
print('Execution errors or overruns',len(state['failures']))
for group, names in [('All eight',list(paths)), ('Hard four',list(HARD))]:
    print('\n### '+group+'\n')
    index = rng.integers(len(names),size=(5000,len(names)))
    loss = {m:np.array([paths[s][m]['scores']['E'] for s in names]) for m in methods}
    print('| Method | Mean loss | Gain vs fixed [95%] | Relative | Median / p90 loss | Fail / invalid | Ratio error | Boundary p95 in radii | Mean pairs / reads | Median / p90 s | Mean factors / RHS | Stops |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for m in methods:
        p = [paths[s][m] for s in names]
        v = loss[m]
        delta = loss['fixed']-v
        avg = lambda k:np.mean([r[k] for r in p])
        valid = [r['scores'] for r in p if r['scores']['status']=='ok']
        ms = lambda k:np.mean([x[k] for x in valid]) if valid else np.nan
        print('| %s | %.4f | %.4f [%.4f, %.4f] | %.1f%% | %.4f / %.4f | %d / %d | %.4f | %.4f | %.2f / %.2f | %.3f / %.3f | %.1f / %.1f | %d |'%(m,v.mean(),delta.mean(),*np.quantile(delta[index].mean(1),[.025,.975]),100*delta.mean()/loss['fixed'].mean(),*np.quantile(v,[.5,.9]),sum(r['scores']['failure'] for r in p),len(p)-len(valid),ms('rel_q'),ms('boundary95'),avg('pairs'),avg('reads'),*np.quantile([r['seconds'] for r in p],[.5,.9]),avg('factors'),avg('rhs'),sum(r['deadline_stop'] for r in p)))
    contrast = loss['late_hold']-loss['early_hold']-loss['late']+loss['early']
    print('\nEarly gain with hold minus early gain without hold %.4f [%.4f, %.4f].'%(contrast.mean(),*np.quantile(contrast[index].mean(1),[.025,.975])))
print('\n## Each object\n')
print('Area is symmetric difference divided by true area. Loss is one minus IoU. Time includes selection. The residual is the checkpoint loss in squared noise units.\n')
print('| Object | Method | Loss | Area | Ratio error | Boundary p95 mm | Failure | Seconds | Choice s | Pairs | Residual |')
print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for obj in objects:
    shape = obj['shape']
    for m in methods:
        r = paths[shape][m]
        s = r['scores']
        link = '../../../../'+str(folder/obj['case_id']/'block.json')
        print('| [%s](%s) | %s | %.4f | %.4f | %.4f | %.2f | %d | %.4f | %.4f | %d | %.3f |'%(shape,link,m,s['E'],s.get('historical_area',np.nan),s.get('rel_q',np.nan),s.get('boundary95_mm',np.nan),s['failure'],r['seconds'],r['selection_seconds'],r['pairs'],(r['answer'] or {}).get('loss',np.nan)))
