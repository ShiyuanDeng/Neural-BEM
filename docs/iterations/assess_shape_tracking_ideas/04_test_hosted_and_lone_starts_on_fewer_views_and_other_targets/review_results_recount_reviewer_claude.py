"""reviewer-claude, 20 December 2026: independent recount of activity 04's results. No fit, no forward solve.

Reads the raw records, maps and saved accepted states of results/multiple_interfaces/2026-12-20_test_start_topologies/,
activity 02's records it points to, activity 37's saved maps and scenes, and the row grids. It shares no code with
report_candidates.py: curves, the densest-body rule, image error, area errors, the registered reading, the misfit,
the choice rule, the Part A rules and every count are written again here from the plan's definitions. The one solver
function used is activity 37's geometry check (endpoint_bounds), to check "no returned scene failed the geometry check".

    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/review_results_recount_reviewer_claude.py
"""
import glob
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT/"results/multiple_interfaces"
RUN = OUT/"2026-12-20_test_start_topologies"
A02 = OUT/"2026-12-20_join_measured_views"
SAVED = OUT/"2026-12-02_test_measured_fresnel_targets"
VIEWS = dict(FoamDielInt=8, FoamDielExt=8, FoamTwinDiel=18)
FOAM, ROD_IN, ROD_OUT = (0., 0., .040, 1.45), (-.005, 0., .0155, 3.), (-.0555, 0., .0155, 3.)
TRUTH = dict(FoamDielInt=(FOAM, ROD_IN), FoamDielExt=(FOAM, ROD_OUT), FoamTwinDiel=(FOAM, ROD_IN, ROD_OUT))
LOW, HIGH, TIE = 1., 3.2, 1e-6
CANDIDATES = ("own", "lone", "hosted", "two", "hosted_two", "two_hosted")
ARMS = ("host_1view", "host_2views", "host_4views", "lone_2views")
row0 = np.load(SAVED/"inputs/FoamDielInt_tx01.npz")
X, Y = np.meshgrid(row0["grid_x_m"], row0["grid_y_m"], indexing="xy")


def say(*parts):
    print(*parts, flush=True)


def spread(values, digits=3):
    values = np.asarray(values, float)
    return f"{values.mean():.{digits}f} [{values.min():.{digits}f}, {values.max():.{digits}f}]"


def walls(scene):
    out = []
    for interface in scene["interfaces"]:
        c = np.array(interface["coefficients"]["real"])+1j*np.array(interface["coefficients"]["imag"])
        band = len(c)//2
        t = np.linspace(0, 2*np.pi, 2048, endpoint=False)
        z = np.exp(1j*np.outer(t, np.arange(-band, band+1)))@c
        area = .5*abs(np.sum(z.real*np.roll(z.imag, -1)-np.roll(z.real, -1)*z.imag))
        out.append(dict(centre=np.array([c[band].real, c[band].imag]), radius=np.sqrt(area/np.pi),
                        eps=scene["materials"][scene["regions"][interface["inside"]]], nested=interface["outside"] != scene["exterior"]))
    return out


def densest(ws):
    top = max(w["eps"] for w in ws)
    return max((w for w in ws if w["eps"] >= top-TIE), key=lambda w: w["radius"])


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
    out = {}
    for name, (true, found) in dict(strongest=(c >= .5*peak, f >= .5*peak), whole=(c > 0, f >= .5*weak)).items():
        out[name] = float(((true & ~found).sum()+(found & ~true).sum())/true.sum())
    return out


def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def returned_misfit(record):
    m = record["relative_misfit_by_view"]
    return m["start"] if record["kept"] == "start" else m["offered"]


GEOMETRY = {}


def geometry_ok(target, scene):
    from bem_inverse import single_view as SV
    from bem_inverse.inclusion_geometry import endpoint_bounds
    from bem_inverse.region_scene import RegionScene
    k = float(np.load(SAVED/f"inputs/{target}_tx01.npz")["wavenumber_per_m"])
    return bool(endpoint_bounds(RegionScene.from_record(scene), bounds_m=np.array([[-.075, -.075], [.075, .075]]),
                                wavelength_m=2*np.pi/k, resolution=SV.NODES)["ok"])


# ---------------------------------------------------------------- base check
say("== Base check: replays")
for p in sorted(glob.glob(str(RUN/"replay/*/record.json"))):
    r = json.loads(Path(p).read_text())
    say(f"{r['case']}: same={r['same']} exact={r['exact']} saved={r['saved']['stop_reason']}/{r['saved']['work_units']}")

# ---------------------------------------------------------------- slots
say("\n== Slots by kind")
slots = []
for p in sorted(glob.glob(str(RUN/"part_*/*/*/*/record.json"))):
    rec = json.loads(Path(p).read_text())
    slots.append(dict(path=Path(p).parent, rec=rec, part=rec["part"], target=rec["target"], name=rec["name"], view=rec["first_view"],
                      kind=rec.get("kind"), status=rec["status"]))
kinds = {}
for s in slots:
    kinds.setdefault((s["part"], s["target"]), {}).setdefault(s["status"], 0)
    kinds[(s["part"], s["target"])][s["status"]] += 1
for key, value in kinds.items():
    say(key, value)
say(f"fits run with status ok: {sum(s['status'] == 'ok' for s in slots)}; failed: {sum(s['status'] == 'failed' for s in slots)}; "
    f"pointers: {sum(s['status'] == 'pointer' for s in slots)}; no valid start: {sum(s['status'] == 'no_valid_start' for s in slots)}")
for target in VIEWS:
    hosted = [s for s in slots if s["part"] == "part_b" and s["target"] == target and s["name"] == "hosted"]
    say(f"{target}: hosted starts {len(hosted)}, refused {sum(s['status'] == 'no_valid_start' for s in hosted)}")


def fit_record(slot):
    """The record and folder of the fit a slot stands for (a pointer is followed)."""
    if slot["status"] == "pointer":
        folder = OUT/slot["rec"]["points_to"]
        return json.loads((folder/"record.json").read_text()), folder
    return slot["rec"], slot["path"]


def scored(slot):
    rec, folder = fit_record(slot)
    image = np.load(folder/"map.npz")["relative_permittivity"]
    ws = walls(rec["scene"])
    out = dict(rec=rec, folder=folder, image=image, ws=ws, ie=image_error(image, slot["target"]), walls=len(rec["scene"]["interfaces"]),
               misfit=rms(returned_misfit(rec)), fitted=rms([returned_misfit(rec)[v-1] for v in rec["views"]]), views=rec["views"])
    if slot["target"] == "FoamDielInt":
        d = densest(ws)
        out.update(off=1e3*np.linalg.norm(d["centre"]-np.array(ROD_IN[:2])), r=1e3*d["radius"], eps=d["eps"])
    return out


# ---------------------------------------------------------------- Part A
say("\n== Part A, every fit")
partA = {}
for arm in ARMS:
    partA[arm] = []
    for s in sorted((s for s in slots if s["part"] == "part_a" and s["name"] == arm), key=lambda s: s["view"]):
        f = scored(s)
        acc = json.loads((s["path"]/"receipts/accepted.json").read_text())
        warm = [a for a in acc if a["stage"] == "warmup_real"]
        saved_arm = "rod_in_host" if arm.startswith("host") else "densest"
        saved = json.loads((A02/saved_arm/f"{saved_arm}_tx{s['view']:02d}"/"receipts/accepted.json").read_text())
        saved_warm = [a for a in saved if a["stage"] == "warmup_real"]
        repeats = [a["loss"] for a in warm] == [a["loss"] for a in saved_warm]
        wd = densest(walls(warm[-1]["scene"]))
        f.update(view=s["view"], warm_off=1e3*np.linalg.norm(wd["centre"]-np.array(ROD_IN[:2])), repeats=repeats,
                 stop=s["rec"]["stop_reason"], kept=s["rec"]["kept"], stages=[(x["stage"], x["reason"]) for x in s["rec"]["stages"]],
                 work=s["rec"]["work_units"], cap=s["rec"]["settings"]["max_work"])
        partA[arm].append(f)
        say(f"{arm:12s} view {s['view']}: warm-up off {f['warm_off']:.1f} -> end off {f['off']:.1f} mm, r {f['r']:.1f}, eps {f['eps']:.2f}, "
            f"image {f['ie']:.3f}, misfit on its rows {f['fitted']:.3f}, all rows {f['misfit']:.3f} | warm-up repeats activity 02: {repeats} | "
            f"stop {f['stop']} kept {f['kept']} work {f['work']}/{f['cap']} stages {f['stages']}")
say("\n== Part A, rules")
for arm, F in partA.items():
    inside = [f["view"] for f in F if f["off"] <= 3.]
    ie = np.mean([f["ie"] for f in F])
    line, bar = len(F) == 8 and len(inside) >= 6, ie <= .373
    back = [v for v in (3, 4, 7) if v in inside]
    placed = [f["ie"] for f in F if f["off"] <= 3.]
    if arm == "host_1view":
        reading = "the host alone does it" if line and bar else "joining is needed"
    elif arm in ("host_2views", "host_4views"):
        reading = "enough" if line and bar and len(back) == 3 else "not enough by the rule"
    else:
        reading = "two views fix the range of a lone body" if line else "not shown"
    say(f"{arm:12s} within 3 mm {len(inside)} of {len(F)} (views {inside}); mean image error {ie:.3f}; line {line}; bar {bar}; brought back {back}; "
        f"image error where placed {min(placed):.3f} to {max(placed):.3f}; warm-ups repeat {sum(f['repeats'] for f in F)} of {len(F)} -> {reading}")
f1 = partA["host_1view"]
five = [f for f in f1 if f["view"] in (1, 2, 5, 6, 8)]
say(f"host_1view on the five starts the warm-up placed: end off {spread([f['off'] for f in five], 1)}, image error {spread([f['ie'] for f in five])}")
lone = partA["lone_2views"]
say("lone_2views end states: " + "; ".join(f"view {f['view']}: off {f['off']:.1f} r {f['r']:.1f} eps {f['eps']:.2f}" for f in lone))

# ---------------------------------------------------------------- Part B
say("\n== Part B")
bars = dict(FoamDielInt=.566, FoamDielExt=.770, FoamTwinDiel=.810)
for target, count in VIEWS.items():
    seen, scenes = set(), []
    mine = [s for s in slots if s["part"] == "part_b" and s["target"] == target]
    for s in mine:
        if s["status"] not in ("ok", "pointer"):
            continue
        f = scored(s)
        key = str(f["folder"])
        if key in seen:
            continue
        seen.add(key)
        assert len(f["rec"]["relative_misfit_by_view"]["start"]) == count and len(f["views"]) == count, (target, s["name"], s["view"])
        f.update(name=s["name"], view=s["view"], geometry=geometry_ok(target, f["rec"]["scene"]))
        scenes.append(f)
    allowed = [f for f in scenes if f["geometry"]]
    lowest = min(allowed, key=lambda f: f["misfit"])
    chosen = min((f for f in allowed if f["misfit"] <= 1.05*lowest["misfit"]), key=lambda f: (f["walls"], f["misfit"]))
    oracle = min(scenes, key=lambda f: f["ie"])
    ae = area_errors(chosen["image"], target)
    say(f"{target}: {len(scenes)} returned scenes, {len(scenes)-len(allowed)} fail the geometry check")
    say(f"  lowest misfit: {lowest['name']} view {lowest['view']}, walls {lowest['walls']}, misfit {lowest['misfit']:.4f}, image {lowest['ie']:.3f}")
    say(f"  inside the 5% guard (misfit <= {1.05*lowest['misfit']:.4f}): " + "; ".join(
        f"{f['name']} v{f['view']} w{f['walls']} m{f['misfit']:.4f} ie{f['ie']:.3f}" for f in sorted(allowed, key=lambda f: f['misfit'])
        if f["misfit"] <= 1.05*lowest["misfit"]))
    say(f"  chosen: {chosen['name']} view {chosen['view']}, walls {chosen['walls']}, misfit {chosen['misfit']:.4f}, image {chosen['ie']:.3f}, "
        f"registered {registered(chosen['image'], target):.3f}, area strongest {ae['strongest']:.3f} whole {ae['whole']:.3f}")
    say(f"  oracle: {oracle['name']} view {oracle['view']}, image {oracle['ie']:.3f}, misfit {oracle['misfit']:.4f}")
    say(f"  picks well (<= oracle + 0.02): {chosen['ie'] <= oracle['ie']+.02}; helps (< {bars[target]}): {chosen['ie'] < bars[target]}")
    say(f"  without the guard (lowest misfit alone): image {lowest['ie']:.3f}; picks well {lowest['ie'] <= oracle['ie']+.02}; "
        f"helps {lowest['ie'] < bars[target]}")
    for name in CANDIDATES:
        F = [f for f in scenes if f["name"] == name]
        cand = [s for s in mine if s["name"] == name]
        if F:
            b = min(F, key=lambda f: f["misfit"])
            say(f"  {name:11s} fits {len(F)} (slots {len(cand)}, refused {sum(s['status'] == 'no_valid_start' for s in cand)}): "
                f"lowest misfit {b['misfit']:.3f} (view {b['view']}) image {b['ie']:.3f}; image range {min(f['ie'] for f in F):.3f} to {max(f['ie'] for f in F):.3f}")
        else:
            say(f"  {name:11s} no fit (slots {len(cand)}, refused {sum(s['status'] == 'no_valid_start' for s in cand)})")
    say("  rank by misfit (first 8): " + "; ".join(f"{f['name']} v{f['view']} w{f['walls']} m{f['misfit']:.3f} ie{f['ie']:.3f}"
                                                   for f in sorted(scenes, key=lambda f: f["misfit"])[:8]))
    fitted_here = sum(s["status"] == "ok" for s in mine)
    say(f"  starts: fitted in this run {fitted_here}, pointers {sum(s['status'] == 'pointer' for s in mine)}, "
        f"refused {sum(s['status'] == 'no_valid_start' for s in mine)}")
    if target == "FoamDielExt":
        for v in range(1, count+1):
            rec = json.loads((SAVED/f"maps/boundary_fit/{target}_tx{v:02d}/receipts/inference.json").read_text())["scene"]
            if rec is None:
                continue
            ws = walls(rec)
            d = densest(ws)
            say(f"  saved view {v}: densest eps {d['eps']:.3f} r {1e3*d['radius']:.1f} mm at ({1e3*d['centre'][0]:.1f}, {1e3*d['centre'][1]:.1f}); "
                f"others " + ", ".join(f"eps {w['eps']:.2f} r {1e3*w['radius']:.1f}" for w in ws if w is not d))

# ---------------------------------------------------------------- bars from saved maps
say("\n== Bars from activity 37's saved maps")
for target, count in VIEWS.items():
    maps = [np.clip(np.load(SAVED/f"maps/boundary_fit/{target}_tx{v:02d}/map.npz")["relative_permittivity"], LOW, HIGH) for v in range(1, count+1)]
    rods = np.ones(X.shape)
    for cx, cy, r, e in TRUTH[target][1:]:
        rods[(X-cx)**2+(Y-cy)**2 < r**2] = e
    line = f"{target}: each view alone {np.mean([image_error(m, target) for m in maps]):.3f}; averaged {image_error(np.mean(maps, axis=0), target):.3f}; " \
           f"rods alone {image_error(rods, target):.3f}"
    for method in ("network_april", "gaugal", "mrcsi", "bim"):
        mm = [np.clip(np.load(SAVED/f"maps/{method}/{target}_tx{v:02d}/map.npz")["relative_permittivity"], LOW, HIGH) for v in range(1, count+1)]
        line += f"; {method} {np.mean([image_error(m, target) for m in mm]):.3f}/{image_error(np.mean(mm, axis=0), target):.3f}"
    say(line)

# ---------------------------------------------------------------- timing
say("\n== Timing")
secs = [s["rec"]["wall_seconds"] for s in slots if s["status"] == "ok"]
eighteen = [s["rec"]["wall_seconds"] for s in slots if s["status"] == "ok" and s["target"] == "FoamTwinDiel"]
say(f"fits {len(secs)}, sum {sum(secs):.0f} s; 18-row fits {min(eighteen):.0f} to {max(eighteen):.0f} s")
say((RUN/"launch.state").read_text())
