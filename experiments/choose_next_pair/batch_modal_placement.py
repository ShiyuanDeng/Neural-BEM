"""Activity 28 only. Keep all frequency and material matrices on one GPU per linearisation."""
import numpy as np
import torch

from bem_inverse import b7_data_jacobian as B7, checks, modal_cuda as C
from bem_inverse.a3_waves import point_kernels
from . import continuous_data as D, modal_fit as MF, scene as S, table as T


def assemble(geometry, coefficients, cutoff):
    """modal_cuda.muller_matrix with a leading batch axis and no host matrix copy."""
    n = len(coefficients)
    width = max(c.shape[1] for c in coefficients)
    padded = np.zeros((n, 6, width), complex)
    for row, c in zip(padded, coefficients):
        row[:, :c.shape[1]] = c
    combined = geometry.radial.combine(padded.reshape(-1, width))
    p, q, dp, dq, hp, hq = combined.unflatten(0, (n, 6)).unbind(1)
    q, dq, hq = torch.stack((q, dq, hq))+geometry.log_multiplier(torch.stack((p, dp, hp)))
    k_log, k_smooth = -2*geometry.source_dot(torch.stack((dp, dq)))
    t_log, t_smooth = geometry.normal_dot(torch.stack((hp, hq)))
    modes, a, b, mask, symbol, sm, sn, pm, pn, eye = C.assembly_indices(geometry.band, cutoff, str(p.device))
    log = torch.stack((p, k_log, t_log))
    smooth = torch.stack((q, k_smooth, t_smooth))
    diagonals = torch.where(mask, log[..., a, b], 0)
    product = C._convolve(diagonals, symbol[None, :], 1)
    v, k, t = 2*np.pi*(smooth[..., sm, sn]+product[..., pm, pn])
    t = t-(modes[:, None]*modes[None, :])*v
    kp = k.flip((-2, -1)).transpose(-2, -1)
    return torch.cat((torch.cat((eye-k, v), -1), torch.cat((-t, eye+kp), -1)), -2)


def waves(geometry, antennas, ks, cutoff):
    """A3 is independent of interior contrast. Evaluate once per frequency on the CPU."""
    test = geometry.band+np.arange(-cutoff, cutoff+1)
    rhs, receiver = [], []
    for k in ks:
        s, r = point_kernels(geometry, k, (antennas.sources, antennas.receivers))
        rhs.append(np.hstack((np.vstack([z[test] for z in s[:2]])*antennas.strength,
                              np.vstack([z[test] for z in r[:2]]))))
        receiver.append(2*np.pi*np.vstack((r[1][test[::-1]], -r[0][test[::-1]])))
    return (torch.as_tensor(np.stack(block), device='cuda') for block in (rhs, receiver))


def fields(q, pairs, fine=False, jacobian=False, *, count=5, space=None, physics=None):
    """Current and shifted contrasts together. A4, reciprocal solves and B7 use complex128."""
    if space is None:
        from types import SimpleNamespace
        space = SimpleNamespace(curve=MF.curve(q), derivatives=MF.basis()/S.LENGTH)
    cutoff = MF.CUTOFFS[fine]
    if physics is None:
        physics = D.context(cutoff)
    assert physics.execution.device == 'cuda' and physics.settings.trace_cutoff == cutoff
    curve = space.curve
    window = physics.settings.coefficient_workspace
    checks.require_geometry_workspace(window, cutoff, curve.band)
    geometry = MF.modal_muller.prepare_geometry(curve, window, 'cuda', context=physics)
    ks = np.asarray([S.wavenumber(f)*S.LENGTH for f in S.FREQUENCIES_HZ[:count]])
    contrasts = np.exp(q[-1])/S.BACKGROUND_PERMITTIVITY*np.exp(np.array([0., T.LOG_STEP, -T.LOG_STEP] if jacobian else [0.]))
    strengths = []
    coefficients = []
    for k in ks:
        for eta in contrasts:
            checks.require_material_frequency(k, eta)
            ki = k*np.sqrt(eta)
            coefficients.append(C.radial_coefficients(k, ki, geometry.radial_upper)[0])
        strengths.append(2*np.pi*((k*np.sqrt(contrasts[0]))**2-k**2))
    matrix = assemble(geometry, coefficients, cutoff).unflatten(0, (count, len(contrasts)))
    factors, pivots, status = torch.linalg.lu_factor_ex(matrix)
    rhs, receiver = waves(geometry, D.acquisition(pairs), ks, cutoff)
    traces = torch.linalg.lu_solve(factors, pivots, rhs[:, None].expand(-1, len(contrasts), -1, -1))
    forward, reciprocal = traces.chunk(2, dim=-1)
    prediction = (receiver[:, None]*forward).sum(dim=2)
    if jacobian:
        rows = 2*cutoff+1
        weights = B7.normal_velocity_weights(curve.coefficients, space.derivatives)
        # Linear convolution of the two Dirichlet traces, just as in B7.hadamard.
        n = C.next_fast_len(2*rows-1)
        left, right = (torch.fft.fft(x[:, 0, :rows], n=n, dim=1) for x in (forward, reciprocal))
        moments = torch.fft.ifft(left*right, dim=1)
        w = len(weights)//2
        central = moments[:, 2*cutoff-w:2*cutoff+w+1].flip(1)
        shape = central.transpose(1, 2) @ torch.as_tensor(weights, device='cuda')
        shape *= torch.as_tensor(strengths, dtype=torch.float64, device='cuda')[:, None, None]
        material = (prediction[:, 1]-prediction[:, 2])/(2*T.LOG_STEP)
        jac = torch.cat((shape, material[..., None]), -1).cpu().numpy()
        checks.require_finite_data_jacobian(jac)
    if status.any().item():
        raise np.linalg.LinAlgError('Batched modal factorisation failed.')
    values = prediction[:, 0].cpu().numpy()
    checks.require_finite_prediction(values)
    return values, jac if jacobian else None
