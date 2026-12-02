"""Activity 37: the released SingleTX-EISP Fresnel networks, one transmitter at a time.

Trained comparators, run exactly as released: no retraining, no changed weights, no added clamp.
  april    One network per transmitter: 8 for FoamDielInt and FoamDielExt, 18 for FoamTwinDiel. It maps
           the transmitter's 241 complex scattered values and a pixel's coordinates to the induced
           current. The release's current2dielectric turns currents into permittivity with E_inc and
           Phi_mat and clamps to 1..3.2.
  october  One network, transmitter 0 of FoamDielInt and FoamDielExt. It gives permittivity directly.
           The release applies no clamp.

Inputs are the release's own test pickles, since the networks need the release's scaling. A pickle also
holds the measured rows (E_s_real, E_s_imag) and the truth (epsilon_gt). The truth is dropped unread in
every mode. With --dry the measured rows are dropped unread too and every input vector is zeros. They are
read, one transmitter column per case, only with --release-rows and a freeze file that says
"frozen": true. The release's own test path is not used: its loaders need the truth and it scores.

Each release runs under the python its cylinder wrapper used; the script switches to it by itself.
    python experiments/test_measured_fresnel_targets/run_networks.py --release april --output DIR --dry
Output: DIR/<method>/<Target>_txNN/map.npz and record.json, NN = transmitter index + 1.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import ast
import hashlib
import importlib.util
import io
import json
import os
import pickle
import platform
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

sys.dont_write_bytecode = True                  # nothing is written beside the release code
for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"
# April under the repo python, as april_run.py; October needs Python 3.10 and PyYAML, as october.py.
PYTHON = {"april": "/home/drdeng/miniconda3/envs/EMNerf/bin/python",
          "october": "/home/drdeng/miniconda3/envs/up2you/bin/python"}
if __name__ == "__main__":                      # switch before NumPy and Torch are imported
    _probe = argparse.ArgumentParser(add_help=False)
    _probe.add_argument("--release")
    _python = PYTHON.get(_probe.parse_known_args()[0].release)
    if _python and os.path.realpath(sys.executable) != os.path.realpath(_python):
        os.execv(_python, [_python, "-B", str(Path(__file__).resolve()), *sys.argv[1:]])

import numpy as np  # noqa: E402
import torch  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = "fresnel-reconstruction/1"
N = 64
GRID_X, GRID_Y = np.linspace(-0.075, 0.075, N), np.linspace(0.075, -0.075, N)   # ours: x ascends, y descends
GRID_TOLERANCE_M = 1e-6
PICKLES = Path("/home/Haibing/projects/Gussian-scattering/data/eisp_clean/data/test/IF")
MEASURED, TRUTH = ("E_s_real", "E_s_imag"), "epsilon_gt"                         # the closed entries
TARGETS = {
    "FoamDielInt": dict(pickle="FDI_test.pkl", views=8,
                        sha256="376a2fced265ef15fe85f76577d1037095615688af11c80f6da831987e79504f"),
    "FoamDielExt": dict(pickle="FDE_test.pkl", views=8,
                        sha256="e743cf318b3f5a4d70c7531967e0e184a09c2630c62454b5738d42df7a0094b6"),
    "FoamTwinDiel": dict(pickle="FTD_test.pkl", views=18,
                         sha256="c97403a2a6bcef0c7c29de5d826ca045befb950cc4ff303fbf88c2b22c7bee41"),
}

FDI_WEIGHTS = """
dfe2b087fb48fc595cd4ba909ec2ea2296762ae4c29b33ea3b6615df54cff16b
f90b3c723a1d746fa8cfaaf31ca2641755839979d4fbca001a56dc57ecdae570
5265bc84634688f8848dc13e8ff4cd27d2dc47d5feb801c6b43db506785e030a
c1ddc6db9519c0d1642a99d34fd897546edf4d200947b892de96838eaf2fef76
eda09c3bcd0e12a795223315665beccedcad78a033d33b3c8247c063a79d85ec
253b4d351b2a8573fd2204a075bf8b8fdba82dd6b8a4e05a4a36b10369209df6
761f5e57d078fe7b751fb4b028933a2b00bccad15e8d3228369398006026ec07
8f7e7bb7b462ccd5ab6dbed18f91ab29d3d561b043666ed1c26897d9f5649af6
""".split()                                                                      # model/FDI/FDI_0..7.pth
FTD_WEIGHTS = """
a1045e9c9890cd5ce762c4e22c8422bc2f20e63fe3e3c33d45a3077b90ee47aa
db1683ed4a03f7d0e9e356ce8380d3c8c1cfcd45e0c49e741da0c3ed8e3bc514
84b6e732316f8250a51e89651f3236987359570615b8dc4d8551a4f54174d250
852195f1a01d9ee57562898e6ef80004aa5dd135f56a1c932f36ba841994413d
a8216402239408548cc0d354aa361915dea3961c12bf03ea65939bd795268114
d927a2e165d85c7e998fa71e47a081389da4fc1fe67a47b3e3c8b5bc598d48c8
0502fddcbab797d38721a6e1c057001253edcaa60f78024f6cf39024c4f60169
a6c9b7c429662eb6b5d867fd3649d62680f7b88f5afa056993a010e157d4a997
63b4d3655d11063f8c0f1f873a3dad5a128232d66ebe0617b176a3968609ce62
a0025102f3285a50e672ab3b7db0363b2c93519182a28c5bb66bf0d4ec6673ec
fb47845d10e2ab97780a5427c7ff40035eecdffb84a24db7a97095c5d867e84a
bfae4517f6eba5074a7cb6fc14fd4d4b605620e032c5dc35588c1322e589f9b1
15962be378bde169b4c1d3438da787d9bfbdeadf0f90b2469494fe2f8b9ccadc
50dd11d93a000047862bc202fd6a8896639a34a75230fe5a1d0c04c62da1892b
34e6ae9b2a347cbac3bfc481b43c48c41cc1f074644832d6c2097d30ddfc3d01
4960930be30e335dfb4a81d28a7e4cab0caeef9dd0c3e9b898523b4fe987e9dd
d009e83211be9bd0f53ccd27cdca86c22ce0956221a16af5a6dbc352d599efe4
7224f553cf810019133cad6cf58b024d3fa491e9142e07208c3f9d604ea3cf2d
""".split()                                                                      # model/FTD/FTD_0..17.pth

APRIL = dict(
    method="network_april",
    root=Path("/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP"),
    code={"model.py": "b302c4087bbd6c196b165ec1839a9809766532ba5c7eb807be9bde66737023bf",
          "util.py": "eb3ce221ce0b33ba4a9f2d4ea47eb1ef408d39943f04d2bec7999fe70229d55a",
          "main.py": "4daad2ebb1858c95ea197efcffcba3a73c183eb4e5e1078bcdc72d12d5e88dee"},
    # Followed line by line for the input vector, not run: its loader needs the truth.
    followed={"dataset.py": "8344133ac3ad0e120901a43a2fd05f247bb65c684ba3943b002e084aed681d56"},
    # FoamDielExt uses the FDI networks: its config sets experiment_name FDI.
    targets={
        "FoamDielInt": dict(config="config/IF_FDI_noise00_N8.yaml", experiment_name="FDI", weights=FDI_WEIGHTS,
                            config_sha256="3de002c956be33c099586b0a70f8e2f575b8ac0061c9e255e3884cc04fc760ee"),
        "FoamDielExt": dict(config="config/IF_FDE_noise00_N8.yaml", experiment_name="FDI", weights=FDI_WEIGHTS,
                            config_sha256="84fa854b8a25a35e486cbe907fba3d98db9a6e1fdb605e6c05b3358b76a375bb"),
        "FoamTwinDiel": dict(config="config/IF_FTD_noise00_N18.yaml", experiment_name="FTD", weights=FTD_WEIGHTS,
                             config_sha256="6e512a66599dcd0f89e14803bef6615dde7fcef7817d2f0c3d0b3815c218f5aa"),
    },
    # The test-time entries of the three configs, the same in each. EMNerf has no PyYAML, so they are
    # written here and each config file is pinned by its hash, as april_settings.json does for CYLINDER.
    # ``channels`` is every transmitter index in each config; it is filled in per target.
    conf=dict(experiment=dict(baseline="Es_xy_to_J", image_input=True, test_noise_ratio=0),
              model=dict(D=8, W=256, skips=[], epsilon_output=False, output_rate=0.01),
              advanced=dict(dimesions=10, pos_encoding=True, limit_output_range=True,
                            output_lower_limit=1, output_upper_limit=3.2)),
)
OCTOBER = dict(
    method="network_october",
    root=Path.home()/"neural_bem_external/SingleTX-EISP-release-2026-10",
    code={"config.py": "6e1a50f9e5e0341f684fd9fea6715d3ae644ad9ab7f10af4494d89e3600a5a74",
          "dataset.py": "ea99208631582eca91fba8d5d393a694d3ef9d336e641fd118460db92cdf74e5",
          "engine.py": "dc9af3eebe895b0a987cccc8f01bd344eb2d1609dc6efe5ead6888170492dc2a",
          "model.py": "44888ad19e3262df922104f41b7e32a21963e0497e682a8adbc1d7443108cd8f",
          "metrics.py": "875891607abe9b88a1178e248119384de87d1dc581cfe02c67b947e4f434d837",
          "pytorch_ssim/__init__.py": "d8a804edfd3a1af4436359ce69144f2d264ad014828ea5685eebd7a7173de5ea"},
    # Followed for the checks and the input vector, not run: its loader needs the truth and it scores.
    followed={"test.py": "5abaf7f73575e101efb04dcb10d3ddd5ba05f2bdad7742440c927f15cfa29be8"},
    checkpoint="runs/if8_noise00_N1/last.pt",
    checkpoint_sha256="bec239d4275eb646f363365cae371220b1a5b413731d48e6e578e0b4a78b6756",
    # There is no October one-transmitter checkpoint for FoamTwinDiel.
    targets={
        "FoamDielInt": dict(config="config/IF_FDI_noise00_N1.yaml",
                            config_sha256="439b149743fd93b1c2a5505e07415d9bcc7a1aefd6aa419250982d73b9872b05"),
        "FoamDielExt": dict(config="config/IF_FDE_noise00_N1.yaml",
                            config_sha256="bdda7b5202d159637db3af50a7826aad2861f4744e568b393ea22de4e004c3cb"),
    },
)
RELEASES = {"april": APRIL, "october": OCTOBER}
INPUT_VECTOR = ("482 float32 values: the 241 real parts of the transmitter's scattered column in the pickle's "
                "receiver order, then its 241 imaginary parts. No scaling, no normalisation, no noise.")
PIXEL_ORDER = ("Release pixel i is entry i of the pickle's x_dom and y_dom flattened column-major. Its row and "
               "column in our map are read from those coordinates: relative_permittivity[row, column] = output[i].")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked(path, expected):
    data = Path(path).read_bytes()
    if sha(data) != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return data


def require_freeze(path):
    """The measured rows open only on a freeze file that says "frozen": true. Returns its hash."""
    try:
        raw = Path(path).read_bytes()
        freeze = json.loads(raw)
    except (OSError, ValueError) as error:
        raise SystemExit(f"--release-rows refused: {path} is not a readable JSON file ({error}).")
    if not isinstance(freeze, dict) or freeze.get("frozen") is not True:
        raise SystemExit(f'--release-rows refused: {path} does not say "frozen": true.')
    mine = str(Path(__file__).resolve().relative_to(ROOT))
    pinned = freeze.get("code_sha256", {}).get(mine)
    if pinned is not None and pinned != sha(Path(__file__).read_bytes()):
        raise SystemExit(f"--release-rows refused: {mine} changed since the freeze.")
    return sha(raw)


class OnlyArrays(pickle.Unpickler):
    """The release pickles hold NumPy arrays and plain values. Anything else is refused."""
    allowed = {("numpy.core.multiarray", "_reconstruct"), ("numpy", "ndarray"), ("numpy", "dtype")}

    def find_class(self, module, name):
        if (module, name) not in self.allowed:
            raise pickle.UnpicklingError(f"The pickle asks for {module}.{name}; refused.")
        return super().find_class(module, name)


def open_pickle(target, with_measured):
    """The open entries of one release pickle, and where each release pixel sits in our map.

    The truth is dropped unread. The measured rows are kept only when ``with_measured``; otherwise they
    are dropped unread too, so no later line can reach them.
    """
    spec = TARGETS[target]
    path = PICKLES/spec["pickle"]
    payload = OnlyArrays(io.BytesIO(checked(path, spec["sha256"]))).load()
    params, data = payload["params"], payload["data"]
    del payload
    data.pop(TRUTH)
    measured = [data.pop(key) for key in MEASURED]
    if not with_measured:
        measured = None
    receivers, views = int(params["N_rec"]), int(params["N_inc"])
    if (int(params["Mx"]) != N or views != spec["views"] or int(params["num_groups"]) != 1
            or data["E_inc_real"].shape != (N*N, views) or data["xy_t"].shape != (views, 2)
            or data["R_mat_real"].shape != (views, receivers, N*N)):
        raise ValueError(f"{path}: not the expected grid, transmitters or receivers.")
    if measured is not None and any(part.shape != (1, receivers, views) for part in measured):
        raise ValueError(f"{path}: expected measured rows of shape (1, receivers, transmitters).")
    opened = SimpleNamespace(target=target, path=path, sha256=spec["sha256"], params=params, data=data,
                             measured=measured, receivers=receivers, views=views)
    locate_pixels(opened)
    return opened


def locate_pixels(opened):
    """Row and column, in our map, of every release pixel. The pickle's grid must equal ours.

    Both releases flatten the pickle's coordinate images column-major: April with x_dom.t().reshape(-1)
    (util.py lines 390-391), October with reshape(-1, order="F") (dataset.py line 24), and their outputs
    come back in that pixel order. The place of a pixel is read from its coordinates.
    """
    x_dom, y_dom = (np.asarray(opened.data[key]) for key in ("x_dom", "y_dom"))
    if x_dom.shape != (N, N) or y_dom.shape != (N, N):
        raise ValueError("Expected 64 x 64 coordinate images.")
    x, y = (image.astype(float).reshape(-1, order="F") for image in (x_dom, y_dom))
    step = GRID_X[1]-GRID_X[0]
    columns, rows = np.rint((x-GRID_X[0])/step).astype(int), np.rint((GRID_Y[0]-y)/step).astype(int)
    if min(rows.min(), columns.min()) < 0 or max(rows.max(), columns.max()) >= N:
        raise ValueError("A release pixel lies outside our grid.")
    difference = float(max(np.abs(x-GRID_X[columns]).max(), np.abs(y-GRID_Y[rows]).max()))
    # The pickle's grid equals ours after the reordering, and every map pixel is filled exactly once.
    if difference > GRID_TOLERANCE_M:
        raise AssertionError(f"The pickle's grid differs from ours by {difference} m.")
    if np.unique(rows*N+columns).size != N*N:
        raise AssertionError("The release pixels do not cover our grid once each.")
    opened.x, opened.y, opened.rows, opened.columns = x, y, rows, columns

    def few(indices):
        return [dict(i=int(i), x_m=round(float(x[i]), 9), y_m=round(float(y[i]), 9), row=int(rows[i]),
                     column=int(columns[i])) for i in indices]
    opened.pixel_order = dict(rule=PIXEL_ORDER, first=few(range(4)), last=few(range(N*N-4, N*N)),
                              pixel_64=few([N])[0], our_grid="x = linspace(-0.075, 0.075, 64) by column, "
                              "y = linspace(0.075, -0.075, 64) by row", grid_difference_m=difference,
                              tolerance_m=GRID_TOLERANCE_M)


def to_map(flat, opened):
    """Our map of one release output: relative_permittivity[row, column] at (GRID_X[column], GRID_Y[row])."""
    if flat.shape != (N*N,) or not np.isfinite(flat).all():
        raise FloatingPointError("The release did not return 4096 finite values.")
    image = np.empty((N, N))
    image[opened.rows, opened.columns] = flat
    return image


def fed_difference(encoded, opened):
    """Largest gap, in metres, between the coordinates given to the network and the pixel order of the map.

    Both releases encode a pixel as sin x, cos x, sin y, cos y at the first level, so x and y read back.
    """
    e = encoded[:, :4].double().numpy()
    gap = float(max(np.abs(np.arctan2(e[:, 0], e[:, 1])-opened.x).max(),
                    np.abs(np.arctan2(e[:, 2], e[:, 3])-opened.y).max()))
    if len(e) != N*N or gap > GRID_TOLERANCE_M:
        raise ValueError(f"The network's pixel coordinates differ from the map's pixel order by {gap} m.")
    return gap


def incident_misfit(incident, x, y, source, wavenumber):
    """Relative distance of an incident column from a cylindrical wave leaving ``source``, pixel i at (x[i], y[i])."""
    distance = np.hypot(x-source[0], y-source[1])
    wave = np.exp(1j*wavenumber*distance)/np.sqrt(distance)
    factor = np.vdot(wave, incident)/np.vdot(wave, wave)
    return float(np.linalg.norm(incident-factor*wave)/np.linalg.norm(incident))


def input_vector(opened, index, mode):
    """The network's 482 measurement inputs of one transmitter: 241 real parts, then 241 imaginary parts.

    April: dataset.MoEDataset makes float32 tensors, joins E_s_real and E_s_imag along the receiver axis
    and takes the channel (lines 192, 212-215, 238); main.test passes X[:, :, i] on (line 111). Its noise
    lines (207-210) add noise_ratio * randn with test_noise_ratio 0, which is zero.
    October: dataset.ScatteringDataset.__getitem__ takes float32 real and imaginary columns of the
    selected incidence and concatenates real then imaginary (lines 159-178); noise is skipped at test_noise
    0 (line 161); Runner multiplies by measurement_scale = 1 (engine.py line 93). Neither release
    normalises its inputs, so no statistics are used.
    """
    if mode == "dry":
        return np.zeros(2*opened.receivers, np.float32)
    if mode != "release_rows" or opened.measured is None:
        raise PermissionError("The measured rows are closed in this mode.")
    real, imag = (np.array(part[0, :, index], dtype=np.float32) for part in opened.measured)
    vector = np.concatenate((real, imag))
    if vector.shape != (2*opened.receivers,) or not np.isfinite(vector).all():
        raise ValueError("Expected 241 finite complex receiver values.")
    return vector


def release_functions(source, names, namespace):
    """Compile only the named routines of a pinned release file, as april_run.py does.

    util.py and main.py also import plotting, PyYAML and the data loaders at the top.
    """
    tree = ast.parse(source.read_bytes())
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    if {node.name for node in nodes} != set(names):
        raise ValueError(f"Missing release function in {source}")
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source), "exec"), namespace)


def april(target, opened):
    """The April release on one target. Returns ``reconstruct(index, vector)`` and the shared record entries.

    It follows main.py: the constants and operators of the test branch (lines 233-250), the model of lines
    262-284 and the loop body of test() (lines 111-117), for one transmitter and without the truth.
    """
    root, entry = APRIL["root"], APRIL["targets"][target]
    for name, digest in {**APRIL["code"], **APRIL["followed"], entry["config"]: entry["config_sha256"]}.items():
        checked(root/name, digest)
    conf = json.loads(json.dumps(APRIL["conf"]))
    conf["experiment"]["channels"] = list(range(opened.views))
    spec = importlib.util.spec_from_file_location("april_release_model", root/"model.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    tools = {"torch": torch}
    release_functions(root/"util.py", {"get_coords_and_pixels", "position_encoding", "get_images"}, tools)
    release_functions(root/"main.py", {"current2dielectric"}, tools)

    params = opened.params
    Mx, N_rec, lam_0 = int(params["Mx"]), int(params["N_rec"]), float(params["lam_0"])
    k_0 = 2.0*torch.pi/lam_0
    omega = k_0*3e8
    eps_0 = 8.85e-12
    step_size = 2.0*float(params["MAX"])/(Mx-1)
    cell_area = step_size**2

    def tensor(key):                                # dataset.py line 192
        return torch.from_numpy(opened.data[key]).float()
    E_inc = torch.complex(tensor("E_inc_real"), tensor("E_inc_imag"))
    Phi_mat = torch.complex(tensor("Phi_mat_real"), tensor("Phi_mat_imag"))
    x_dom, y_dom = tensor("x_dom"), tensor("y_dom")
    model_conf, advanced = conf["model"], conf["advanced"]
    d, pos_encoding = advanced["dimesions"], advanced["pos_encoding"]
    if conf["experiment"]["baseline"] != "Es_xy_to_J" or not pos_encoding or not advanced["limit_output_range"]:
        raise ValueError("Written for the Es_xy_to_J configs with position encoding and a clamp.")
    input_ch, output_ch = 2*N_rec+4*d, 2
    clamp = [float(advanced["output_lower_limit"]), float(advanced["output_upper_limit"])]

    def reconstruct(index, vector):
        name = f"model/{entry['experiment_name']}/{entry['experiment_name']}_{index}.pth"
        digest = entry["weights"][index]
        state = torch.load(io.BytesIO(checked(root/name, digest)), map_location="cpu", weights_only=True)
        model = module.NeRF(model_conf["D"], model_conf["W"], input_ch, output_ch, model_conf["skips"], conf)
        model.load_state_dict(state, strict=True)
        model.eval()
        source = np.asarray(opened.data["xy_t"][index], float)
        incident = E_inc[:, index].to(torch.complex128).numpy()
        # Row-major order would put pixel i at (-y[i], -x[i]). The wave tells the two apart.
        wave = dict(as_used=incident_misfit(incident, opened.x, opened.y, source, k_0),
                    row_major_instead=incident_misfit(incident, -opened.y, -opened.x, source, k_0))
        if wave["as_used"] > 1e-3:
            raise ValueError("E_inc is not a wave from the transmitter in the pixel order used for the map.")
        X = torch.from_numpy(vector)[None, :]
        with torch.no_grad():
            # The release passes zero current labels here too: the pickle has no J.
            x, _ = tools["get_coords_and_pixels"](X, torch.zeros(1, 2*Mx*Mx), x_dom, y_dom, Mx, pos_encoding, d)
            y_pred = tools["get_images"](model(x), Mx)
            epsil_pred = tools["current2dielectric"](y_pred, Mx, E_inc[:, [index]], Phi_mat, omega, eps_0,
                                                     cell_area, advanced["limit_output_range"],
                                                     advanced["output_upper_limit"], advanced["output_lower_limit"])
        details = dict(
            checkpoint=str(root/name), checkpoint_sha256=digest,
            strict_load=dict(strict=True, state_dict_entries=len(state), input_features=model.input_layer.in_features,
                             measurement_inputs=2*N_rec, coordinate_inputs=4*d),
            fed_coordinate_difference_m=fed_difference(x[:, 2*N_rec:], opened),
            transmitter_xy_m=source.tolist(), incident_wave_misfit=wave,
            current_abs_max=float(y_pred.abs().max()))
        return epsil_pred[0].numpy(), details

    common = dict(
        release="SingleTX-EISP, April release", release_directory=str(root), config=entry["config"],
        config_sha256=entry["config_sha256"], release_code_sha256=APRIL["code"],
        release_followed_not_run_sha256=APRIL["followed"], settings=conf, clamp=clamp,
        clamp_source="release current2dielectric with the config's limit_output_range",
        conversion=dict(omega=omega, eps_0=eps_0, cell_area_m2=cell_area, wavelength_m=lam_0))
    return reconstruct, common


def october(target, opened):
    """The October release on one target. Returns ``reconstruct(index, vector)`` and the shared record entries.

    It follows test.py with the release's own config, checkpoint and Runner. The stock loader needs the
    truth, so only the observation features and the coordinates are built here, as october.py does.
    """
    root, entry = OCTOBER["root"], OCTOBER["targets"][target]
    code, weights = root/"code", root/OCTOBER["checkpoint"]
    for name, digest in {**OCTOBER["code"], **OCTOBER["followed"], entry["config"]: entry["config_sha256"]}.items():
        checked(code/name, digest)
    checked(weights, OCTOBER["checkpoint_sha256"])
    if sys.path[0] != str(code):
        sys.path.insert(0, str(code))
    import config as release_config
    import dataset as release_dataset
    import engine as release_engine
    import model as release_model
    for module in (release_config, release_dataset, release_engine, release_model):
        if Path(module.__file__).resolve().parent != code.resolve():
            raise ImportError(f"{module.__name__} was not imported from the release.")

    args = release_config.parser(training=False).parse_args(["--config", str(code/entry["config"])])
    if (code/args.checkpoint).resolve() != weights.resolve():
        raise ValueError("The config selects another checkpoint.")
    payload = release_engine.read_checkpoint(weights)
    saved = payload["config"]
    conf = release_config.configuration(args, payload.get("evaluation_config", saved))
    for key in ("target", "input_mode", "multi_input_mode", "channel", "encoding_levels", "legacy_3d_encoding",
                "measurement_scale"):                                             # test.py lines 42-45
        if getattr(conf, key) != saved[key]:
            raise ValueError(f"{key} differs from the checkpoint.")
    if (conf.target, conf.input_mode, conf.channel, conf.test_noise, conf.measurement_scale) != (
            "epsilon", "coordinate", 0, 0, 1):
        raise ValueError("Written for the one-transmitter permittivity network without test noise or scaling.")
    coords = np.stack([release_dataset.spatial_flatten(opened.data[key]) for key in ("x_dom", "y_dom")],
                      axis=-1).astype(np.float32)                                 # dataset.py lines 89-93
    grid = SimpleNamespace(coords=torch.from_numpy(coords), grid_shape=(N, N), pixel_count=N*N,
                           incidence_count=1, components=1, feature_count=2*opened.receivers)
    signature = dict(dimensions=conf.dimensions, grid_shape=[N, N], receivers=opened.receivers,
                     incidence_count=1, feature_count=grid.feature_count, components=1)
    spec = release_model.model_spec(grid, conf)
    if signature != payload["data_signature"] or spec != payload["model_spec"]:   # test.py lines 36-39
        raise ValueError("The pickle's layout differs from the checkpoint's.")
    release_engine.set_seed(conf.seed)
    model = release_model.NeRF(**spec).eval()
    release_engine.load_weights(model, payload)                                   # strict
    runner = release_engine.Runner(model, grid, conf, torch.device("cpu"))
    gap = fed_difference(runner.coords, opened)
    clamp = None if conf.output_lower is None and conf.output_upper is None else [conf.output_lower, conf.output_upper]

    def reconstruct(index, vector):
        if index != conf.channel:
            raise ValueError("This checkpoint is for transmitter 0 only.")
        with torch.inference_mode():
            flat = runner.predict(torch.from_numpy(vector[None, :]))[0].numpy()
        details = dict(
            checkpoint=str(weights), checkpoint_sha256=OCTOBER["checkpoint_sha256"],
            strict_load=dict(strict=True, state_dict_entries=len(payload["model_state"]),
                             input_features=model.input_layer.in_features, measurement_inputs=grid.feature_count,
                             coordinate_inputs=runner.coords.shape[1]),
            fed_coordinate_difference_m=gap,
            transmitter_xy_m=np.asarray(opened.data["xy_t"][index], float).tolist())
        return flat, details

    common = dict(
        release="SingleTX-EISP, October release", release_directory=str(root), config=entry["config"],
        config_sha256=entry["config_sha256"], release_code_sha256=OCTOBER["code"],
        release_followed_not_run_sha256=OCTOBER["followed"], settings=conf.to_dict(), clamp=clamp,
        clamp_source="release Runner.clip_epsilon with the checkpoint's output_lower and output_upper",
        checkpoint_model_spec=dict(payload["model_spec"]), checkpoint_data_signature=payload["data_signature"],
        checkpoint_provenance=payload.get("provenance"))
    return reconstruct, common


APRIL.update(prepare=april, transmitters=lambda target: range(TARGETS[target]["views"]))
OCTOBER.update(prepare=october, transmitters=lambda target: (0,))


def run(release, targets, output, mode, freeze):
    method, base = release["method"], output/release["method"]
    plan = {target: [(index, f"{target}_tx{index+1:02d}") for index in release["transmitters"](target)]
            for target in targets}
    taken = [case for cases in plan.values() for _, case in cases if (base/case).exists()]
    if taken:
        raise SystemExit(f"{base}: results exist already for {taken[0]} and {len(taken)-1} more. Choose a new folder.")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    environment = dict(executable=sys.executable, python=platform.python_version(), numpy=np.__version__,
                       torch=str(torch.__version__), cpu_threads=1)
    failed = 0
    for target, cases in plan.items():
        began = perf_counter()
        try:
            opened = open_pickle(target, with_measured=mode == "release_rows")
            reconstruct, common = release["prepare"](target, opened)
            setup_error = None
        except Exception:
            setup_error = traceback.format_exc()
        setup_seconds = perf_counter()-began
        for index, case in cases:
            folder = base/case
            folder.mkdir(parents=True, exist_ok=False)
            started = perf_counter()
            record = dict(method=method, case_id=case, mode=mode, target=target, transmitter_index=index,
                          transmitter_label=index+1, utc=datetime.now(timezone.utc).isoformat(),
                          pickle=str(PICKLES/TARGETS[target]["pickle"]), pickle_sha256=TARGETS[target]["sha256"],
                          freeze=freeze, device="cpu", environment=environment,
                          runner_sha256=sha(Path(__file__).read_bytes()), input_vector=INPUT_VECTOR)
            try:
                if setup_error:
                    raise RuntimeError("The target's setup failed:\n"+setup_error)
                record.update(common, pixel_order=opened.pixel_order)
                vector = input_vector(opened, index, mode)
                flat, details = reconstruct(index, vector)
                record.update(details)
                image = to_map(flat, opened)
                np.savez_compressed(folder/"map.npz", schema=SCHEMA, case_id=case, method=method,
                                    relative_permittivity=image)
                record.update(status="ok",
                              input_vector_sha256=sha(vector.tobytes()), input_is_all_zero=not vector.any(),
                              map_min=float(image.min()), map_max=float(image.max()), map_mean=float(image.mean()),
                              map_sha256=sha((folder/"map.npz").read_bytes()))
            except Exception:
                failed += 1
                record.update(status="failed", error=traceback.format_exc())
            record.update(wall_seconds=perf_counter()-started, target_setup_seconds=setup_seconds,
                          notes="wall_seconds covers the input vector, the forward pass, the release's conversion "
                                "and the map write; for April also the transmitter's checkpoint read and hash "
                                "check. target_setup_seconds is the pickle read, its hash check and the release "
                                "setup (for October the checkpoint too), shared by the target's cases. Imports are "
                                "in neither. One CPU thread, one process per release. The map is the release's "
                                "float32 output stored as float64, with no clamp added here.")
            (folder/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
            print(case, record["status"], *(f"{record[key]:.4f}" for key in ("map_min", "map_max") if key in record),
                  f"{record['wall_seconds']:.2f} s", flush=True)
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--release", choices=tuple(RELEASES), required=True)
    parser.add_argument("--output", type=Path, required=True, help="maps go to OUTPUT/<method>/<case>/")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry", action="store_true", help="every input vector is zeros; the measured rows stay closed")
    mode.add_argument("--release-rows", action="store_true", help="the pickle's measured rows; needs --freeze")
    parser.add_argument("--freeze", type=Path, help='JSON file that says "frozen": true')
    parser.add_argument("--targets", nargs="+", choices=tuple(TARGETS), help="default: every target of the release")
    args = parser.parse_args()
    release = RELEASES[args.release]
    missing = [target for target in args.targets or () if target not in release["targets"]]
    if missing:
        parser.error(f"The {args.release} release has no one-transmitter network for {missing}.")
    if args.dry and args.freeze is not None:
        parser.error("--freeze goes with --release-rows.")
    if args.release_rows and args.freeze is None:
        parser.error("--release-rows needs --freeze PATH.")
    freeze = None
    if args.release_rows:                           # checked before any pickle is opened
        freeze = dict(file=str(args.freeze), sha256=require_freeze(args.freeze))
    if os.path.realpath(sys.executable) != os.path.realpath(PYTHON[args.release]):
        parser.error(f"Run the {args.release} release with {PYTHON[args.release]}.")
    targets = list(dict.fromkeys(args.targets or release["targets"]))
    return int(bool(run(release, targets, args.output, "release_rows" if args.release_rows else "dry", freeze)))


if __name__ == "__main__":
    sys.exit(main())
