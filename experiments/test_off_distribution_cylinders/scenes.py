"""Activity 38: scenes of separated discs on the release's acquisition, made with the exact series.

One set of geometries is drawn from a seed and reused in every group, so a group differs from the
control in one thing only: every disc's permittivity raised by a fixed amount, or more noise.
The clean field is the exact series of experiments/predict_separated_rods/cylinder_series.py, which
shares no code with the boundary solver or with the release's pixel solver.

An observation file holds what a method may read: transmitter 0's 32 complex values, the release's
acquisition, the one wide material bound and the noise record. No truth and no group name.
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import hashlib
import io
import json
from pathlib import Path

import numpy as np

from experiments.predict_separated_rods import cylinder_series as S

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/"results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders"
PLAN = "docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md"
ACTIVITY = 38
SEED, THROWAWAY_SEED = 20261202, 38000001
PER_COUNT, THROWAWAY_PER_COUNT = 24, 1          # geometries with one, with two and with three discs
COUNTS = (1, 2, 3)
PERMITTIVITY = (1.001, 1.5)                     # the release's documented CYLINDER range
MIN_GAP_PIXELS = 2                              # edge to edge, between any two discs of a scene
TRIES = 1000
WIDE, LOCKED = (1.0, 5.0), (1.0, 1.5)           # the one bound of every group; the release's own range (control diagnostics)
# group -> what is added to every disc's permittivity, and the noise level
GROUPS = {"control": (0.0, 0.05), "eps_plus_0.5": (0.5, 0.05), "eps_plus_1.0": (1.0, 0.05),
          "eps_plus_2.0": (2.0, 0.05), "noise_30": (0.0, 0.30)}
# input-only variants of the control rows: the same row with the release's range (locked diagnostics),
# and the pixel solver's row with the same noise (twin rows, networks only)
VARIANTS = {"control_locked": "control", "control_twin": "control"}
ORDER_STEP, ORDER_CAP, FIELD_CHANGE, INTERFACE_JUMP = 20, 140, 1e-9, 1e-8
# One limit of the pixel solver for this activity: BIM, the selector's replay, the field check and the twin rows.
# The release code allows 40 x 10 steps; the restart is kept, so every solve that converged there is unchanged.
GMRES = dict(rtol=1e-9, atol=0., restart=40, maxiter=100)
FAILED_ROWS = 3                                 # a comparator that failed numerically on more rows of a group has not been beaten
CLOSE_PAIR_M, WEAK_DISC = 0.08, 1.05            # report items: pairs closer than the fit can draw; near-invisible discs
SCHEMA = "singletx-observation/1"
DATASET = "exact cylinder series, activity 38"
NO_RELEASE = "none: exact series, no archive"
TIME = "exp(-i w t)"
INCIDENT = "incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)"
GRID_ORDER = ("relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); "
              "grid_x_m ascends, grid_y_m descends")
KEYS = {"schema", "case_id", "dataset", "release_sha256", "transmitter_index", "scattered", "sources_m",
        "receivers_m", "wavenumber_per_m", "frequency_hz", "wave_speed_m_per_s", "incident_strength",
        "incident_convention", "time_convention", "background_relative_permittivity", "sampling_box_m",
        "grid_x_m", "grid_y_m", "grid_axis_order", "dataset_relative_permittivity_range", "noise"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    return sha(Path(path).read_bytes())


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=1, allow_nan=False)+"\n")


def scene_id(geometry):
    return f"g{geometry:03d}"


def acquisition(path=None):
    """The release's acquisition, as step 0 saved it: arrays in metres, and the line-source strength."""
    raw = read_json(path or RUN/"acquisition.json")
    acq = {k: np.asarray(raw[k], float) for k in ("all_sources_m", "receivers_m", "grid_x_m", "grid_y_m", "sampling_box_m")}
    acq.update(wavenumber_per_m=float(raw["wavenumber_per_m"]), frequency_hz=float(raw["frequency_hz"]),
               wave_speed_m_per_s=float(raw["wave_speed_m_per_s"]), incident_strength=complex(*raw["incident_strength"]),
               background_relative_permittivity=float(raw["background_relative_permittivity"]))
    acq["pixel_m"] = float(acq["grid_x_m"][1]-acq["grid_x_m"][0])
    return acq


def control_ranges(path=None):
    """Step 0's radius range and extent of the control group, in metres."""
    raw = read_json(path or RUN/"control_ranges.json")
    return dict(radius_m=tuple(float(v) for v in raw["radius_range_m"]), extent_m=float(raw["extent_m"]))


def draw_geometry(seed, geometry, count, ranges, pixel_m):
    """The discs of one geometry: centres (count, 2), radii and permittivities, in the plan's draw order.

    Per disc: radius, centre x, centre y, permittivity. A scene with two discs closer than two pixels,
    edge to edge, is drawn again whole from the same generator."""
    rng = np.random.default_rng([seed, ACTIVITY, geometry])
    (low, high), extent = ranges["radius_m"], ranges["extent_m"]
    for attempt in range(1, TRIES+1):
        discs = []
        for _ in range(count):
            radius = rng.uniform(low, high)
            x, y = rng.uniform(-(extent-radius), extent-radius, 2)
            discs.append((x, y, radius, rng.uniform(*PERMITTIVITY)))
        discs = np.array(discs)
        centres, radii = discs[:, :2], discs[:, 2]
        gaps = [np.hypot(*(centres[p]-centres[q]))-radii[p]-radii[q] for p in range(count) for q in range(p)]
        if not gaps or min(gaps) >= MIN_GAP_PIXELS*pixel_m:
            return dict(geometry=int(geometry), discs=count, attempts=attempt, centres_m=centres.tolist(),
                        radii_m=radii.tolist(), relative_permittivity=discs[:, 3].tolist(),
                        smallest_gap_m=float(min(gaps)) if gaps else None)
    raise RuntimeError(f"Geometry {geometry}: no separated scene in {TRIES} tries.")


def geometries(seed, per_count, ranges, pixel_m):
    """Geometry g holds 1 + g // per_count discs."""
    return [draw_geometry(seed, g, COUNTS[g//per_count], ranges, pixel_m) for g in range(per_count*len(COUNTS))]


def finite_order(wavenumber, centres, radii):
    """The largest order the double range allows for a scene, at most ORDER_CAP.

    The series moves a wave from one disc to another with Hankel functions of order up to twice the
    truncation order, at the distance between the two centres. Those overflow first: at order 93 for two
    0.16 m discs two pixels apart, 111 for two 0.39 m discs. The smallest disc's own values must stay
    finite and normal too."""
    from scipy.special import hankel1, jv
    centres, radii = np.asarray(centres, float), np.asarray(radii, float)
    n = np.arange(2*ORDER_CAP+1)
    with np.errstate(all="ignore"):
        x = wavenumber*float(radii.min())
        own = np.isfinite(hankel1(n[:ORDER_CAP+1], x)) & (np.abs(jv(n[:ORDER_CAP+1], x)) > 1e-290)
        order = int(n[:ORDER_CAP+1][own].max())
        for p in range(len(radii)):
            for q in range(p):
                moved = np.isfinite(hankel1(n, wavenumber*np.hypot(*(centres[p]-centres[q]))))
                order = min(order, int(n[moved].max())//2)
    return order


def clean_block(scene, shift, acq):
    """The clean scattered field of all transmitters, (32, 16) receiver by source, and how the series converged.

    The order is raised by 20 until the field changes by less than 1e-9, relative, and the jump of the
    field and of its normal derivative across every circle is below 1e-8."""
    centres, radii = np.asarray(scene["centres_m"], float), np.asarray(scene["radii_m"], float)
    eps = np.asarray(scene["relative_permittivity"], float)+shift
    k, sources, receivers = acq["wavenumber_per_m"], acq["all_sources_m"], acq["receivers_m"]
    cap = finite_order(k, centres, radii)
    order, previous = S.default_order(k, radii, eps), None
    while order <= cap:
        field = acq["incident_strength"]*S.scattered_field(centres, radii, eps, k, sources, receivers, order=order).T
        if not np.isfinite(field).all():
            break
        if previous is not None:
            change = float(np.linalg.norm(field-previous)/np.linalg.norm(field))
            jump = {key: float(value) for key, value in S.interface_mismatch(centres, radii, eps, k, sources, order=order).items()}
            if change < FIELD_CHANGE and max(jump.values()) < INTERFACE_JUMP:
                return field, dict(order=int(order), finite_order=int(cap), field_change=change, interface_jump=jump)
        previous, order = field, order+ORDER_STEP
    raise RuntimeError(f"Geometry {scene['geometry']}: the series did not converge by order {cap}, the most the double range allows.")


def truth_map(scene, shift, acq):
    """A grid node takes the permittivity of the disc it lies in, else the background."""
    x, y = np.meshgrid(acq["grid_x_m"], acq["grid_y_m"], indexing="xy")
    image = np.full(x.shape, acq["background_relative_permittivity"])
    for (cx, cy), radius, eps in zip(scene["centres_m"], scene["radii_m"], scene["relative_permittivity"]):
        image[(x-cx)**2+(y-cy)**2 < radius**2] = eps+shift
    return image


def noise_draw(seed, geometry):
    """One standard normal draw per geometry, shared by every group: real and imaginary parts, (2, 32, 16)."""
    return np.random.default_rng([seed, ACTIVITY, geometry, 1]).standard_normal((2, 32, 16))


def noisy_row(block, draw, level):
    """Transmitter 0's row with the release's noise: level * rms of the scene's whole clean block / sqrt(2) per part."""
    std = level*float(np.sqrt(np.mean(np.abs(block)**2)))/np.sqrt(2)
    added = std*(draw[0, :, 0]+1j*draw[1, :, 0])
    return block[:, 0]+added, added, std


def write_observation(path, case, scattered, acq, bounds, noise):
    """One observation-only file in the schema every earlier runner reads."""
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, schema=SCHEMA, case_id=case, dataset=DATASET, release_sha256=NO_RELEASE, transmitter_index=0,
             scattered=np.asarray(scattered, complex), time_convention=TIME, incident_convention=INCIDENT,
             grid_axis_order=GRID_ORDER, noise=json.dumps(noise), sources_m=acq["all_sources_m"][[0]],
             receivers_m=acq["receivers_m"], wavenumber_per_m=acq["wavenumber_per_m"], frequency_hz=acq["frequency_hz"],
             wave_speed_m_per_s=acq["wave_speed_m_per_s"], incident_strength=acq["incident_strength"],
             background_relative_permittivity=acq["background_relative_permittivity"],
             grid_x_m=acq["grid_x_m"], grid_y_m=acq["grid_y_m"], sampling_box_m=acq["sampling_box_m"],
             dataset_relative_permittivity_range=np.asarray(bounds, float))
    return file_sha(path)


def read_observation(path):
    """Every field of an observation file, its bytes' hash, and the noise record as a dict."""
    raw = Path(path).read_bytes()
    with np.load(io.BytesIO(raw), allow_pickle=False) as z:
        if set(z.files) != KEYS or len(z.files) != len(KEYS):
            raise ValueError(f"{path}: not exactly the {SCHEMA} fields.")
        obs = {k: z[k] for k in z.files}
    if (obs["schema"].item() != SCHEMA or obs["time_convention"].item() != TIME or obs["incident_convention"].item() != INCIDENT
            or obs["grid_axis_order"].item() != GRID_ORDER or int(obs["transmitter_index"]) != 0
            or obs["scattered"].shape != (32,) or not np.iscomplexobj(obs["scattered"]) or not np.isfinite(obs["scattered"]).all()
            or obs["sources_m"].shape != (1, 2) or obs["receivers_m"].shape != (32, 2)
            or obs["grid_x_m"].shape != (64,) or obs["grid_y_m"].shape != (64,)):
        raise ValueError(f"{path}: unexpected schema, convention or layout.")
    obs.update(sha256=sha(raw), raw=raw, case=obs["case_id"].item(), noise_record=json.loads(obs["noise"].item()))
    return obs


def load_map(path):
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z["relative_permittivity"]).astype(float)


# ---- layout of a run folder, shared by every script ----

METHODS = ("fit", "selector", "april", "october", "bim")
FIT_GROUPS = (*GROUPS, "control_locked")            # the fit, BIM and the selector: the five groups and the locked control rows
NETWORK_GROUPS = (*GROUPS, "control_twin")          # the networks: the five groups and the twin rows


def root(throwaway):
    return RUN/"throwaway" if throwaway else RUN


def seed_and_count(throwaway):
    return (THROWAWAY_SEED, THROWAWAY_PER_COUNT) if throwaway else (SEED, PER_COUNT)


def truth_group(group):
    """The group whose truth a row has: a variant of the control rows has the control's truth."""
    return VARIANTS.get(group, group)


def input_files(run_root, group, only=None):
    return sorted(p for p in (run_root/"inputs"/group).glob("g*.npz") if not only or p.stem in only)


def map_folder(run_root, method, group, scene):
    return run_root/"maps"/method/group/scene


def map_file(run_root, method, group, scene):
    """The fit keeps the name its committed runner writes; every other method writes map.npz."""
    return map_folder(run_root, method, group, scene)/("prediction.npz" if method == "fit" else "map.npz")


def native_fields(acq):
    """The acquisition fields the release's pixel operator reads, for transmitter 0."""
    return dict(grid_x_m=acq["grid_x_m"], grid_y_m=acq["grid_y_m"], wavenumber_per_m=acq["wavenumber_per_m"],
                incident_strength=acq["incident_strength"], frequency_hz=acq["frequency_hz"],
                sources_m=acq["all_sources_m"][[0]], receivers_m=acq["receivers_m"])


def limited_predict(operator, contrast):
    """NativeOperator.predict with this activity's step limit: total field and receiver field of every source.

    The same solve as the release code's, which stops at 40 x 10 steps. A solve that needs more than the
    limit raises RuntimeError, and the caller records a numerical failure."""
    from scipy.sparse.linalg import LinearOperator, gmres
    chi = np.asarray(contrast, dtype=float).ravel()
    system = LinearOperator((chi.size, chi.size), dtype=complex, matvec=lambda field: field-operator.domain(chi*field))
    total = np.empty_like(operator.uinc)
    for tx, incident in enumerate(operator.uinc.T):
        residuals = []
        total[:, tx], info = gmres(system, incident, callback=residuals.append, callback_type="pr_norm", **GMRES)
        operator.iterations.append(len(residuals))
        if info or not np.all(np.isfinite(total[:, tx])):
            raise RuntimeError(f"Forward GMRES failed for source {tx} with info={info}")
    return total, operator.GS @ (chi[:, None]*total)


def limit(operator):
    """Give a pixel operator this activity's step limit, in place."""
    import types
    operator.predict = types.MethodType(limited_predict, operator)
    return operator


def pixel_solver(acq):
    """The release's kind of forward solve on the release's grid, with this activity's step limit."""
    from experiments.single_view_development_baselines.classical_geometry import NativeOperator
    return limit(NativeOperator(native_fields(acq)))


def require_freeze(run_root):
    """The main run needs the committed freeze with every hashed file unchanged. The throwaway run needs none."""
    import subprocess
    if run_root != RUN:
        return None
    path = RUN/"freeze.json"
    if not path.exists():
        raise SystemExit("No freeze.json: the main run waits for the freeze.")
    name = str(path.relative_to(ROOT))
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", name], cwd=ROOT, capture_output=True).returncode == 0
    dirty = subprocess.check_output(["git", "status", "--porcelain", "--", name], cwd=ROOT, text=True).strip()
    if not tracked or dirty:
        raise SystemExit("freeze.json is not committed.")
    freeze = read_json(path)
    changed = [source for source, digest in freeze["source_sha256"].items() if file_sha(ROOT/source) != digest]
    if changed:
        raise SystemExit(f"Changed since the freeze: {changed}")
    return freeze
