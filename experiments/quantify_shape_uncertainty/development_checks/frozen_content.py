"""Development seeds only: is a state that is stationary in its own 7 harmonics also stationary in more harmonics?"""
import gzip
import json, sys
from pathlib import Path
from experiments.fit_space_time_shapes.parallel import one_thread
one_thread()
import numpy as np
from shapely.geometry import Polygon
from experiments.tell_missed_from_ambiguous import label as L, line_scene as S
sys.path.insert(0, str(Path(__file__).parent))
import refit_timing as R

run = Path(sys.argv[1])
rows = [json.loads(l) for l in (gzip.open if sys.argv[2].endswith('.gz') else open)(sys.argv[2], 'rt')]
for case in [(1, 'many'), (0, 'middle'), (0, 'few')]:
    some = sorted((r for r in rows if (r['seed'], r['layout']) == case), key=lambda r: r['rounds'][-1]['misfit'])
    kept = L.prepare(L.case_folder(run, case), case)
    print('==', case)
    picks = [some[0], some[len(some)//2], some[-1]]
    polys = []
    for r in picks:
        state = S.State.from_record(r['state'])
        out = {}
        for modes in (3, 4, 5, 6):
            R.MODES = modes
            S_, res, J, space, update = R.linearise(state, kept['traces'], kept['data'], kept['eta'])
            g, H = J.T@res, J.T@J
            out[modes] = float(g@np.linalg.solve(H, g)) if np.linalg.matrix_rank(H) == H.shape[0] else float(g@np.linalg.pinv(H)@g)
        z = state.points(1024); polys.append(Polygon(np.column_stack((z.real, z.imag))))
        print('  start %3d: S %.3f area %.3f cm2 eps %.3f | predicted further drop with harmonics up to 3: %.2g, 4: %.3g, 5: %.3g, 6: %.3g'
              % (r['index'], S_, state.area*1e4, state.permittivity, out[3], out[4], out[5], out[6]))
    a, b = polys[0], polys[-1]
    print('  lowest and highest S of the case: symmetric difference %.3f%% of the area; Hausdorff distance %.3f mm; radius %.1f mm'
          % (100*a.symmetric_difference(b).area/a.area, 1e3*a.exterior.hausdorff_distance(b.exterior), 1e3*np.sqrt(a.area/np.pi)))
