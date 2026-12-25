"""Development seeds only: the family's J against central differences of F, and the blind direction of the 9-number family on FEW."""
import gzip, json, sys
from pathlib import Path
from experiments.fit_space_time_shapes.parallel import one_thread
one_thread()
import numpy as np
from experiments.tell_missed_from_ambiguous import label as L, line_fit as X
sys.path.insert(0, str(Path(__file__).parent))
import family_refit as F

run = Path(sys.argv[1])
rows = [json.loads(l) for l in (gzip.open if sys.argv[2].endswith('.gz') else open)(sys.argv[2], 'rt')]
for case, family in (((0, 'middle'), 'no_c2'), ((1, 'few'), 'no_c2'), ((0, 'middle'), 'band2'), ((0, 'few'), 'band2')):
    kept = L.prepare(L.case_folder(run, case), case)
    some = [r for r in rows if (r['seed'], r['layout']) == case and not r[family].get('problem')]
    q = np.array(min(some, key=lambda r: r[family]['S'])[family]['q'])
    context = X.physics(X.DEFAULT)
    value, r0, J, state = F.evaluate(q, family, kept['traces'], kept['data'], kept['eta'], context)
    print('==', case, family, 'S %.4f' % value, 'J', J.shape)
    for step in (1e-5, 1e-6):
        worst, columns = 0., []
        for k in range(len(q)):
            e = np.zeros(len(q)); e[k] = step
            up = F.evaluate(q+e, family, kept['traces'], kept['data'], kept['eta'], context, jacobian=False)
            down = F.evaluate(q-e, family, kept['traces'], kept['data'], kept['eta'], context, jacobian=False)
            if up is None or down is None:
                from experiments.tell_missed_from_ambiguous import line_scene as S
                print('   number %d, step %.0e: not an allowed state:' % (k, step), [S.state_problem(S.State(F.coefficients(q+sign*e, family), float(np.exp((q+sign*e)[-1])))) for sign in (1, -1)])
                continue
            each = np.linalg.norm((up[1]-down[1])/(2*step)-J[:, k])/np.linalg.norm(J[:, k])
            worst = max(worst, each)
            columns.append('%.1e' % each)
        print('   step %.0e: worst column, relative difference %.2e; each column (the last is log permittivity): %s' % (step, worst, ' '.join(columns)))
    d = np.linalg.norm(J, axis=0)
    u, s, vt = np.linalg.svd(J/d)
    from experiments.tell_missed_from_ambiguous import line_scene as S2
    tt = 2*np.pi*np.arange(4096)/4096; oo = np.arange(-2, 3); cc = F.coefficients(q, family)
    speed = np.abs(np.exp(1j*np.outer(tt, oo))@(1j*oo*cc)); zz = np.exp(1j*np.outer(tt, oo))@cc
    print('   the state itself:', S2.state_problem(state), '| smallest speed over mean speed %.3e | lowest point y %.4f m' % (speed.min()/speed.mean(), zz.imag.min()))
    print('   singular values of the scaled J:', ' '.join('%.1e' % x for x in s))
    if s[-1] < 1e-4:
        null = vt[-1]/d
        null /= np.abs(null).max()
        print('   blind direction (outline numbers x0 y0 r, c_-1, c_-2, c_2; then log permittivity):', np.round(null, 4).tolist())
        for size in (1e-4, 1e-3):
            moved = F.evaluate(q+size*null, family, kept['traces'], kept['data'], kept['eta'], context, jacobian=False)
            print('   a move of %.1f mm along it changes S by %s' % (1e3*size, None if moved is None else '%.2e' % (moved[0]-value)))
        coefficient = F.coefficients(q, family)
        t = 2*np.pi*np.arange(512)/512
        orders = np.arange(-2, 3)
        tangent = np.exp(1j*np.outer(t, orders))@(1j*orders*coefficient)
        normal = -1j*tangent/np.abs(tangent)
        move = np.exp(1j*np.outer(t, orders))@(F.directions(family)@null[:-1])
        print('   its normal move over its whole move (rms): %.2e' % (np.sqrt(np.mean((np.conj(normal)*move).real**2))/np.sqrt(np.mean(np.abs(move)**2))))
