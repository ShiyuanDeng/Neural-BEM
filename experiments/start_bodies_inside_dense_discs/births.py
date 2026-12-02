"""Activity 42: birth rules for the single-view fit, at experiment level. Nothing under solvers/ is changed.

The committed fit picks a birth site by a first-Born match (bem_inverse.inclusion_score) and caps the
material start. The rules here use only the method's own scales: the wavelength, the birth radius, the
material bound of the input and the receivers the fit already holds.

  bounded_disc   the solver's own feasible_disk rule: the site where a disc of the birth size, with a
                 material inside the bound, lowers the first-Born loss most; it starts with that material;
  exact_disc     the same rule with the first-Born field replaced by the exact field of the disc that
                 would be born, scanned over 24 materials spread evenly in the logarithm across the bound.
                 In air only; inside a kept body the bounded disc rule stays;
  exact_sizes    the same, scanned over one, two and three birth radii.

The exact field of one disc in an empty background is the cylinder series written out here (it does not
import the scene generator's code); test_driver.py checks it against that generator and against the
first-Born field at low contrast.
Rules: docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/plan.md.
"""
import numpy as np
from scipy.special import h1vp, hankel1, jv, jvp

MATERIALS = 24                                  # values spread evenly in the logarithm across the bound, above its lower end
SIZES = (1, 2, 3)                               # multiples of the birth radius, for exact_sizes
RULES = ("bounded_disc", "exact_disc", "exact_sizes")


def ladder(material_bounds, host):
    """The scanned materials: 24 values across the bound, evenly in the logarithm, above the host."""
    low, high = material_bounds
    values = np.geomspace(low, high, MATERIALS+1)[1:]
    return values[values > host*(1+1e-12)]


def order_for(k, radius, top):
    """Terms kept in the series of one disc: beyond the largest argument, where the terms decay fast."""
    return int(np.ceil(k*radius*np.sqrt(top)+4*np.cbrt(k*radius*np.sqrt(top))+6))


def disc_coefficients(k, radius, eps, order):
    """Outgoing-wave coefficients of a disc, per incoming cylindrical wave: (materials, 2*order+1)."""
    n = np.arange(-order, order+1)
    m = np.sqrt(np.atleast_1d(np.asarray(eps, float)))[:, None]
    x = k*radius
    inside, inside_slope = jv(n, m*x), jvp(n, m*x)
    return -(m*inside_slope*jv(n, x)-inside*jvp(n, x))/(m*inside_slope*hankel1(n, x)-inside*h1vp(n, x))


def disc_field(k, source, strength, receivers, centres, radius, eps):
    """Exact scattered field of one disc in an empty background: (materials, centres, receivers).

    The line source's field is strength * (i/4) * H0(k * distance), expanded about each centre; each
    cylindrical wave scatters with its own coefficient."""
    centres, receivers = np.atleast_2d(np.asarray(centres, float)), np.asarray(receivers, float)
    eps = np.atleast_1d(np.asarray(eps, float))
    order = order_for(k, radius, eps.max())
    n = np.arange(-order, order+1)
    to_source = np.asarray(source, float)-centres
    to_receivers = receivers[None, :, :]-centres[:, None, :]
    incoming = hankel1(n, k*np.hypot(*to_source.T)[:, None])*np.exp(-1j*n*np.arctan2(to_source[:, 1], to_source[:, 0])[:, None])
    outgoing = hankel1(n, k*np.hypot(to_receivers[..., 0], to_receivers[..., 1])[..., None])*np.exp(
        1j*n*np.arctan2(to_receivers[..., 1], to_receivers[..., 0])[..., None])
    return strength*.25j*np.einsum("mn,cn,crn->mcr", disc_coefficients(k, radius, eps, order), incoming, outgoing)


def exact_scan(train, residual, centres, radius, material_bounds, host):
    """Per site: the largest fractional loss decrease an exact disc of this radius can give, and its material."""
    from bem_inverse.inclusion_score import _source_and_receivers
    source, receivers = _source_and_receivers(train.acquisition)
    residual = np.asarray(residual, complex).reshape(-1)
    energy = np.vdot(residual, residual).real
    materials = ladder(material_bounds, host)
    gains, chosen = np.zeros(len(centres)), np.full(len(centres), float(host))
    if not energy or not len(materials):
        return gains, chosen
    k = float(np.real(train.wavenumber))
    for start in range(0, len(centres), 512):
        block = slice(start, start+512)
        field = disc_field(k, source, train.acquisition.strength, receivers, centres[block], radius, materials)
        loss = (np.abs(field-residual[None, None, :])**2).sum(axis=2)/energy          # (materials, sites)
        best = loss.argmin(axis=0)
        gains[block] = np.maximum(0., 1.-loss[best, np.arange(loss.shape[1])])
        chosen[block] = materials[best]
    return gains, chosen


def first_sites(grid, bounds, radius):
    """Sites where a first body of this radius fits strictly in the box."""
    box = np.asarray(bounds, float)
    return np.minimum(grid-box[0], box[1]-grid).min(axis=1) > radius


def propose(rule, scene, train, forward, grid, bounds, wavelength, radius, background, material_bounds):
    """One birth by one of RULES. Returns (proposed scene or None, record), like single_view._proposal."""
    from bem_inverse import single_view as SV
    from bem_inverse.bounded_inclusion import feasible_inclusion
    if rule not in RULES:
        raise ValueError("Unknown birth rule.")
    residual = train.scattered.reshape(-1)
    if scene is not None:
        residual = residual-forward(scene, train, contrast=None, resolution=SV.NODES).prediction.reshape(-1)
    parents, radii, admissible = SV.admissible_birth_sites(scene, grid, bounds_m=bounds, radius_m=radius,
                                                           wavelength_m=wavelength, resolution=SV.NODES)
    indices = np.flatnonzero(admissible)
    if not len(indices):
        return None, dict(reason="no_admissible_location", rule=rule)
    exterior = scene.exterior if scene is not None else "exterior"
    outside = parents[indices] == exterior
    hosts = np.full(len(indices), background, dtype=float)
    if scene is not None:
        for parent in np.unique(parents[indices]):
            hosts[parents[indices] == parent] = scene.materials[scene.regions[parent]]
    # the solver's own bounded first-Born rule at every site; the exact scan replaces it in air
    gains, jumps = feasible_inclusion(train, residual, grid[indices], radii[indices], hosts, material_bounds, background,
                                      exterior=outside, disk=True)
    born_radii, kind = radii[indices].copy(), np.full(len(indices), "first_born", dtype=object)
    if rule != "bounded_disc" and outside.any():
        air = np.flatnonzero(outside)
        gains[air] = 0.
        for size in (SIZES if rule == "exact_sizes" else (1,)):
            # a larger body needs its own room: every site within the extra radius must be admissible too
            room = air if size == 1 else air[_roomy(grid, indices[air], admissible, bounds, size*radius, radius)]
            if not len(room):
                continue
            found, materials = exact_scan(train, residual, grid[indices[room]], size*radius, material_bounds, background)
            better = found > gains[room]
            gains[room[better]], jumps[room[better]] = found[better], materials[better]-background
            born_radii[room[better]], kind[room[better]] = size*radius, "exact"
    best = int(np.argmax(gains))
    record = dict(rule=rule, admissible_sites=int(len(indices)))
    if gains[best] <= 0:
        return None, dict(record, reason="no_observable_inclusion")
    site = indices[best]
    record.update(center_m=grid[site].tolist(), radius_m=float(born_radii[best]), parent=str(parents[site]), kernel=str(kind[best]),
                  feasible_material_jump=float(jumps[best]), predicted_fractional_loss_decrease=float(gains[best]))
    proposed = SV._birth(scene, parents[site], grid[site], born_radii[best], 0., background, material_bounds, fitted_jump=float(jumps[best]))
    if proposed is None:
        record["reason"] = "no_feasible_material_jump"
    return proposed, record


def _roomy(grid, sites, admissible, bounds, radius, base):
    """Among `sites` (grid indices), those where a disc of `radius` fits: in the box, and with every grid
    site within the extra radius admissible for a body of the base size."""
    box = np.asarray(bounds, float)
    fits = np.minimum(grid[sites]-box[0], box[1]-grid[sites]).min(axis=1) > radius
    blocked = grid[~admissible]
    if len(blocked):
        inside_box = np.minimum(blocked-box[0], box[1]-blocked).min(axis=1) > base     # blocked by a body, not by the box edge
        blocked = blocked[inside_box]
    if len(blocked):
        distance = np.hypot(grid[sites][:, None, 0]-blocked[None, :, 0], grid[sites][:, None, 1]-blocked[None, :, 1]).min(axis=1)
        fits &= distance > radius-base
    return fits
