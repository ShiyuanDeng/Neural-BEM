"""Read a complete timing run and emit tables without fitting."""
from pathlib import Path
import sys
import json
import numpy as np
read = lambda p:json.loads(p.read_text())
root = Path(sys.argv[1])
state,summary = read(root/'state.json'),read(root/'summary.json')
meta = read(Path('docs/iterations/test_joint_inversion/smoke.json'))
hard = ['c_shape','hook','cross','star']
cases = {r['shape']:read(root/r['case_id']/'block.json')['paths'] for r in meta}
methods = ['fixed','sequential','adaptive','chosen_replay','terminal_replay']
means = {k:v for p in summary.values() for k,v in p['methods'].items()}
def avg(method,field):
    return np.mean([p[method][field] for p in cases.values()])
def two(pair):
    return ' / '.join('%.4f'%x for x in pair)
print('## All eight shapes\n')
print('| Method | Mean loss | Median / p90 loss | Fail / invalid | Ratio error | Boundary p95 in radii | Seconds p50 / p90 | Mean factors / RHS |')
print('|---|---:|---:|---:|---:|---:|---:|---:|')
for k in methods:
    a=means[k]
    print('| %s | %.4f | %s | %d / %d | %.4f | %.4f | %s | %.1f / %.1f |'%(k,a['mean_E'],two(a['E_p50_p90']),a['n_failures'],a['n_invalid_or_missing_result'],a['valid_only_mean_rel_q'],a['valid_only_mean_boundary95'],two(a['seconds_p50_p90']),a['mean_factorizations'],a['mean_rhs']))
print('\n| Reference to candidate | Mean gain | 95% interval | Relative gain | Candidate / reference time | Extra failures |')
print('|---|---:|---:|---:|---:|---:|')
for p in summary.values():
    x,y=p['base'],p['candidate']
    g=p['differences']['gain_E']
    print('| %s to %s | %.4f | %s | %.1f%% | %.2f | %d |'%(x,y,g['mean'],two(g['interval']),p['relative_percent']['gain_E'],avg(y,'seconds')/avg(x,'seconds'),means[y]['n_failures']-means[x]['n_failures']))
print('\n## Individual results\n')
print('Loss is one minus IoU. The other area column gives symmetric difference divided by true area. Ratio error is relative. Time includes all online work.\n')
print('| Shape | Method | Loss | Area | Ratio error | Boundary p95 mm | Failure | Seconds |')
print('|---|---|---:|---:|---:|---:|---:|---:|')
for row in meta:
    name=row['shape']
    for method in methods:
        r=cases[name][method]
        s=r['scores']
        print('| [%s](../../../../%s/%s/block.json) | %s | %.4f | %.4f | %.4f | %.2f | %d | %.3f |'%(name,root,row['case_id'],method,s['E'],s.get('historical_area',np.nan),s.get('rel_q',np.nan),s.get('boundary95_mm',np.nan),s['failure'],r['seconds']))
print('\n## Four predeclared hard shapes\n')
print('| Method | Mean loss | Mean area | Ratio error | Failures | Mean seconds |')
print('|---|---:|---:|---:|---:|---:|')
for m in methods:
    v=[cases[k][m] for k in hard]
    sc=[np.mean([p['scores'].get(col,np.nan) for p in v]) for col in ('E','historical_area','rel_q','failure')]
    print('| %s | %.4f | %.4f | %.4f | %d | %.3f |'%(m,*sc[:3],4*sc[3],np.mean([p['seconds'] for p in v])))
print('\n## Clocks\n')
print('| Method | Mean fit s | Mean selection or replay s | Mean next choice s | Worst RSS MiB |')
print('|---|---:|---:|---:|---:|')
for m in methods:
    delays=[a['seconds'] for p in cases.values() for a in p[m]['actions'] if a['action']=='choose']
    print('| %s | %.4f | %.4f | %.4f | %.1f |'%(m,avg(m,'fit_seconds'),avg(m,'selection_seconds'),np.mean(delays) if delays else 0.,max(p[m]['peak_rss_kib'] for p in cases.values())/1024))
print('\nThe shared process peak is cumulative. The fixed clock is %.6f s. Batch wall time was %.2f s, including %.2f s of setup and %.3f s of warm-up.'%(state['reference_seconds'],state['wall_seconds'],state['setup_seconds'],state['warm_seconds']))
for name,p in cases.items():
    if 'jitter' in p:
        print('The fixed repeat on %s took %.4f s after %.4f s.'%(name,p['jitter']['seconds'],p['fixed']['seconds']))
