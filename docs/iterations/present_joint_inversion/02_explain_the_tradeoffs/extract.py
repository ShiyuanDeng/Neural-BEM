"""Evaluate stored Fourier coefficients for editable XY plots, without fitting."""
import sys
from pathlib import Path
import json
sys.path.insert(0, 'experiments/joint-inversion/local')
from ring import L, Simulator, DOC, ROOT, read
def coordinates(state):
    z=state.points(160)
    return [[round(1000*x.real,4),round(1000*x.imag,4)] for x in [*z,z[0]]]
result={}
for obj in read(DOC/'smoke.json'):
    if obj['shape'] not in ['star','hook','cross','c_shape']:continue
    item=result[obj['shape']]={'target':coordinates(Simulator(obj).truth)}
    for i in [2,3,4,5]:
        paths=read(ROOT/'2027-01-01_check_late_on_fresh_noise'/f'draw_{i}'/obj['case_id']/'block.json')['paths']
        for k,v in paths.items():
            import numpy as np
            item.setdefault(k,[]).append(dict(**v['scores'],xy=coordinates(L.stage_model(5).state(np.array(v['answer']['q']))),seconds=v['seconds'],reads=v['reads']))
print(json.dumps(result))
