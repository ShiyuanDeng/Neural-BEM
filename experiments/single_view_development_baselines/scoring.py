"""Independent, development-only scoring of a published two-condition method freeze."""
import argparse
from functools import lru_cache
import importlib.util
import json
import os
from pathlib import Path
from time import perf_counter_ns

for key in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
from scipy import ndimage
from classical_geometry import NativeOperator
from classical_io import CASES, CONDITIONS, NEW, OLD, ROOT, file_sha, observation, sha, write_json
from scoring_freezes import ARMS, ARM_SETS, endpoints, image_for, revision

METRICS = Path("/home/drdeng/Gau-Gal/src/gaugal/paper2d/metrics.py")
spec = importlib.util.spec_from_file_location("retained_release_metrics", METRICS)
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)
release.torch.set_num_threads(1)
SCORES = NEW/"scores"
INPUTS = OLD/"inputs"


def relative_error(prediction, target):
    denominator = np.linalg.norm(target)
    if denominator == 0:
        raise ValueError("Zero denominator in development metric")
    return float(np.linalg.norm(prediction-target)/denominator)


def support(image):
    contrast = image-1.
    return contrast > max(0., 0.5*contrast.max())


@lru_cache(maxsize=1)
def truth_for(case):
    if case not in CASES:
        raise ValueError("Scoring is confined to the 16 development cases")
    path = OLD/"truth_scoring_only/development"/f"{case}.npz"
    with np.load(path,allow_pickle=False) as z:
        assert str(z["case_id"]) == case
        truth, field, sources = z["relative_permittivity"], z["scattered_all_transmitters"], z["sources_m"]
        release_hash = str(z["release_sha256"])
    assert truth.shape==(64,64) and field.shape==(32,16) and sources.shape==(16,2)
    return truth, field, sources, release_hash, file_sha(path)


def score_clipped_image(image, seconds):
    low, high = 1., 1.5
    start = perf_counter_ns()
    clipped = np.clip(image, low, high)
    elapsed = (perf_counter_ns()-start)*1e-9
    return clipped, dict(postprocess="numpy.clip to the public [1, 1.5] interval",
                         source_wall_seconds=seconds, postprocess_seconds=elapsed,
                         below_lower_pixels=int(np.count_nonzero(image<low)),
                         above_upper_pixels=int(np.count_nonzero(image>high)),
                         scored_f64le_map_sha256=sha(clipped.astype("<f8",copy=False).tobytes()))


def run(method, ref, clip=False, noisy_ref=None):
    if clip and method not in ("april","october"):
        raise ValueError("Postprocessing was planned for the two learned comparators")
    label = method+"_clipped" if clip else method
    out = SCORES/"activity08" if clip or method=="v3" else SCORES
    ref = revision(ref)
    refs = {CONDITIONS[0]:ref, CONDITIONS[1]:revision(noisy_ref) if noisy_ref else ref}
    rows, checks, manifests = [], [], {}
    frozen = {}
    for condition in CONDITIONS:
        frozen[condition], manifests[condition] = endpoints(method, condition, refs[condition])
    for case in CASES:
        truth, field, sources, archive_hash, truth_hash = truth_for(case)
        obs, _ = observation("development", case)
        assert np.array_equal(sources[:1],obs["sources_m"]) and str(obs["release_sha256"])==archive_hash
        assert np.array_equal(obs["scattered"],field[:,0])
        operator = NativeOperator(obs, sources)
        predicted_truth = operator.predict(truth-1.)[1]
        check = dict(case=case, truth_npz_sha256=truth_hash,
                     tx0=relative_error(predicted_truth[:,0],field[:,0]),
                     unseen15=relative_error(predicted_truth[:,1:],field[:,1:]),
                     worst_tx=max(relative_error(a,b) for a,b in zip(predicted_truth.T,field.T)))
        checks.append(check)
        if check["worst_tx"] > 1e-4:
            raise ValueError(f"Forward convention check failed for {case}: {check}")
        fields = {}
        for condition in CONDITIONS:
            obs, obs_hash = observation(condition,case)
            groups = ARM_SETS.get(method,(method,))
            for arm in groups:
                record = frozen[condition][case,arm]
                image, costs = image_for(case,record,obs_hash)
                seconds = record["wall_seconds"]
                post = {}
                if clip:
                    image, post = score_clipped_image(image,seconds)
                    seconds += post["postprocess_seconds"]
                key = image.tobytes()
                if key not in fields:
                    fields[key] = operator.predict(image-1.)[1]
                pred = fields[key]
                tp, pp = support(truth), support(image)
                release_metrics = release.single_tx_metrics(image,truth)
                truth_count, pred_count = int(ndimage.label(tp)[1]), int(ndimage.label(pp)[1])
                rows.append(dict(case=case, condition=condition, method=(f"{method}_{arm}" if method in ARM_SETS else label),
                    input_sha256=obs_hash, prediction_sha256=record["sha256"], failed=record["failed"],
                    reconstruction_status=record["status"], wall_seconds=seconds, **costs, **post,
                    map_min=float(image.min()), map_max=float(image.max()), background_only=bool(np.all(image==1.)),
                    contrast_error=relative_error(image-1.,truth-1.),
                    field_measured=relative_error(pred[:,0],obs["scattered"]),
                    field_tx0_clean=relative_error(pred[:,0],field[:,0]),
                    field_unseen15=relative_error(pred[:,1:],field[:,1:]),
                    true_components=truth_count, predicted_components=pred_count,
                    excess_components=max(0,pred_count-truth_count), missed_components=max(0,truth_count-pred_count),
                    support_iou=float(np.sum(tp&pp)/np.sum(tp|pp)), interface_count=record["interface_count"],
                    **{"release_"+k:v for k,v in release_metrics.items()}))
    parity = None
    if method=="v1":
        first = json.loads((OLD/"scores/development_v1_first_four_preliminary.json").read_bytes())["rows"]
        by_key = {(r["case"],r["method"]):r for r in rows if r["condition"]=="development"}
        assert {(r["case_id"],r["arm"]) for r in first}=={(c,a) for c in CASES[:4] for a in ARMS}
        metrics = ("contrast_error","release_rrmse","release_psnr","release_ssim")
        parity = {k:max(abs(by_key[r["case_id"],"v1_"+r["arm"]][k]-r[k]) for r in first) for k in metrics}
        if max(parity.values())>1e-10:
            raise ValueError(f"First-four score mismatch: {parity}")
    out.mkdir(exist_ok=True,parents=True)
    files = [Path(__file__), Path(__file__).with_name("scoring_freezes.py"), Path(__file__).with_name("classical_io.py"),
             Path(__file__).with_name("classical_geometry.py"), ROOT/"2D-MOM-ESI/src/mom_esi/solver.py", METRICS]
    write_json(out/f"{label}.json",dict(manifests=manifests, source_sha256={str(p):file_sha(p) for p in files},
        first_four_max_abs_difference=parity, truth_forward=checks, rows=rows))
    print(method,len(rows),max(r["worst_tx"] for r in checks),parity,flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method",choices=(*ARM_SETS,"classical","april","october"))
    parser.add_argument("--freeze-commit",help="Published tree containing both cohort manifests")
    parser.add_argument("--noise-freeze-commit",help="Exact published noisy-only freeze commit, when provided")
    parser.add_argument("--clip-to-public-range",action="store_true")
    args = parser.parse_args()
    if args.method in ("v2","v3") and not args.freeze_commit:
        parser.error("This version requires its owner-published freeze commit")
    run(args.method,args.freeze_commit or "origin/organised",args.clip_to_public_range,args.noise_freeze_commit)
