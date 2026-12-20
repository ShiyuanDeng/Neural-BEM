"""reviewer-claude, 20 December 2026: independent recount of activity 05's results. No fit, no forward solve, no export.

Reads the raw records and maps of results/multiple_interfaces/2026-12-20_test_unopened_frequencies/ (each file checked
against the freeze of the maps first), the comparators' timing records, and git's own history. It shares no code with
score_unopened.py: the truth circles, image error, registered image error, both area errors, the misfit, the choice,
the oracle and every reading rule are written again here from the plan. The one solver function used is activity 37's
geometry check (endpoint_bounds), to test "no returned scene failed the geometry check".

    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/05_test_the_frozen_joined_fit_on_unopened_frequencies/review_results_recount_reviewer_claude.py
"""
import glob
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT/"results/multiple_interfaces"
RUN = OUT/"2026-12-20_test_unopened_frequencies"
TIMING = OUT/"2026-12-20_test_unopened_frequencies_throwaway/comparator_timing"
FOAM, ROD_IN, ROD_OUT = (0., 0., .040, 1.45), (-.005, 0., .0155, 3.), (-.0555, 0., .0155, 3.)
TRUTH = dict(FoamDielInt=(FOAM, ROD_IN), FoamDielExt=(FOAM, ROD_OUT))
BLOCKS = [("FoamDielInt", 4), ("FoamDielInt", 6), ("FoamDielExt", 4), ("FoamDielExt", 6)]
LOW, HIGH = 1., 3.2
row0 = np.load(RUN/"inputs/4GHz/FoamDielInt_tx01.npz")
X, Y = np.meshgrid(row0["grid_x_m"], row0["grid_y_m"], indexing="xy")
FROZEN = json.loads((RUN/"maps_freeze.json").read_text())["files"]


def say(*parts):
    print(*parts, flush=True)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def frozen(path):
    """Load a file only after checking it against the freeze of the maps."""
    rel = str(Path(path).relative_to(RUN))
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == FROZEN[rel], rel
    return path


def truth(target, shift=(0., 0.)):
    image = np.ones(X.shape)
    for cx, cy, r, e in TRUTH[target]:
        image[(X-cx-shift[0])**2+(Y-cy-shift[1])**2 < r**2] = e
    return image


def image_error(image, target, t=None):
    base = truth(target)
    return float(np.linalg.norm(np.clip(image, LOW, HIGH)-(base if t is None else t))/np.linalg.norm(base-1.))


def registered(image, target):
    steps = .0005*np.arange(-10, 11)
    return min(image_error(image, target, truth(target, (dx, dy))) for dx in steps for dy in steps)


def area_errors(image, target):
    image, t = np.clip(image, LOW, HIGH), truth(target)
    c, f = t-1., image-1.
    peak, weak = c.max(), c[c > 0].min()
    out = []
    for true, found in ((c >= .5*peak, f >= .5*peak), (c > 0, f >= .5*weak)):
        out.append(float(((true & ~found).sum()+(found & ~true).sum())/true.sum()))
    return out


def load_map(folder):
    return np.load(frozen(Path(folder)/"map.npz"))["relative_permittivity"]


def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def geometry_ok(target, ghz, scene):
    from bem_inverse import single_view as SV
    from bem_inverse.inclusion_geometry import endpoint_bounds
    from bem_inverse.region_scene import RegionScene
    k = float(np.load(RUN/f"inputs/{ghz}GHz/{target}_tx01.npz")["wavenumber_per_m"])
    return bool(endpoint_bounds(RegionScene.from_record(scene), bounds_m=np.array([[-.075, -.075], [.075, .075]]),
                                wavelength_m=2*np.pi/k, resolution=SV.NODES)["ok"])


# ---------------------------------------------------------------- order, from git and the run's own times
say("== Order")
pushes = {}
for line in git("reflog", "show", "--date=iso-strict", "--format=%h %gd %gs", "origin/organised").splitlines():
    sha, ref, *what = line.split()
    pushes.setdefault(sha, ref.split("@{")[1].rstrip("}"))
for label, sha in (("plan with the review applied", "e58cc4d56"), ("plan, comparators step and timing runs", "b78ca85ca"),
                   ("freeze of the code", "85a245b08"), ("freeze of the maps", "e3d828cba"), ("results", "67b00bd3f")):
    say(f"{label} {sha}: committed {git('show', '-s', '--format=%cI', sha)}, origin/organised updated by push {pushes.get(sha, '?')}")
freeze = json.loads((RUN/"freeze.json").read_text())
blocks = json.loads((RUN/"blocks.json").read_text())
say(f"freeze.json written {freeze['utc']}; in commit {git('log', '--format=%h', '--diff-filter=A', '--', str(RUN/'freeze.json'))}")
say("launch.state: " + " | ".join((RUN/"launch.state").read_text().split("\n")[:2]))
for name, b in blocks["blocks"].items():
    e = b["export"]
    say(f"export {name}: {e['utc']}, parsed {e['scattered_values_parsed']} (rows expected {e['checks']['rows_expected']}), status {b['status']}")
say(f"code changed since the freeze (experiments/, solvers/): {git('diff', '--stat', '85a245b08', 'HEAD', '--', 'experiments', 'solvers') or 'nothing'}")
code_ok = all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest() == h for p, h in freeze["code_sha256"].items())
say(f"the 21 frozen code files match today's files: {code_ok}")
scores = json.loads((RUN/"scores.json").read_text())
say(f"scores.json names the freeze of the maps {scores['maps_freeze_sha256'][:12]}; maps_freeze.json hashes to "
    f"{hashlib.sha256((RUN/'maps_freeze.json').read_bytes()).hexdigest()[:12]}; first committed in "
    f"{git('log', '--format=%h', '--diff-filter=A', '--', str(RUN/'scores.json'))}")
say(f"files under the freeze of the maps: {len(FROZEN)}; every file read below is checked against it")

# ---------------------------------------------------------------- our fits
say("\n== Our fits")
singles = sorted(glob.glob(str(RUN/"single_view/*/boundary_fit/*/record.json")))
status = {}
for p in singles:
    r = json.loads(Path(frozen(p)).read_text())
    status[r["status"]] = status.get(r["status"], 0)+1
say(f"single-view fits: {len(singles)} records, status {status}")
out = {}
for target, ghz in BLOCKS:
    block = f"{target}_{ghz}GHz"
    records = [(Path(p).parent, json.loads(Path(frozen(p)).read_text()))
               for p in sorted(glob.glob(str(RUN/f"joined/{ghz}GHz/part_b/{target}/*/*/record.json")))]
    kinds = {}
    for _, r in records:
        kinds[r["status"]] = kinds.get(r["status"], 0)+1
    scenes = []
    for folder, r in records:
        if r["status"] != "ok":
            continue
        m = r["relative_misfit_by_view"]["start" if r["kept"] == "start" else "offered"]
        image = load_map(folder)
        scenes.append(dict(name=r["name"], view=r["first_view"], walls=len(r["scene"]["interfaces"]), misfit=rms(m), kept=r["kept"],
                           image=image, ie=image_error(image, target), geometry=geometry_ok(target, ghz, r["scene"]), rows=len(m)))
    allowed = [s for s in scenes if s["geometry"]]
    lowest = min(allowed, key=lambda s: s["misfit"])
    chosen = min((s for s in allowed if s["misfit"] <= 1.05*lowest["misfit"]), key=lambda s: (s["walls"], s["misfit"]))
    oracle = min(scenes, key=lambda s: s["ie"])
    views = len(glob.glob(str(RUN/f"single_view/{ghz}GHz/boundary_fit/{target}_tx*/record.json")))
    alone = [load_map(RUN/f"single_view/{ghz}GHz/boundary_fit/{target}_tx{v:02d}") for v in range(1, views+1)]
    each = float(np.mean([image_error(a, target) for a in alone]))
    averaged = image_error(np.mean([np.clip(a, LOW, HIGH) for a in alone], axis=0), target)
    comp = {}
    for method in ("mrcsi", "bim", "gaugal"):
        folder = RUN/f"comparators/{ghz}GHz/{method}/{target}"
        rec = json.loads(Path(frozen(folder/"record.json")).read_text())
        image = load_map(folder)
        residual = dict(mrcsi=rec.get("data_residual"), gaugal=rec.get("relative_data_residual"),
                        bim=(rec.get("relative_residual_per_update") or [None])[-1])[method]
        comp[method] = dict(status=rec["status"], ie=image_error(image, target), reg=registered(image, target), area=area_errors(image, target),
                            residual=residual, seconds=rec["wall_seconds"], range=rec.get("map_range"), label=rec.get("label"))
    out[block] = dict(target=target, ghz=ghz, chosen=chosen, lowest=lowest, oracle=oracle, comp=comp, each=each, averaged=averaged)
    say(f"{block}: slots {kinds}; returned scenes {len(scenes)}, all with {set(s['rows'] for s in scenes)} rows; "
        f"failing the geometry check {len(scenes)-len(allowed)}")
    say(f"  chosen {chosen['name']} view {chosen['view']}, walls {chosen['walls']}, kept {chosen['kept']}, misfit {chosen['misfit']:.4f}, "
        f"image {chosen['ie']:.3f}, registered {registered(chosen['image'], target):.3f}, area dense/whole "
        + ", ".join(f"{a:.3f}" for a in area_errors(chosen["image"], target)))
    say(f"  lowest misfit is the chosen scene: {lowest is chosen}; inside the 5% guard: " + "; ".join(
        f"{s['name']} v{s['view']} w{s['walls']} m{s['misfit']:.4f} ie{s['ie']:.3f}" for s in sorted(allowed, key=lambda s: s["misfit"])
        if s["misfit"] <= 1.05*lowest["misfit"]))
    say(f"  oracle {oracle['name']} view {oracle['view']}, image {oracle['ie']:.3f} (misfit {oracle['misfit']:.4f}); chosen is "
        f"{chosen['ie']-oracle['ie']:.4f} above it")
    say(f"  single views: each alone {each:.3f}, averaged {averaged:.3f}; chosen below the averaged maps: {chosen['ie'] < averaged}")
    for method, c in comp.items():
        say(f"  {method:6s} {c['status']}: image {c['ie']:.3f}, registered {c['reg']:.3f}, area dense/whole {c['area'][0]:.3f}, {c['area'][1]:.3f}; "
            f"own residual {c['residual']:.3f}; {c['seconds']:.0f} s; map range {np.round(c['range'], 3).tolist()}"
            + (f"; label: {c['label']}" if c["label"] else ""))

# ---------------------------------------------------------------- readings
say("\n== Readings, by the plan's rules")
nested = {g: out[f"FoamDielInt_{g}GHz"]["chosen"] for g in (4, 6)}
explained = {b: o["chosen"]["misfit"] <= .15 for b, o in out.items()}
recovers = {g: nested[g]["ie"] <= .373 for g in (4, 6)}
say(f"explained: {explained}")
say(f"recovers (<= 0.373): {recovers}; replicates: {all(recovers.values())}")
say("picks well (<= oracle + 0.02): " + ", ".join(f"{b} {o['chosen']['ie'] <= o['oracle']['ie']+.02}" for b, o in out.items()))
for g in (4, 6):
    block = f"FoamDielExt_{g}GHz"
    reading = ("the misfit warns" if not explained[block] else "no warning") if explained[f"FoamDielInt_{g}GHz"] else "line not confirmed"
    say(f"{block}: {reading}")
for target in ("FoamDielInt", "FoamDielExt"):
    ours_ahead, ahead = [], {"mrcsi": [], "bim": []}
    for g in (4, 6):
        o = out[f"{target}_{g}GHz"]
        counts = o["comp"]["mrcsi"]["status"] == "ok" and o["comp"]["bim"]["status"] == "ok"
        assert counts
        ours = o["chosen"]["ie"]
        ours_ahead.append(ours < o["comp"]["mrcsi"]["ie"] and ours < o["comp"]["bim"]["ie"])
        for m in ahead:
            ahead[m].append(o["comp"][m]["ie"] < ours)
        say(f"  {target} {g} GHz: ours {ours:.3f}; MR-CSI {o['comp']['mrcsi']['ie']:.3f} (ours minus MR-CSI {ours-o['comp']['mrcsi']['ie']:+.3f}); "
            f"BIM {o['comp']['bim']['ie']:.3f} (BIM minus ours {o['comp']['bim']['ie']-ours:+.3f})")
    reading = "ours leads" if all(ours_ahead) else next((f"the comparator leads: {m}" for m, a in ahead.items() if all(a)), "no lead")
    say(f"{target}: {reading}")

# ---------------------------------------------------------------- counts and the left-out block
say("\n== Counts")
fits = sum(b.get("single_view_fits", 0) for b in blocks["blocks"].values())+sum(b.get("joined_fits", 0) for b in blocks["blocks"].values())
say(f"spent by blocks.json: {blocks['spent']}; single-view + joined fits listed: {fits}; left {150-blocks['spent']}")
tw = blocks["blocks"]["FoamTwinDiel_4GHz"]
say(f"FoamTwinDiel_4GHz: {tw['status']}; single-view fits {tw['single_view_fits']}; slots {tw['slots']}; reason: {tw['reason']}")
spent_before = 150-(150-blocks["spent"])-tw["single_view_fits"]
say(f"spent before its export {spent_before}, left {150-spent_before}: its least cost 18 fits that, its listed cost "
    f"{tw['single_view_fits']+tw['slots']['fit']} does not")
tw_frozen = [p for p in FROZEN if "TwinDiel" in p]
say(f"FoamTwinDiel files under the freeze of the maps: {len(tw_frozen)}; FoamTwinDiel in scores.json: {'FoamTwinDiel' in json.dumps(scores['blocks'])}; "
    f"single-view scenes on disk: {len(glob.glob(str(RUN/'single_view/4GHz/boundary_fit/FoamTwinDiel_tx*/map.npz')))}")
comps = [json.loads(Path(p).read_text())["status"] for p in glob.glob(str(RUN/"comparators/*/*/*/record.json"))]
say(f"comparator runs: {len(comps)}, status {set(comps)}")

# ---------------------------------------------------------------- timing runs on the opened 5 GHz rows
say("\n== Timing runs on the opened 5 GHz rows of FoamDielInt")
code = freeze["code_sha256"]
for method in ("mrcsi", "bim", "gaugal"):
    r = json.loads((TIMING/f"{method}_FoamDielInt_5GHz/record.json").read_text())
    same = {Path(k).name: v == code.get(k) for k, v in r.get("source_sha256", {}).items() if k in code}
    extra = f"; residual per update {np.round(r['relative_residual_per_update'], 2).tolist()}" if method == "bim" else ""
    say(f"{method}: {r.get('wall_seconds', 0):.0f} s, status {r['status']}, source equal to the frozen file: {same}{extra}")

# ---------------------------------------------------------------- the code each production record names
say("\n== Code named by every production record")
named, differ, commits = 0, [], set()
for p in glob.glob(str(RUN/"single_view/*/boundary_fit/*/record.json"))+glob.glob(str(RUN/"joined/*/part_b/*/*/*/record.json")) \
        + glob.glob(str(RUN/"comparators/*/*/*/record.json")):
    r = json.loads(Path(p).read_text())
    if "source_sha256" not in r:
        continue
    named += 1
    commits.add(r.get("source_commit", "")[:9])
    differ += [(Path(p).relative_to(RUN).as_posix(), k) for k, v in r["source_sha256"].items() if k in code and v != code[k]]
say(f"records naming their source: {named}; files differing from the freeze: {len(differ)} {differ[:3]}; commits named {sorted(commits)}")
for c in sorted(commits):
    say(f"  85a245b08..{c} changes: {git('diff', '--name-only', '85a245b08', c) or 'none'}")
