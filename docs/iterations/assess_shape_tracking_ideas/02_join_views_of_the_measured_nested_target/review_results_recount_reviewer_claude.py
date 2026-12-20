"""reviewer-claude, 20 December 2026: independent recount of the joined-views results. No fit, no forward solve.

Reads only the raw records, maps and replays of results/multiple_interfaces/2026-12-20_join_measured_views/,
activity 37's saved maps and scenes, and the row files' grids. It shares no code with the driver's report.py:
curves, areas, the densest-body rule, rasters, image error, area errors, the registered reading, the endpoint
rule and every aggregate are written again here, from the definitions in the plan and in activity 37's truth.py.

    python docs/iterations/assess_shape_tracking_ideas/02_join_views_of_the_measured_nested_target/review_results_recount_reviewer_claude.py
"""
import glob
import hashlib
import json
from pathlib import Path

import numpy as np
from matplotlib.path import Path as Polygon

ROOT = Path(__file__).resolve().parents[4]
RUN = ROOT/"results/multiple_interfaces/2026-12-20_join_measured_views"
SAVED = ROOT/"results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets"
ARMS = ("one", "two", "four", "eight", "densest", "rod_in_host")
FOAM, ROD = (0., 0., .040, 1.45), (-.005, 0., .0155, 3.)        # published circles, metres
LOW, HIGH, TIE, LINE = 1., 3.2, 1e-6, 3.                         # range, tie, the 3 mm line
row = np.load(SAVED/"inputs/FoamDielInt_tx01.npz")
X, Y = np.meshgrid(row["grid_x_m"], row["grid_y_m"], indexing="xy")
POINTS = np.c_[X.ravel(), Y.ravel()]


def curve(interface, count=2048):
    """Points of a wall: z(t) = sum over modes -B..B of c_k exp(i k t)."""
    c = np.array(interface["coefficients"]["real"])+1j*np.array(interface["coefficients"]["imag"])
    band = len(c)//2
    t = np.linspace(0, 2*np.pi, count, endpoint=False)
    return np.exp(1j*np.outer(t, np.arange(-band, band+1)))@c, c[band]


def area(z):
    return .5*abs(np.sum(z.real*np.roll(z.imag, -1)-np.roll(z.real, -1)*z.imag))


def walls(scene):
    """Each wall: points, centre (mode 0), area radius, permittivity inside, nested or not."""
    out = []
    for interface in scene["interfaces"]:
        z, c0 = curve(interface)
        out.append(dict(id=interface["id"], z=z, centre=np.array([c0.real, c0.imag]), radius=np.sqrt(area(z)/np.pi),
                        eps=scene["materials"][scene["regions"][interface["inside"]]], nested=interface["outside"] != scene["exterior"],
                        inside=interface["inside"], outside=interface["outside"]))
    return out


def densest(ws):
    top = max(w["eps"] for w in ws)
    return max((w for w in ws if w["eps"] >= top-TIE), key=lambda w: w["radius"])


def raster_scene(scene):
    """Pixel-centre raster: background 1, each wall's inside region over what it sits in (outer walls first)."""
    image = np.ones(X.shape)
    ws = walls(scene)
    order = sorted(ws, key=lambda w: w["nested"])
    for w in order:
        inside = Polygon(np.c_[w["z"].real, w["z"].imag]).contains_points(POINTS).reshape(X.shape)
        image[inside] = w["eps"]
    return image


def truth(shift=(0., 0.)):
    image = np.ones(X.shape)
    for cx, cy, r, e in (FOAM, ROD):
        image[(X-cx-shift[0])**2+(Y-cy-shift[1])**2 < r**2] = e
    return image


T0 = truth()


def image_error(image, t=T0):
    return float(np.linalg.norm(np.clip(image, LOW, HIGH)-t)/np.linalg.norm(T0-1.))


def registered(image):
    steps = .0005*np.arange(-10, 11)
    return min(image_error(image, truth((dx, dy))) for dx in steps for dy in steps)


def area_errors(image):
    image = np.clip(image, LOW, HIGH)
    c, f = T0-1., image-1.
    peak, weak = c.max(), c[c > 0].min()
    out = {}
    for name, (true, found) in dict(rod=(c >= .5*peak, f >= .5*peak), whole=(c > 0, f >= .5*weak)).items():
        out[name] = ((true & ~found).sum()+(found & ~true).sum())/true.sum()
    return out


def spread(values, digits=3):
    values = np.asarray(values, float)
    return f"{values.mean():.{digits}f} [{values.min():.{digits}f}, {values.max():.{digits}f}]"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def say(*parts):
    print(*parts, flush=True)


# ---------------------------------------------------------------- replays (the base check)
say("== Base check: replays")
reps = [json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(RUN/"replay/*/record.json")))]
for r in reps:
    say(f"view {r['view']}: same={r['same']} exact={r['exact']} saved={r['saved']['stop_reason']}/{r['saved']['work_units']} "
        f"replayed={r['replayed']['stop_reason']}/{r['replayed']['work_units']}")
say(f"replays exact: {sum(r['exact'] for r in reps)} of {len(reps)}")

# ---------------------------------------------------------------- activity 37 single views
say("\n== Activity 37, each view alone (saved maps and scenes)")
single = []
for v in range(1, 9):
    folder = SAVED/f"maps/boundary_fit/FoamDielInt_tx{v:02d}"
    image = np.load(folder/"map.npz")["relative_permittivity"]
    scene = json.loads((folder/"receipts/inference.json").read_text())["scene"]
    ws = walls(scene)
    d = densest(ws)
    single.append(dict(view=v, ie=image_error(image), off=1e3*np.linalg.norm(d["centre"]-np.array(ROD[:2])), image=image,
                       ws=ws, **area_errors(image)))
    say(f"view {v}: bodies {len(ws)}: " + "; ".join(f"eps {w['eps']:.3f} r {1e3*w['radius']:.1f} mm at ({1e3*w['centre'][0]:.1f}, {1e3*w['centre'][1]:.1f})"
                                                    for w in ws) + f" | densest off {single[-1]['off']:.1f} mm, image error {single[-1]['ie']:.3f}, "
        f"raster matches map: {np.mean(raster_scene(scene) == image):.4f}")
say(f"mean image error {spread([s['ie'] for s in single])}; offset {spread([s['off'] for s in single], 1)}; "
    f"rod area {spread([s['rod'] for s in single])}; whole area {spread([s['whole'] for s in single])}")
weak = [w["eps"] for s in single for w in s["ws"] if w["eps"] < 2.]
say(f"weak bodies (eps < 2): {len(weak)} in {sum(any(w['eps'] < 2. for w in s['ws']) for s in single)} scenes, "
    f"range {min(weak):.3f} to {max(weak):.3f}")
dense = [densest(s["ws"])["eps"] for s in single]
say(f"densest-body permittivity over the 8 scenes: {min(dense):.3f} to {max(dense):.3f}")
paper = np.mean([np.clip(s["image"], LOW, HIGH) for s in single], axis=0)
say(f"8 saved maps averaged: image error {image_error(paper):.3f}")

# ---------------------------------------------------------------- comparators, pixel averages
say("\n== Comparators: pixel averages of saved single-view maps")
for method in ("network_april", "gaugal", "mrcsi", "bim"):
    maps = [np.clip(np.load(SAVED/f"maps/{method}/FoamDielInt_tx{v:02d}/map.npz")["relative_permittivity"], LOW, HIGH) for v in range(1, 9)]
    avg = np.mean(maps, axis=0)
    say(f"{method}: each alone {np.mean([image_error(m) for m in maps]):.3f}, averaged {image_error(avg):.3f}, registered {registered(avg):.3f}")

# ---------------------------------------------------------------- every fit
say("\n== Every fit, recounted")
fits = {a: [] for a in ARMS}
for a in ARMS:
    for v in range(1, 9):
        folder = RUN/a/f"{a}_tx{v:02d}"
        rec = json.loads((folder/"record.json").read_text())
        image = np.load(folder/"map.npz")["relative_permittivity"]
        assert sha(folder/"map.npz") == rec["map_sha256"], folder
        ws = walls(rec["scene"])
        d = densest(ws)
        mis = rec["relative_misfit_by_view"]
        returned = mis["start"] if rec["kept"] == "start" else mis["offered"]
        views = rec["views"]
        # The endpoint rule, applied again from the record.
        msq = lambda vals: float(np.mean(np.square([vals[u-1] for u in views])))
        state = rec["offered_state"]
        if rec["stop_reason"] not in ("completed", "TRIAL_SOLVE_CAP"):
            rule = "start"
        elif state is None:
            rule = "start"
        elif not msq(mis["offered"]) < msq(mis["start"]):
            rule = "start"
        else:
            rule = "endpoint" if state["states_refused_after"] == 0 else "earlier"
        match = np.mean(raster_scene(rec["scene"]) == image)
        f = dict(arm=a, view=v, rec=rec, ws=ws, image=image, ie=image_error(image), reg=registered(image),
                 off=1e3*np.linalg.norm(d["centre"]-np.array(ROD[:2])), rod_r=1e3*d["radius"], rod_eps=d["eps"], rod_c=1e3*d["centre"],
                 returned=returned, views=views, fitted_rms=np.sqrt(msq(returned)), start_rms=np.sqrt(msq(mis["start"])),
                 rule_ok=rule == rec["kept"], raster_match=match, stop=rec["stop_reason"], kept=rec["kept"],
                 stages=[(s["stage"], s["reason"]) for s in rec["stages"]], seconds=rec["wall_seconds"],
                 last_geometry=rec["geometry_of_last_state"].get("reason"), **area_errors(image))
        fits[a].append(f)
        say(f"{a:12s} {v}: stop {f['stop']:15s} kept {f['kept']:8s} rule-ok {f['rule_ok']} | image {f['ie']:.3f} reg {f['reg']:.3f} | "
            f"densest off {f['off']:.1f} mm r {f['rod_r']:.1f} eps {f['rod_eps']:.2f} | bodies {len(ws)} | misfit {f['start_rms']:.3f}->{f['fitted_rms']:.3f} | "
            f"raster=map {match:.4f} | stages {f['stages']} | last-state geometry {f['last_geometry']} | {f['seconds']:.1f} s")

# ---------------------------------------------------------------- arm table and rules
say("\n== Arms")
for a in ARMS:
    F = fits[a]
    kept = [sum(f["kept"] == k for f in F) for k in ("endpoint", "earlier", "start")]
    say(f"{a:12s} image {spread([f['ie'] for f in F])} | off {spread([f['off'] for f in F], 1)} | within 3 mm "
        f"{sum(f['off'] <= LINE for f in F)} of 8 | rod area {spread([f['rod'] for f in F])} | whole {spread([f['whole'] for f in F])} | "
        f"fitted rms (per fit) {spread([f['fitted_rms'] for f in F], 2)} | kept {kept[0]}/{kept[1]}/{kept[2]} | reg {spread([f['reg'] for f in F])}")
say(f"rule check: endpoint rule reproduced in {sum(f['rule_ok'] for F in fits.values() for f in F)} of 48 fits")
say(f"raster of the returned scene equals the saved map, worst fraction of pixels: {min(f['raster_match'] for F in fits.values() for f in F):.4f}")
e, t = sum(f["off"] <= LINE for f in fits["eight"]), sum(f["off"] <= LINE for f in fits["two"])
ie8 = np.mean([f["ie"] for f in fits["eight"]])
say(f"range rule: eight {e}/8, two {t}/8 -> {'joining fixes the range' if e >= 6 and t >= 6 else ('balances' if e >= 6 else 'no gain from joining')}")
say(f"eight mean image error {ie8:.4f}: below 0.566 {ie8 < .566}; below 0.475 {ie8 < .475}")
say(f"densest within 3 mm {sum(f['off'] <= LINE for f in fits['densest'])}/8")

# ---------------------------------------------------------------- misfit tables
say("\n== Misfit: pooled over (fit, row) pairs, mean [min, max] of the per-row relative misfit")
own = {f["view"]: f["returned"][f["view"]-1] for f in fits["one"]}
for a in ARMS:
    fitted = [f["returned"][u-1] for f in fits[a] for u in f["views"]]
    held = [f["returned"][u-1] for f in fits[a] for u in range(1, 9) if u not in f["views"]]
    rms_fit = np.sqrt(np.mean(np.square(fitted)))
    say(f"{a:12s} fitted {spread(fitted, 3)} (pooled rms {rms_fit:.3f}) | not fitted {spread(held, 3) if held else '-'}")
say(f"`one` on its own row, per view: " + ", ".join(f"{v}: {own[v]:.3f}" for v in range(1, 9)))

say("\n== Per-row misfit of each eight-row fit against the `one` fit on that row (plan: 'a compromise raises every row's')")
for a in ("eight", "densest", "rod_in_host"):
    for f in fits[a]:
        rows = f["returned"]
        higher = sum(rows[u-1] > own[u] for u in range(1, 9))
        say(f"{a:12s} start view {f['view']}: " + " ".join(f"{rows[u-1]:.3f}" for u in range(1, 9)) + f" | rows above `one`'s own: {higher} of 8")
rih = np.array([f["returned"] for f in fits["rod_in_host"]])
say("rod_in_host per row, mean over 8 fits vs `one` own row: " + "; ".join(f"row {u}: {rih[:, u-1].mean():.3f} vs {own[u]:.3f}" for u in range(1, 9)))
say(f"rod_in_host per-row range over all fits and rows: {rih.min():.3f} to {rih.max():.3f}")

# ---------------------------------------------------------------- rod_in_host geometry
say("\n== rod_in_host: the scene each start ends at")
rows = []
for f in fits["rod_in_host"]:
    rod = next(w for w in f["ws"] if w["nested"])
    host = next(w for w in f["ws"] if not w["nested"])
    inside = Polygon(np.c_[host["z"].real, host["z"].imag]).contains_points(np.c_[rod["z"].real, rod["z"].imag]).all()
    gap = 1e3*min(np.abs(host["z"][:, None]-rod["z"][None, ::8]).min(axis=0))
    rows.append([1e3*rod["radius"], rod["eps"], *(1e3*rod["centre"]), 1e3*host["radius"], host["eps"], *(1e3*host["centre"])])
    say(f"view {f['view']}: rod r {1e3*rod['radius']:.2f} eps {rod['eps']:.4f} at ({1e3*rod['centre'][0]:.2f}, {1e3*rod['centre'][1]:.2f}); "
        f"host r {1e3*host['radius']:.2f} eps {host['eps']:.4f} at ({1e3*host['centre'][0]:.2f}, {1e3*host['centre'][1]:.2f}); "
        f"rod inside host by geometry {inside}, nearest wall gap {gap:.1f} mm; start rod r "
        f"{1e3*walls(f['rec']['start']['scene'])[0]['radius']:.1f}, host r {1e3*walls(f['rec']['start']['scene'])[1]['radius']:.1f}")
rows = np.array(rows)
say("spread over the 8 fits (max-min): rod r {:.3f} mm, rod eps {:.4f}, rod centre x {:.3f} y {:.3f} mm, host r {:.3f} mm, host eps {:.4f}, "
    "host centre x {:.3f} y {:.3f} mm".format(*np.ptp(rows, axis=0)))
m = rows.mean(axis=0)
say(f"means: rod r {m[0]:.2f} eps {m[1]:.3f} centre ({m[2]:.2f}, {m[3]:.2f}); host r {m[4]:.2f} eps {m[5]:.3f} centre ({m[6]:.2f}, {m[7]:.2f}); "
    f"rod from host centre {np.hypot(m[2]-m[6], m[3]-m[7]):.2f} mm; rod from published {np.hypot(m[2]+5, m[3]):.2f} mm; "
    f"host from published {np.hypot(m[6], m[7]):.2f} mm")
say(f"rod_in_host stage reasons: {[f['stages'] for f in fits['rod_in_host']]}")

# ---------------------------------------------------------------- densest arm end states
say("\n== densest: end states")
for f in fits["densest"]:
    say(f"view {f['view']}: r {f['rod_r']:.1f} mm eps {f['rod_eps']:.3f} off {f['off']:.2f} mm fitted rms {f['fitted_rms']:.3f}")

# ---------------------------------------------------------------- timing
say("\n== Timing")
eight_rows = [f["seconds"] for a in ("eight", "densest", "rod_in_host") for f in fits[a]]
say(f"eight-row fits: {min(eight_rows):.1f} to {max(eight_rows):.1f} s; 48 fits sum {sum(f['seconds'] for F in fits.values() for f in F):.1f} s; "
    f"replays sum {sum(r['wall_seconds'] for r in reps):.1f} s")
say((RUN/"launch.state").read_text())

# ---------------------------------------------------------------- where the warm-up on view j's row alone leaves each eight-row fit
# Added after the coordinator passed on visualiser-claude's reading (b9a19c5a0): in rod_in_host the rod reaches its place
# during the band-1 warm-up on the first row alone. Read from each fit's saved accepted states (receipts/result.json).
say("\n== The band-1 warm-up on view j's row alone: last accepted warm-up state of each eight-row fit")
for a in ("eight", "densest", "rod_in_host"):
    ends = []
    for f in fits[a]:
        res = json.loads((RUN/a/f"{a}_tx{f['view']:02d}"/"receipts/result.json").read_text())
        warm = [s for s in res["accepted"] if s["stage"] == "warmup_real"]
        start_ws = walls(f["rec"]["start"]["scene"])
        w_end = walls(warm[-1]["scene"])
        d0, d1 = densest(start_ws), densest(w_end)
        off0, off1 = 1e3*np.linalg.norm(d0["centre"]-np.array(ROD[:2])), 1e3*np.linalg.norm(d1["centre"]-np.array(ROD[:2]))
        ie1 = image_error(raster_scene(warm[-1]["scene"]))
        host = [w for w in w_end if not w["nested"] and any(u["nested"] for u in w_end)]
        extra = f"; host r {1e3*host[0]['radius']:.1f} eps {host[0]['eps']:.3f}" if host else ""
        ends.append((off1, ie1))
        say(f"{a:12s} view {f['view']}: start off {off0:.1f} mm -> after warm-up off {off1:.1f} mm (rod r {1e3*d1['radius']:.1f}, eps {d1['eps']:.2f}"
            f"{extra}), image error {ie1:.3f}, warm-up states {len(warm)} | end of fit off {f['off']:.1f} mm, image error {f['ie']:.3f}")
    offs = np.array([e[0] for e in ends])
    say(f"{a:12s} after warm-up: within 3 mm in {int((offs <= LINE).sum())} of 8; offsets {np.round(np.sort(offs), 1).tolist()}; "
        f"mean image error {np.mean([e[1] for e in ends]):.3f}")
