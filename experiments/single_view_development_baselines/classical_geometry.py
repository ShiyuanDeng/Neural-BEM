"""Native SingleTX volume operator, reconstructed from a neutral observation's geometry."""
from pathlib import Path
import sys

import numpy as np
from scipy.fft import fft2, ifft2
from scipy.sparse.linalg import LinearOperator, gmres

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "2D-MOM-ESI/src"))
from mom_esi import solver as mom


class NativeOperator:
    def __init__(self, obs, sources=None):
        self.x, self.y = np.meshgrid(obs["grid_x_m"], obs["grid_y_m"])
        self.elements = self.x.shape
        self.n = len(self.x)
        step = (self.x[0, -1] - self.x[0, 0]) / (self.n - 1)
        k = float(obs["wavenumber_per_m"])
        strength = complex(obs["incident_strength"])
        assert np.isclose(strength, 1j * k * mom.ETA_0)
        self.phi = mom._phi_kernel(self.n, k, step)
        self.scale = -1j * (2*np.pi*float(obs["frequency_hz"])) * mom.EPSILON_0 * step**2
        # Top-left of a 2n-square period contains nonnegative offsets.
        padded = np.zeros((2*self.n, 2*self.n), dtype=complex)
        indices = np.arange(1-self.n, self.n) % (2*self.n)
        padded[np.ix_(indices, indices)] = self.phi * self.scale
        self.spectrum = fft2(padded)
        sources = obs["sources_m"] if sources is None else sources
        self.uinc = mom._green(sources, self.x.ravel(), self.y.ravel(), k).T.copy()
        self.GS = self.scale * mom._green(obs["receivers_m"], self.x.ravel(), self.y.ravel(), k)
        self.iterations = []

    def domain(self, current):
        image = np.asarray(current).reshape(self.elements)
        field = ifft2(self.spectrum * fft2(image, s=self.spectrum.shape))
        return field[:self.n, :self.n].ravel()

    def predict(self, contrast):
        chi = np.asarray(contrast, dtype=float).ravel()
        system = LinearOperator((chi.size, chi.size), dtype=complex,
                                matvec=lambda field: field - self.domain(chi*field))
        total = np.empty_like(self.uinc)
        for tx, inc in enumerate(self.uinc.T):
            residuals = []
            total[:, tx], info = gmres(system, inc, rtol=1e-9, atol=0, restart=40, maxiter=10,
                                       callback=residuals.append, callback_type="pr_norm")
            self.iterations.append(len(residuals))
            if info or not np.all(np.isfinite(total[:, tx])):
                raise RuntimeError(f"Forward GMRES failed for source {tx} with info={info}")
        return total, self.GS @ (chi[:, None] * total)


def verify_and_export(obs, asset):
    """Portable compact unscaled operators in archive cell order. Check orientation independently."""
    op = NativeOperator(obs)
    # Native vector index = x column * 64 + y row. Increasing row points down.
    inc = op.uinc[:, 0].reshape(op.elements).T.ravel().copy()
    with asset.open("xb") as out:
        np.savez_compressed(out, phi_offset=op.phi, E_inc_tx0=inc)
    eps = np.ones(op.elements)
    eps[(op.x-0.33)**2 + (op.y+0.21)**2 < 0.17**2] = 1.37
    eps[(op.x+0.48)**2 + (op.y-0.41)**2 < 0.12**2] = 1.21
    dense = mom.simulate(eps, x_grid=op.x, y_grid=op.y, tx_xy=obs["sources_m"],
                         rx_xy=obs["receivers_m"], frequency_ghz=float(obs["frequency_hz"])/1e9)
    total, field = op.predict(eps-1)
    def relative(a, b):
        return float(np.linalg.norm(a-b)/np.linalg.norm(b))
    errors = {"TX0_incident": relative(inc, dense.E_inc[:, 0]),
              "TX0_total": relative(total[:, 0].reshape(op.elements).T.ravel(), dense.E_total[:, 0]),
              "TX0_scattered": relative(field, dense.E_scattered)}
    if max(errors.values()) > 1e-5:
        raise ValueError(f"Synthetic off-centre direct-forward check failed: {errors}")
    def parts(z):
        return [float(z.real), float(z.imag)]
    return dict(formula="For i=64*ix+iy, j=64*jx+jy: Phi_mat[i,j]=phi_offset[63+ix-jx,63+iy-jy].",
                vector_order="E_inc_tx0[i] is at (grid_x_m[ix],grid_y_m[iy]); physical y decreases with iy.",
                units="Unscaled Phi in release Green-function units, no current scale. Arrays complex128.",
                current_scale=parts(op.scale), phi_diagonal=parts(op.phi[63,63]),
                phi_offset_one=parts(op.phi[64,63]), incident_0=parts(inc[0]),
                incident_1234=parts(inc[1234]), relative_errors_vs_dense_fabricated=errors)
