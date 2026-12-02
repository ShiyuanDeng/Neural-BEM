"""Activity 41: the one-page brief of activities 37 to 40 and 44 by area error, with the standing result of activity 12.

Everything is drawn from saved results: score files, saved maps, truths of open scenes and the fits' own records.
No fit, network run or forward solve; a saved scene is only rasterised. Activity 39's area errors come from
score_area.py, which must run first. Plan: docs/iterations/recover_multiple_interfaces/
41_visualise_the_latest_results_by_area_error/plan.md.

    PYTHONPATH=solvers:. python -B -m experiments.visualise_latest_results.build_page
"""
import csv
import html
import json
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.animation import FFMpegWriter  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.rescore_blind_tests.rescore import supports  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT/"results/multiple_interfaces"
A33, A37 = RES/"2026-12-02_rescore_the_blind_tests", RES/"2026-12-02_test_measured_fresnel_targets"
A38, A39, A40 = (RES/"2026-12-02_test_off_distribution_cylinders", RES/"2026-12-02_find_why_the_fit_drops_discs",
                 RES/"2026-12-02_retest_look_ahead_fit_blind")
A44 = RES/"2026-12-02_test_the_repaired_birth_blind"
AREA = RES/"2026-12-02_visualise_the_latest_results"
DOCS = "../../"                                            # from page/ to docs/iterations/recover_multiple_interfaces/
PAGE = ROOT/"docs/iterations/recover_multiple_interfaces/41_visualise_the_latest_results_by_area_error/page"
GROUPS = ("control", "eps_plus_0.5", "eps_plus_1.0", "eps_plus_2.0", "noise_30")
GROUP = {"control": "Control", "eps_plus_0.5": "+0.5", "eps_plus_1.0": "+1.0", "eps_plus_2.0": "+2.0", "noise_30": "Noise 30%"}
SURFACE, INK, MUTED, SPINE, BLUE, AMBER, GREEN, GOLD = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2", "#2a78d6", "#eb6834", "#12835b", "#b7791f"
RAMP = LinearSegmentedColormap.from_list("blue", ["#0a1628", "#123a6b", "#2a78d6", "#9cc7f2", "#f2f8fe"])
CLIP_ROWS = dict(lookahead39=("control", "g037"), born_outside39=("eps_plus_1.0", "g024"), guard40=("eps_plus_2.0", "g018"),
                 fresnel37="FoamDielInt_tx01",          # chosen by the plan's rules; see results.md
                 dense44=("eps_plus_2.0", "g019"), ellipse44=("eps_plus_1.0", "g046"),   # by the addendum's rules, written first
                 empty44=("eps_plus_2.0", "g009"))      # chosen after the look, with the coordinator's agreement: illustration only
esc = html.escape


# ---------- reading ----------

def read_csv(path):
    with Path(path).open() as handle:
        return list(csv.DictReader(handle))


def load(path):
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z["relative_permittivity"], float)


def scored(path):
    """Rows of a 38-style score file, variant main, keyed (method, group, scene); and the reference rows."""
    rows = read_csv(path)
    return ({(r["method"], r["group"], r["scene"]): r for r in rows if r["variant"] == "main"},
            {(r["method"], r["group"], r["scene"]): r for r in rows if r["variant"] == "reference"})


def group_mean(rows, method, group, key):
    return mean(float(r[key]) for (m, g, _), r in rows.items() if m == method and g == group)


def discs(run, scene):
    record = next(s for s in json.loads((run/"truth_scoring_only/scenes.json").read_text())["scenes"] if f"g{s['geometry']:03d}" == scene)
    return list(zip(record["centres_m"], record["radii_m"]))


# ---------- pictures ----------

def extent(axis):
    step = abs(axis[1]-axis[0])
    return min(axis)-step/2, max(axis)+step/2


def outline(shape, **style):
    """A true body: ((cx, cy), r) for a disc, ((cx, cy), (a, b), angle) for an ellipse, its long axis at the angle."""
    from matplotlib.patches import Ellipse
    if len(shape) == 3:
        (cx, cy), (a, b), angle = shape
        return Ellipse((cx, cy), 2*a, 2*b, angle=float(np.degrees(angle)), fill=False, **style)
    (cx, cy), r = shape
    return plt.Circle((cx, cy), r, fill=False, **style)


def ellipses(run, scene):
    record = next(s for s in json.loads((run/"truth_scoring_only/scenes.json").read_text())["scenes"] if f"g{s['geometry']:03d}" == scene)
    return list(zip(record["centres_m"], record["semi_axes_m"], record["angle_rad"]))


def draw_map(ax, image, vmax, box, circles=(), dashed=True):
    (x0, x1), (y0, y1) = box
    ax.imshow(image, cmap=RAMP, vmin=1., vmax=vmax, interpolation="nearest", extent=(x0, x1, y0, y1))
    for shape in circles:
        ax.add_patch(outline(shape, ec=AMBER, lw=1.4, ls="--" if dashed else "-"))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_color(SPINE)


def panel(image, vmax, box, circles, path):
    fig = plt.figure(figsize=(2.2, 2.2), dpi=100)
    draw_map(fig.add_axes([0, 0, 1, 1]), image, vmax, box, circles)
    fig.savefig(path, dpi=100)
    plt.close(fig)


def support_panels(image, truth, box, circles, stem):
    """Three pictures of the metric: the true area, the map's area at the same level, missing and excess."""
    true, found = supports(image, truth)["truth_level"]
    colours = dict(surface=(0.99, 0.99, 0.98), hit=(0.62, 0.62, 0.60), miss=(0.92, 0.41, 0.20), extra=(0.16, 0.47, 0.84))
    pictures = dict(true=np.where(true[..., None], colours["hit"], colours["surface"]),
                    found=np.where(found[..., None], colours["hit"], colours["surface"]),
                    both=np.select([(true & found)[..., None], (true & ~found)[..., None], (found & ~true)[..., None]],
                                   [colours["hit"], colours["miss"], colours["extra"]], colours["surface"]))
    for name, rgb in pictures.items():
        fig = plt.figure(figsize=(2.2, 2.2), dpi=100)
        ax = fig.add_axes([0, 0, 1, 1])
        (x0, x1), (y0, y1) = box
        ax.imshow(rgb, interpolation="nearest", extent=(x0, x1, y0, y1))
        for (cx, cy), r in circles:
            ax.add_patch(plt.Circle((cx, cy), r, fill=False, ec=INK, lw=.8, ls=":"))
        ax.set_axis_off()
        fig.savefig(PAGE/"panels"/f"{stem}_{name}.png", dpi=100)
        plt.close(fig)
    size = int(true.sum())
    return dict(missing=int((true & ~found).sum())/size, excess=int((found & ~true).sum())/size)


# ---------- clips ----------

def materials(scene):
    return ", ".join(f"{v:.2f}" for k, v in scene.materials.items() if k != "background")


def fit_states(record, x, y, final_image, final_line):
    """Body by body from a fit's saved record: birth site, fitted end, the held-out call; then the last stage."""
    from bem_inverse import RegionScene
    from bem_inverse.single_view import rasterize_scene

    def raster(scene):
        return np.ones((len(y), len(x))) if scene is None else rasterize_scene(scene, x, y, 1.)
    kept = refused = None
    out = [dict(scene=None, image=raster(None), step="Start: the empty map", check="", verdict="", tone=None)]
    for attempt in record["attempts"]:
        n, proposal, fit = attempt["update"], attempt.get("proposal") or {}, attempt.get("fit") or {}
        if "center_m" not in proposal or not fit.get("scene"):
            out.append(dict(scene=kept, image=raster(kept), step=f"Body {n}: no body to fit", check="", verdict="The run ends", tone=AMBER))
            break
        base = refused if attempt.get("born_on") == "refused scene" else kept
        took = {"exact_sizes": "by the exact-disc scan", "bounded_disc": "by the first-Born disc"}.get(proposal.get("took"))
        where = "beside the refused body" if attempt.get("born_on") == "refused scene" else (took or "where the score map peaks")
        out.append(dict(scene=base, image=raster(base), proposal=(proposal["center_m"], proposal["radius_m"]),
                        step=f"Body {n} is born {where}", check="", verdict="", tone=None))
        scene = RegionScene.from_record(fit["scene"])
        gains, need = attempt.get("gains"), attempt.get("required_gains")
        check = "" if gains is None else (f"held-out gains {gains[0]:+.2f} and {gains[1]:+.2f}; needed {need[0]:.2f} and {need[1]:.2f}")
        if not fit.get("ok"):
            verdict, tone = "Fit ended where the solver refuses: the run ends", AMBER
        elif attempt["accepted"] and attempt.get("look_ahead") == "kept":
            verdict, tone, refused = "Refused, but left in place once (look-ahead)", GOLD, scene
        elif attempt["accepted"]:
            verdict, tone, kept = "Kept", GREEN, scene
        elif attempt.get("look_ahead") not in (None, "kept"):
            verdict, tone = "Refused, and look-ahead's pair too: the run ends", AMBER
        else:
            verdict, tone = "Refused: the run ends", AMBER
        out.append(dict(scene=scene, image=raster(scene), step=f"Body {n} fitted · materials {materials(scene)}", check=check, verdict=verdict, tone=tone))
        if not attempt["accepted"] or not fit.get("ok"):
            break
    if record.get("scene"):
        last = RegionScene.from_record(record["scene"])
        out.append(dict(scene=last, image=final_image, step=f"Last stage on all 32 receivers · materials {materials(last)}",
                        check="", verdict=final_line, tone=INK, final=True))
    else:
        out.append(dict(scene=None, image=final_image, step="Nothing kept: the map is empty", check="", verdict=final_line, tone=INK, final=True))
    return out


def curves(ax, scene, colour="#ffffff"):
    if scene is None:
        return
    for interface in scene.interfaces:
        points = np.asarray(interface.curve.nodes(240, component_id=interface.id).points)
        ax.plot(np.r_[points[:, 0], points[0, 0]], np.r_[points[:, 1], points[0, 1]], color=colour, lw=1.8)


def clip(tracks, title, subtitle, vmax, box, circles, path, truth=None):
    """Two panels side by side. A track is (heading, states, mode): mode 'fit' draws curves on the state's map,
    'over_truth' draws them on the truth, 'stretch' spreads few states over the clip."""
    count = max(len(states) for _, states, mode in tracks if mode != "stretch")
    fig = plt.figure(figsize=(8.8, 5.0), dpi=100, facecolor=SURFACE)
    axes = [fig.add_axes([.035+.49*i, .25, .44, .58]) for i in range(2)]
    writer = FFMpegWriter(fps=2, codec="libx264", extra_args=["-pix_fmt", "yuv420p", "-crf", "27", "-movflags", "+faststart"])
    with writer.saving(fig, str(path), dpi=100):
        for frame in range(count):
            fig.texts.clear()
            fig.text(.035, .95, title, fontsize=12.5, fontweight="bold", color=INK)
            fig.text(.035, .905, subtitle, fontsize=9, color=MUTED)
            for ax, (heading, states, mode) in zip(axes, tracks):
                state = states[min(frame*len(states)//count, len(states)-1)] if mode == "stretch" else states[min(frame, len(states)-1)]
                ax.clear()
                draw_map(ax, truth if mode == "over_truth" else state["image"], vmax, box, circles)
                if mode != "map_only":
                    curves(ax, state.get("scene"))
                if state.get("proposal"):
                    (cx, cy), r = state["proposal"]
                    ax.add_patch(plt.Circle((cx, cy), r, fill=False, ec="#ffffff", lw=1.6, ls="--"))
                left = ax.get_position().x0
                fig.text(left, .845, heading, fontsize=10.5, fontweight="bold", color=INK)
                fig.text(left, .195, state["step"], fontsize=9, color=INK)
                if state["check"]:
                    fig.text(left, .155, state["check"], fontsize=8.5, color=MUTED)
                if state["verdict"]:
                    if state["tone"] not in (None, INK):
                        fig.text(left, .105, "●", fontsize=10, color=state["tone"])
                    fig.text(left+(.02 if state["tone"] not in (None, INK) else 0), .107, state["verdict"], fontsize=9.5,
                             fontweight="bold", color=INK)
            last = frame == count-1
            for _ in range(6 if last else 2):
                writer.grab_frame(facecolor=SURFACE)
    plt.close(fig)


# ---------- page parts ----------

def matrix(cols, rows, data, note=None, scale=1.25):
    """HTML bar matrix: rows are methods, columns groups; each cell a bar of area error with image error beside."""
    cells = ['<div class="mh"></div>']+[f'<div class="mh">{esc(t)}</div>' for _, t in cols]
    for key, label, kind in rows:
        cells.append(f'<div class="ml {kind}">{label}</div>')
        for ck, ct in cols:
            value = data.get((key, ck))
            if value is None:
                cells.append('<div class="mc"></div>')
                continue
            area, image = value
            tip = f"{html.unescape(label).replace('<b>', '').replace('</b>', '')}, {ct}: area error {area:.3f}" + ("" if image is None else f", image error {image:.3f}")
            cells.append(f'<div class="mc {kind}" title="{esc(tip)}"><span class="t"><i style="width:{min(area, scale)/scale*100:.1f}%"></i></span>'
                         f'<b>{area:.2f}</b><small>{"" if image is None else f"{image:.2f}"}</small></div>')
    body = f'<div class="scroll"><div class="mx" style="--n:{len(cols)};--one:{100/scale:.2f}%">{"".join(cells)}</div></div>'
    return body+(f'<p class="mnote">{note}</p>' if note else "")


def strip(items, lead=None):
    figs = []
    for name, label, value in items:
        cls = ' class="lead"' if name == lead else ""
        figs.append(f'<figure{cls}><img src="panels/{name}.png" width="220" height="220" loading="lazy" alt="{esc(label)}">'
                    f'<figcaption><b>{esc(label)}</b>{"" if value is None else f"<br>area {value:.2f}"}</figcaption></figure>')
    return f'<div class="strip" style="--k:{len(items)}">{"".join(figs)}</div>'


def tags(*names):
    kinds = {"blind": "blind", "blind; review pending": "pending", "post hoc": "post", "development": "dev", "computed for this page": "post",
             "secondary": "dev", "measured": "blind", "simulated": "dev", "blind; reviewed": "blind"}
    return "".join(f'<span class="tag {kinds[n]}">{esc(n)}</span>' for n in names)


def act(number, title, stamp, find, chart, notes, pictures, link):
    items = "".join(f"<li>{n}</li>" for n in notes)
    return f"""<section class="act" id="a{number}">
  <header><h2>{esc(title)} <small>activity {number} · <a class="rep" href="{DOCS}{link}">report</a></small></h2><div>{stamp}</div><p class="find">{find}</p></header>
  <div class="cols"><div>{chart}</div><ul>{items}</ul></div>
  {pictures}
</section>"""


def receivers_svg():
    out = []
    for i in range(32):
        angle = 2*np.pi*i/32
        x, y = 200+104*np.cos(angle), 140-104*np.sin(angle)
        if i % 4 != 3:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#2a78d6"/>')
        elif (i//4) % 2 == 0:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#eb6834"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="none" stroke="#eb6834" stroke-width="2"/>')
    return "".join(out)


def top(truth):
    return max(1.5, float(np.ceil(truth.max()*2)/2))


# ---------- main ----------

def main():
    for folder in ("panels", "videos"):
        (PAGE/folder).mkdir(parents=True, exist_ok=True)
    acq = json.loads((A38/"acquisition.json").read_text())
    x, y = np.asarray(acq["grid_x_m"]), np.asarray(acq["grid_y_m"])
    box = (extent(x), extent(y))
    s38, ref38 = scored(A38/"scores/per_row.csv")
    s40, ref40 = scored(A40/"scores/per_row.csv")
    read38 = json.loads((A38/"scores/reading.json").read_text())["verdicts"]
    read40 = json.loads((A40/"scores/reading.json").read_text())["verdicts"]
    primary40 = json.loads((A40/"scores/primary.json").read_text())["primary"]
    area39 = json.loads((AREA/"area_activity39_summary.json").read_text())
    rows39 = {(r["arm"], r["group"], r["scene"]): r for r in read_csv(AREA/"area_activity39_per_row.csv")}
    a12 = json.loads((A33/"summary.json").read_text())["cohorts"]["a12"]
    r37 = read_csv(A37/"scores/per_row.csv")
    truth38 = lambda g, s: load(A38/"truth_scoring_only"/g/f"{s}.npz")      # noqa: E731
    truth40 = lambda g, s: load(A40/"truth_scoring_only"/g/f"{s}.npz")      # noqa: E731
    out = {}

    # --- activity 12, rescored in 33: numbers only (its truths are outside the checkout) ---
    arms12 = (("finalist", "<b>Selector</b>", "ours"), ("bounded_raw", "<b>Boundary fit alone</b>", "ours"), ("april", "April network", "cmp"),
              ("october", "October network", "cmp"), ("pool_april_bim", "Same rule, no boundary fit", "cmp"), ("bim", "BIM", "cmp"))
    data = {(arm, c): (a12["arms"][arm][c]["area_error_truth_level"]["mean"], a12["arms"][arm][c]["image_error"]["mean"])
            for arm, _, _ in arms12 for c in ("clean", "noisy")}
    pair = {c: a12["pairs"]["finalist | april"]["area_error_truth_level"]["cells"][c] for c in ("clean", "noisy")}
    own = {c: a12["pairs"]["finalist | bounded_raw"]["area_error_truth_level"]["cells"][c] for c in ("clean", "noisy")}
    out["a12"] = act(12, "Standing result: the selector on 24 cylinder scenes", tags("blind", "post hoc"),
        f"<b>Lowest area error of every arm:</b> {data['finalist', 'clean'][0]:.3f} clean against the April network's {data['april', 'clean'][0]:.3f}. "
        "Its image error was the locked endpoint; its area error is a post hoc reading (activity 33).",
        matrix((("clean", "Clean"), ("noisy", "5% noise")), arms12, data),
        [f"Against the April network: {pair['clean']['mean_difference']:+.3f} [{pair['clean']['interval_95'][0]:+.3f}, {pair['clean']['interval_95'][1]:+.3f}] clean, "
         f"{pair['noisy']['mean_difference']:+.3f} [{pair['noisy']['interval_95'][0]:+.3f}, {pair['noisy']['interval_95'][1]:+.3f}] noisy.",
         f"<b>Against its own boundary fit, not shown:</b> {own['clean']['mean_difference']:+.3f} [{own['clean']['interval_95'][0]:+.3f}, {own['clean']['interval_95'][1]:+.3f}] clean. The two maps are the same in 18 of 24 scenes.",
         "Released SingleTX CYLINDER test scenes, simulated; one transmitter at 0.4 GHz, 32 receivers.",
         "No map pictures here: this cohort's truth maps are outside the checkout."], "",
        "12_run_final_single_view_comparison/results.md")

    # --- activity 37, measured Fresnel targets ---
    targets = ("FoamDielInt", "FoamDielExt", "FoamTwinDiel")
    names37 = (("boundary_fit", "<b>Boundary fit</b>", "ours"), ("mrcsi", "MR-CSI", "cmp"), ("bim", "BIM", "cmp"),
               ("gaugal", "GauGal (apart)", "cmp"), ("network_april", "April network (trained)", "cmp"))
    data = {(m, t): (mean(float(r["area_error_strongest"]) for r in r37 if r["method"] == m and r["target"] == t),
                     mean(float(r["image_error"]) for r in r37 if r["method"] == m and r["target"] == t)) for m, _, _ in names37 for t in targets}
    whole = {m: mean(float(r["area_error_whole"]) for r in r37 if r["method"] == m and r["target"] == "FoamDielInt") for m in ("boundary_fit", "mrcsi")}
    from experiments.test_measured_fresnel_targets import truth as T
    from experiments.test_measured_fresnel_targets.fresnel_rows import grid_axes
    gx, gy = grid_axes()
    box37 = (extent(gx), extent(gy))
    circles37 = [((cx, cy), r) for cx, cy, r, _ in T.PUBLISHED["FoamDielInt"]]
    case = CLIP_ROWS["fresnel37"]
    row37 = {r["method"]: r for r in r37 if r["case"] == case}
    truth37 = T.raster(T.PUBLISHED["FoamDielInt"])
    panel(truth37, 3.2, box37, circles37, PAGE/"panels/a37_truth.png")
    items = [("a37_truth", "Truth", None)]
    for m, label, _ in names37:
        panel(T.clip(load(A37/"maps"/m/case/"map.npz")), 3.2, box37, circles37, PAGE/"panels"/f"a37_{m}.png")
        items.append((f"a37_{m}", html.unescape(label.replace("<b>", "").replace("</b>", "")), float(row37[m]["area_error_strongest"])))
    out["a37"] = act(37, "Measured Fresnel targets: the fit scores worse than an empty map", tags("blind; reviewed", "measured"),
        f"<b>On the nested target the fit's area error is {data['boundary_fit', 'FoamDielInt'][0]:.2f}; an empty map scores 1.00.</b> "
        f"No training-free method recovers these maps from one transmitter; the trained April network is far ahead ({data['network_april', 'FoamDielInt'][0]:.2f}).",
        matrix(tuple((t, t) for t in targets), names37, data,
               "Area error at the truth level: the rod or rods, at half the rod's contrast. The report calls it \"area error, rod\"; "
               "it equals rescore.py's truth-level reading on every saved map, checked here."),
        ["The call rested on image error and is unchanged: <b>no measured advantage</b>. Area errors did not enter it.",
         "<b>Codex's review: the verdict stands.</b> The call rests on the frozen FoamDielInt comparison. With the paper's position correction, "
         "BIM's FoamDielExt verdict becomes unresolved (a post-score check).",
         f"Counting the whole target, foam included, the fit is {whole['boundary_fit']:.2f} against MR-CSI's {whole['mrcsi']:.2f} on the nested target; every such value of ours is above 0.5.",
         "In all eight nested views the fit finds a body of the rod's size and material, but 13 to 24 mm too far from the transmitter, and never the foam.",
         "Three targets from one laboratory, 5 GHz, one transmitter per row; no noise bound, so no intervals."],
        f'<div class="strips"><h4>Nested target, transmitter 1; colour scale 1.0 to 3.2</h4>{strip(items, "a37_boundary_fit")}</div>',
        "37_test_the_fit_on_measured_fresnel_targets/results.md")

    # --- activity 38, off the training distribution ---
    rows38 = (("fit", "<b>Boundary fit</b>", "ours"), ("selector", "<b>Selector</b>", "ours"), ("april", "April network", "cmp"),
              ("october", "October network", "cmp"), ("bim", "BIM, 10 updates", "cmp"), ("april_ceiling", "Truth cut at 1.6 (April's best)", "ref"))
    data = {(m, g): (group_mean(s38 if m != "april_ceiling" else ref38, m, g, "area_error"),
                     group_mean(s38 if m != "april_ceiling" else ref38, m, g, "image_error")) for m, _, _ in rows38 for g in GROUPS}
    sel = {g: read38[g]["selector"]["comparator_minus_ours"]["april"]["area_error"] for g in GROUPS}
    half38 = read38["eps_plus_0.5"]["selector"]
    pictures = []
    for g in ("control", "eps_plus_1.0"):
        t = truth38(g, "g024")
        vmax, circles = top(t), discs(A38, "g024")
        panel(t, vmax, box, circles, PAGE/"panels"/f"a38_{g}_truth.png")
        items = [(f"a38_{g}_truth", "Truth", None)]
        for m, label, _ in rows38[:5]:
            name = "prediction.npz" if m == "fit" else "map.npz"
            panel(load(A38/"maps"/m/g/"g024"/name), vmax, box, circles, PAGE/"panels"/f"a38_{g}_{m}.png")
            items.append((f"a38_{g}_{m}", html.unescape(label.replace("<b>", "").replace("</b>", "")), float(s38[m, g, "g024"]["area_error"])))
        pictures.append(f"<h4>{GROUP[g]}, two discs (g024); colour scale 1.0 to {vmax:.1f}</h4>{strip(items, 'a38_'+g+'_selector')}")
    out["a38"] = act(38, "Off the training distribution: level with April in the control, poor from +1.0 up", tags("blind", "simulated"),
        f"<b>In the control the selector's area error ({data['selector', 'control'][0]:.3f}) is level with the April network's ({data['april', 'control'][0]:.3f}).</b> "
        "From +1.0 up every method is poor. Area error was a preregistered secondary: reported with intervals, entering no rule.",
        matrix(tuple((g, GROUP[g]) for g in GROUPS), rows38, data),
        [f"Selector minus April on area, control: {sel['control']['mean']:+.3f} [{sel['control']['low']:+.3f}, {sel['control']['high']:+.3f}]: not shown. "
         "Its image-error lead in the control (the rule's reading) stands.",
         f"At +1.0 the selector's area error is lower than April's by {sel['eps_plus_1.0']['mean']:.3f} [{sel['eps_plus_1.0']['low']:+.3f}, {sel['eps_plus_1.0']['high']:+.3f}], "
         f"<b>but every method is poor there, and April's area is set largely by its 1.6 clamp</b>: even the truth cut at 1.6 scores {data['april_ceiling', 'eps_plus_1.0'][0]:.2f}.",
         f"<b>+0.5, the selector: ahead of all three comparators, but its image error is {half38['mean_image_error']:.3f}, just over the rule's 0.5 line: "
         f"\u201c{esc(half38['wording'])}.\u201d</b> Area {data['selector', 'eps_plus_0.5'][0]:.3f} against April's {data['april', 'eps_plus_0.5'][0]:.3f}: "
         f"{sel['eps_plus_0.5']['mean']:+.3f} [{sel['eps_plus_0.5']['low']:+.3f}, {sel['eps_plus_0.5']['high']:+.3f}].",
         "The fit's failure is mostly nothing returned: rows with no body grow from 15 to 51 of 72 with the permittivity.",
         "72 geometries of one to three separated true circles, simulated by the exact series; one transmitter, one frequency. Noise group read against the 5%-trained weights."],
        f'<div class="strips">{"".join(pictures)}</div>', "38_test_the_fit_off_the_training_distribution/results.md")

    # --- activity 39, why the fit drops discs (area computed here) ---
    m39 = area39["mean"]
    rows39_ = (("floor", "Truth start (floor)", "ref"), ("look_ahead", "<b>Look-ahead fit</b>", "ours"), ("joint_gain", "Joint held-out gain", "ours"),
               ("committed", "<b>Committed fit</b>", "ours"), ("april", "April network", "cmp"), ("selector", "Selector (38)", "ours"))
    image39 = lambda arm, g: mean(float(r["image_error"]) for (a, gg, _), r in rows39.items() if a == arm and gg == g)   # noqa: E731
    data = {}
    for arm, _, _ in rows39_:
        for g in GROUPS:
            if arm in ("april", "selector"):
                data[arm, g] = (group_mean(s38, arm, g, "area_error"), group_mean(s38, arm, g, "image_error"))
            else:
                data[arm, g] = (m39[arm][g], image39(arm, g))
    gain = area39["committed_minus_switch"]["look_ahead"]
    pictures = []
    for (g, sid), title in ((CLIP_ROWS["lookahead39"], "Control, two discs (g037)"), (CLIP_ROWS["born_outside39"], "+1.0, two discs (g024)")):
        t = truth38(g, sid)
        vmax, circles = top(t), discs(A38, sid)
        panel(t, vmax, box, circles, PAGE/"panels"/f"a39_{g}_{sid}_truth.png")
        items = [(f"a39_{g}_{sid}_truth", "Truth", None)]
        for arm, label, path in (("committed", "Committed fit", A38/"maps/fit"/g/sid/"prediction.npz"),
                                 ("look_ahead", "Look-ahead fit", A39/"changes/look_ahead"/g/sid/"prediction.npz"),
                                 ("floor", "Truth start", A39/"floors"/g/sid/"prediction.npz")):
            panel(load(path), vmax, box, circles, PAGE/"panels"/f"a39_{g}_{sid}_{arm}.png")
            items.append((f"a39_{g}_{sid}_{arm}", label, float(rows39[arm, g, sid]["area_error"])))
        pictures.append(f"<h4>{title}; colour scale 1.0 to {vmax:.1f}</h4>{strip(items)}")
    out["a39"] = act(39, "Why the fit drops separated discs: the search, not the objective", tags("development", "computed for this page"),
        f"<b>Started from the true discs, the fit ends at an area error of {m39['floor']['all']:.3f}; its own search ends at {m39['committed']['all']:.3f}.</b> "
        "The held-out rule refuses true discs that need their partners. Look-ahead, the one switch that passed, lowers the area error too.",
        matrix(tuple((g, GROUP[g]) for g in GROUPS), rows39_, data,
               "Floor, look-ahead and joint held-out gain: area error computed for this page from the saved maps with rescore.py; "
               "committed fit, April and selector from activity 38's score file, same rows."),
        [f"Look-ahead against the committed fit, area error over 360 rows: {gain['mean']:+.3f} [{gain['low']:+.3f}, {gain['high']:+.3f}], "
         f"better on {gain['better']} rows, worse on {gain['worse']}. A description: activity 39's rule was on image error.",
         "The floor uses the truth: it says what a search could reach with this objective, not what a method does.",
         "Above the training permittivity the first body is born outside every true disc on 67 of 72 rows; look-ahead changes little there.",
         "<b>Development rows</b>: the 360 rows of activity 38, every one seen with its truth. Nothing here is evidence of an advantage."],
        f'<div class="strips">{"".join(pictures)}</div>', "39_find_why_the_fit_drops_separated_discs/results.md")

    # --- activity 40, blind retest of look-ahead ---
    rows40 = (("look_ahead", "<b>Look-ahead fit</b>", "ours"), ("selector_look_ahead", "<b>Its selector</b>", "ours"),
              ("fit", "Committed fit", "ours"), ("selector", "Its selector", "ours"), ("april", "April network", "cmp"),
              ("october", "October network", "cmp"), ("bim", "BIM, 10 updates", "cmp"), ("april_ceiling", "Truth cut at 1.6 (April's best)", "ref"))
    data = {(m, g): (group_mean(s40 if m != "april_ceiling" else ref40, m, g, "area_error"),
                     group_mean(s40 if m != "april_ceiling" else ref40, m, g, "image_error")) for m, _, _ in rows40 for g in GROUPS}
    sel = {g: read40[g]["selector"]["comparator_minus_ours"]["april"]["area_error"] for g in GROUPS}
    half40 = read40["eps_plus_0.5"]["selector"]
    la = [float(s40["look_ahead", g, s]["area_error"])-float(s40["fit", g, s]["area_error"]) for (m, g, s) in s40 if m == "look_ahead"]
    guard, area_gain = primary40["guard"], primary40["area_error"]["gain"]
    if abs(-mean(la)-area_gain["mean"]) > 1e-12:
        raise SystemExit("Activity 40's area gain is not reproduced from its per-row scores.")
    pictures = []
    for (g, sid), title in ((("control", "g024"), "Control, two discs (g024)"), (CLIP_ROWS["guard40"], "+2.0, one disc (g018): a row that breaks the guard")):
        t = truth40(g, sid)
        vmax, circles = (5.0 if g == "eps_plus_2.0" else top(t)), discs(A40, sid)
        panel(t, vmax, box, circles, PAGE/"panels"/f"a40_{g}_{sid}_truth.png")
        items = [(f"a40_{g}_{sid}_truth", "Truth", None)]
        for m, label in (("fit", "Committed fit"), ("look_ahead", "Look-ahead fit"), ("selector_look_ahead", "Its selector"), ("april", "April network")):
            name = "prediction.npz" if m == "fit" else "map.npz"
            panel(load(A40/"maps"/m/g/sid/name), vmax, box, circles, PAGE/"panels"/f"a40_{g}_{sid}_{m}.png")
            items.append((f"a40_{g}_{sid}_{m}", label, float(s40[m, g, sid]["area_error"])))
        pictures.append(f"<h4>{esc(title)}; colour scale 1.0 to {vmax:.1f}</h4>{strip(items)}")
    out["a40"] = act(40, "Look-ahead retested blind: it fails its guard; the selector leads", tags("blind; reviewed", "simulated"),
        f"<b>Primary: look-ahead fails the one-disc guard</b> (one-disc change {guard['one_disc_change']:+.4f}, limit +0.010; +2.0 group {guard['by_group']['eps_plus_2.0']:+.3f}, limit +0.020). "
        "<b>Secondary: not shown under the selector</b> (−0.001 [−0.018, +0.016] on image error). "
        f"The leads belong to the selector: control area {data['selector_look_ahead', 'control'][0]:.3f} against April's {data['april', 'control'][0]:.3f}; "
        f"in the repeat, which enters no headline, the selector on the committed fit reads the same ({data['selector', 'control'][0]:.3f}).",
        matrix(tuple((g, GROUP[g]) for g in GROUPS), rows40, data,
               "Area error was a preregistered secondary in activities 38 and 40: reported with intervals, entering no rule. Mean over 72 scenes per group."),
        [f"Selector on the look-ahead fit minus April, area, control: {sel['control']['mean']:+.3f} [{sel['control']['low']:+.3f}, {sel['control']['high']:+.3f}].",
         f"<b>+0.5, the selector on the look-ahead fit: \u201c{esc(half40['wording'])}.\u201d</b> Image error {half40['mean_image_error']:.3f}, under the rule's 0.5 line, "
         f"against {data['april', 'eps_plus_0.5'][1]:.3f}, {data['october', 'eps_plus_0.5'][1]:.3f} and {data['bim', 'eps_plus_0.5'][1]:.3f}. "
         f"Area {data['selector_look_ahead', 'eps_plus_0.5'][0]:.3f} against {data['april', 'eps_plus_0.5'][0]:.3f}, {data['october', 'eps_plus_0.5'][0]:.3f} and "
         f"{data['bim', 'eps_plus_0.5'][0]:.3f}; comparator minus ours " + ", ".join(
             f"{c} {half40['comparator_minus_ours'][k]['area_error']['mean']:+.3f} [{half40['comparator_minus_ours'][k]['area_error']['low']:+.3f}, "
             f"{half40['comparator_minus_ours'][k]['area_error']['high']:+.3f}]" for k, c in (("april", "April"), ("october", "October"), ("bim", "BIM"))) + ".",
         f"<b>At +1.0 and +2.0 every method is poor, and April's area there is set largely by its 1.6 clamp</b>: the truth cut at 1.6 scores "
         f"{data['april_ceiling', 'eps_plus_1.0'][0]:.2f} and {data['april_ceiling', 'eps_plus_2.0'][0]:.2f}. Our lower area there is not a recovery.",
         f"Committed fit minus look-ahead fit, area: {-mean(la):+.3f} [{area_gain['low']:+.3f}, {area_gain['high']:+.3f}], in look-ahead's favour. "
         "On the four guard rows look-ahead's wrong pairs are worse than an empty map on image error, yet score 0.71 to 0.90 on area: they overlap the disc in part.",
         "<b>Wrong pairs were already there in development</b>: on activity 39's rows look-ahead made 18 maps worse, 17 of them worse than an empty map. "
         "On the fresh rows four fell on one-disc rows, against one before; those broke the guard.",
         "Under the selector the gain is not shown; the interval reaches +0.016, so a gain of that size is not ruled out. A gain over our own fit is not an advantage."],
        f'<div class="strips">{"".join(pictures)}</div>', "40_retest_the_look_ahead_fit_blind/results.md")

    # --- activity 44, the repaired birth tested blind (discs and ellipses) ---
    s44, ref44 = scored(A44/"scores/per_row.csv")
    e44, eref44 = scored(A44/"ellipses/scores/per_row.csv")
    read44 = json.loads((A44/"scores/reading.json").read_text())["verdicts"]
    reade44 = json.loads((A44/"ellipses/scores/reading.json").read_text())["verdicts"]
    p44 = json.loads((A44/"scores/primary.json").read_text())["primary"]
    pe44 = json.loads((A44/"ellipses/scores/primary.json").read_text())["primary"]
    EGROUPS = ("control", "eps_plus_1.0")
    rows44 = (("repaired", "<b>Repaired fit</b>", "ours"), ("selector_repaired", "<b>Its selector</b>", "ours"), ("fit", "Committed fit", "ours"),
              ("april", "April network", "cmp"), ("october", "October network", "cmp"), ("bim", "BIM, 10 updates", "cmp"),
              ("april_ceiling", "Truth cut at 1.6 (April's best)", "ref"))

    def cells(main, ref, groups):
        return {(m, g): (group_mean(main if m != "april_ceiling" else ref, m, g, "area_error"),
                         group_mean(main if m != "april_ceiling" else ref, m, g, "image_error")) for m, _, _ in rows44 for g in groups}
    d44, de44 = cells(s44, ref44, GROUPS), cells(e44, eref44, EGROUPS)

    def gain(main, groups, key):
        """Committed fit minus repaired fit, mean over the rows of these groups."""
        return mean(float(main["fit", g, s][key])-float(r[key]) for (m, g, s), r in main.items() if m == "repaired" and g in groups)
    for main, prim, dense in ((s44, p44, ("eps_plus_1.0", "eps_plus_2.0")), (e44, pe44, ("eps_plus_1.0",))):
        every = tuple({g for (_, g, _) in main})
        for key, block in (("image_error", prim), ("area_error", prim["area_error"])):
            if abs(gain(main, every, key)-block["all_rows_gain"]["mean"]) > 1e-12 or abs(gain(main, dense, key)-block["dense_gain"]["mean"]) > 1e-12:
                raise SystemExit(f"Activity 44's {key} gain is not reproduced from its per-row scores.")
    for g in GROUPS:
        if abs(d44["repaired", g][1]-read44[g]["fit"]["mean_image_error"]) > 1e-12 or abs(d44["selector_repaired", g][1]-read44[g]["selector"]["mean_image_error"]) > 1e-12:
            raise SystemExit("Activity 44's group means do not match its reading.json.")
    ga, gi = p44["area_error"], p44
    ea, ei = pe44["area_error"], pe44
    iv = lambda b: f"{b['mean']:+.3f} [{b['low']:+.3f}, {b['high']:+.3f}]"            # noqa: E731
    ctl = read44["control"]["fit"]["comparator_minus_ours"]["april"]
    dense = [d44[m, g][0] for m in ("april", "october", "bim") for g in ("eps_plus_1.0", "eps_plus_2.0")]

    def plain(text):
        return text.split(" (")[0]

    def reading_rows(verdicts, groups, label):
        out_ = []
        for g in groups:
            fit_, sel_ = verdicts[g]["fit"], verdicts[g]["selector"]
            out_.append(f'<tr><td data-l="Group">{label} {GROUP[g].lower() if g == "control" else GROUP[g]}</td>'
                        f'<td data-l="Repaired fit">{esc(plain(fit_["wording"]))} <small>{fit_["mean_image_error"]:.3f}</small></td>'
                        f'<td data-l="Its selector">{esc(plain(sel_["wording"]))} <small>{sel_["mean_image_error"]:.3f}</small></td></tr>')
        return "".join(out_)
    table44 = ('<div class="scroll" style="margin-top:18px"><table class="stack"><thead><tr><th>Group</th><th>Repaired fit · image error</th>'
               '<th>Its selector · image error</th></tr></thead><tbody>' + reading_rows(read44, GROUPS, "Discs,") + reading_rows(reade44, EGROUPS, "Ellipses,")
               + '</tbody></table></div><p class="mnote">The report\'s readings, by its rule on image error: an advantage needs all three comparators beaten '
               'with intervals clear of zero and our mean under 0.5. On ellipses each reading adds “on ellipses; fields from the finer pixel solver; '
               'the networks were trained on cylinders”; at 30% noise “against the 5%-trained weights; the release\'s 30%-trained weights were not run”.</p>')
    pictures = []
    g, sid = CLIP_ROWS["dense44"]
    t = load(A44/"truth_scoring_only"/g/f"{sid}.npz")
    vmax, circles = top(t), discs(A44, sid)
    panel(t, vmax, box, circles, PAGE/"panels"/f"a44_{g}_{sid}_truth.png")
    items = [(f"a44_{g}_{sid}_truth", "Truth", None)]
    for m, label in (("fit", "Committed fit"), ("repaired", "Repaired fit"), ("selector_repaired", "Its selector"), ("april", "April network"), ("october", "October network")):
        name = "prediction.npz" if m == "fit" else "map.npz"
        panel(load(A44/"maps"/m/g/sid/name), vmax, box, circles, PAGE/"panels"/f"a44_{g}_{sid}_{m}.png")
        items.append((f"a44_{g}_{sid}_{m}", label, float(s44[m, g, sid]["area_error"])))
    pictures.append(f"<h4>Discs, +2.0, one disc ({sid}), the row of the clip: here the committed fit finds the disc too, unlike most such rows; colour scale 1.0 to {vmax:.1f}</h4>{strip(items, f'a44_{g}_{sid}_repaired')}")
    g, sid = CLIP_ROWS["ellipse44"]
    t = load(A44/"ellipses/truth_scoring_only"/g/f"{sid}.npz")
    vmax, shapes = top(t), ellipses(A44/"ellipses", sid)
    panel(t, vmax, box, shapes, PAGE/"panels"/f"a44e_{g}_{sid}_truth.png")
    items = [(f"a44e_{g}_{sid}_truth", "Truth", None)]
    for m, label in (("fit", "Committed fit"), ("repaired", "Repaired fit"), ("selector_repaired", "Its selector"), ("april", "April network"), ("october", "October network")):
        name = "prediction.npz" if m == "fit" else "map.npz"
        panel(load(A44/"ellipses/maps"/m/g/sid/name), vmax, box, shapes, PAGE/"panels"/f"a44e_{g}_{sid}_{m}.png")
        items.append((f"a44e_{g}_{sid}_{m}", label, float(e44[m, g, sid]["area_error"])))
    pictures.append(f"<h4>Ellipses, +1.0, two ellipses ({sid}), the median row; colour scale 1.0 to {vmax:.1f}</h4>{strip(items, f'a44e_{g}_{sid}_repaired')}")
    out["a44"] = act(44, "The repaired birth, tested blind: its gain holds; from +1.0 up ours leads but does not recover", tags("blind; reviewed", "simulated"),
        f"<b>Primary: “{esc(p44['wording'])}.”</b> Over the committed fit, area error {iv(ga['all_rows_gain'])} on all 360 rows and "
        f"{iv(ga['dense_gain'])} at +1.0 and +2.0 (a secondary, entering no rule); image error, the rule, {iv(gi['all_rows_gain'])} and {iv(gi['dense_gain'])}. "
        f"<b>Shape reading: “{esc(pe44['wording'])}”, so it is not only the circle match.</b> Area {iv(ea['all_rows_gain'])} on all 144 rows and {iv(ea['dense_gain'])} at +1.0 "
        f"(image error {iv(ei['all_rows_gain'])} and {iv(ei['dense_gain'])}). That speaks for ellipses of the discs' areas with a long axis 1.5 to 2 times the short one, "
        f"in two groups; the control part alone is not shown: {iv(ei['by_group']['control']['gain'])}. "
        "A gain over our own fit is not an advantage; the readings below are.",
        '<h4 class="sub">Discs, 72 fresh geometries per group</h4>' + matrix(tuple((g, GROUP[g]) for g in GROUPS), rows44, d44)
        + '<h4 class="sub">Separated ellipses, 72 geometries per group</h4>' + matrix(tuple((g, GROUP[g]) for g in EGROUPS), rows44, de44,
            "Area error was a secondary in activity 44: reported with intervals, entering no rule. Mean over 72 scenes per group.") + table44,
        [f"<b>Disc control: the repaired fit alone leads on image error, the rule's reading</b>: {d44['repaired', 'control'][1]:.3f} against "
         f"{d44['april', 'control'][1]:.3f}, {d44['october', 'control'][1]:.3f} and {d44['bim', 'control'][1]:.3f}; against April narrowly, "
         f"{iv(ctl['image_error'])}. <b>On area error it is level with April there</b>: {d44['repaired', 'control'][0]:.3f} against "
         f"{d44['april', 'control'][0]:.3f}, {iv(ctl['area_error'])}.",
         f"<b>At +1.0 and +2.0 ours are far ahead on area</b>: the repaired fit {d44['repaired', 'eps_plus_1.0'][0]:.3f} and {d44['repaired', 'eps_plus_2.0'][0]:.3f} "
         f"against {min(dense):.2f} to {max(dense):.2f} for the three comparators. <b>But the image errors, {d44['repaired', 'eps_plus_1.0'][1]:.3f} and "
         f"{d44['repaired', 'eps_plus_2.0'][1]:.3f}, are above the 0.5 line: “Ours does not recover these scenes” by the rule.</b> "
         f"And April's area there is set largely by its 1.6 clamp: the truth cut at 1.6 scores {d44['april_ceiling', 'eps_plus_1.0'][0]:.2f} and "
         f"{d44['april_ceiling', 'eps_plus_2.0'][0]:.2f}.",
         f"The selector on the repaired fit leads at +0.5 (“{esc(plain(read44['eps_plus_0.5']['selector']['wording']))}”) and leads the 5%-trained "
         "weights at 30% noise. On ellipses the repaired fit shows no advantage in the control; its selector leads there.",
         f"Counting every disc, control: repaired fit {group_mean(s44, 'repaired', 'control', 'area_error_every_cylinder'):.3f}, its selector "
         f"{group_mean(s44, 'selector_repaired', 'control', 'area_error_every_cylinder'):.3f}, April {group_mean(s44, 'april', 'control', 'area_error_every_cylinder'):.3f}.",
         "<b>Four lines sit near the 0.5 line.</b> " + "; ".join(
             f"{who} {where}, {v:.3f}: {abs(v-.5):.3f} {'above' if v > .5 else 'under'} it, “{esc(plain(w))}”"
             for who, where, v, w in (("The repaired fit", "at +0.5", read44["eps_plus_0.5"]["fit"]["mean_image_error"], read44["eps_plus_0.5"]["fit"]["wording"]),
                                      ("its selector", "at +0.5", read44["eps_plus_0.5"]["selector"]["mean_image_error"], read44["eps_plus_0.5"]["selector"]["wording"]),
                                      ("its selector", "at 30% noise", read44["noise_30"]["selector"]["mean_image_error"], read44["noise_30"]["selector"]["wording"]),
                                      ("the repaired fit", "on the ellipse control", reade44["control"]["fit"]["mean_image_error"], reade44["control"]["fit"]["wording"])))
         + ". So two of the five advantages turn on the line; above it either would read “Ours does not recover these scenes”.",
         "<b>The ellipse fields come from the same solver as the selector's replay and BIM's forward solve</b>, at a quarter of their step, and the selector chooses its "
         "ellipse maps by a replay through that solver; the selector on the repaired fit gives the only advantage on ellipses. Both maps it compares go through the same "
         "replay, so the report claims no lean in its favour; the link is stated.",
         "<b>Limits.</b> The circle match: on the disc rows the birth scans exact circles on scenes of exact circles. <b>Three dense bodies are still unsolved</b>: at +1.0 and "
         f"+2.0 both fits score near or above an empty map on them. {sum(float(r['image_error']) > 1 for (m, _, _), r in s44.items() if m == 'repaired')} of the 360 "
         "repaired disc maps are worse than an empty map on image error, and the selector does not catch the worst.",
         "The repaired birth was chosen on development rows (activities 42 and 43); this is its first blind test, reviewed. Separated bodies, simulated, one transmitter, one frequency."],
        f'<div class="strips">{"".join(pictures)}</div>', "44_test_the_repaired_birth_blind/results.md")

    # --- the metric picture: activity 38's April map on the control row of its strip ---
    t = truth38("control", "g024")
    parts = support_panels(load(A38/"maps/april/control/g024/map.npz"), t, box, discs(A38, "g024"), "metric")
    trio = "".join(f'<figure><img src="panels/metric_{n}.png" width="220" height="220" alt="{esc(c)}"><figcaption>{c}</figcaption></figure>'
                   for n, c in (("true", "True area"), ("found", "Map's area, same level"), ("both", "Missing (amber), excess (blue)")))
    trio_caption = (f"Activity 38, control, two discs (g024), April network's map: missing {parts['missing']:.2f} plus excess {parts['excess']:.2f} "
                    f"gives area error {parts['missing']+parts['excess']:.2f}. Grey: right in both. The upper disc is weaker than half the truth's peak "
                    "contrast, so this reading does not count it; activities 38 and 40 also report every disc counted.")
    shifts = []
    for g in GROUPS:
        panel(truth38(g, "g024"), 3.5, box, (), PAGE/"panels"/f"shift_{g}.png")
        shifts.append(f'<figure><img src="panels/shift_{g}.png" width="220" height="220" alt="{GROUP[g]}"><figcaption>{GROUP[g]}</figcaption></figure>')

    # --- clips ---
    clips = []

    def final(scorefile, method, g, sid):
        row = scorefile[method, g, sid]
        return f"area error {float(row['area_error']):.2f} · image error {float(row['image_error']):.2f}"

    g, sid = CLIP_ROWS["lookahead39"]
    t, circles = truth38(g, sid), discs(A38, sid)
    committed = json.loads((A38/"maps/fit"/g/sid/"trajectory/inference.json").read_text())
    ahead = json.loads((A39/"changes/look_ahead"/g/sid/"record.json").read_text())
    r = rows39["look_ahead", g, sid]
    clip([("Committed fit", fit_states(committed, x, y, load(A38/"maps/fit"/g/sid/"prediction.npz"), final(s38, "fit", g, sid)), "fit"),
          ("Look-ahead fit", fit_states(ahead, x, y, load(A39/"changes/look_ahead"/g/sid/"prediction.npz"),
                                       f"area error {float(r['area_error']):.2f} · image error {float(r['image_error']):.2f}"), "fit")],
         "The committed fit drops a disc; look-ahead keeps the pair", f"Activity 39, development row · control, two discs ({sid}) · colour scale 1.0 to {top(t):.1f}",
         top(t), box, circles, PAGE/"videos/a39_look_ahead.mp4")
    clips.append(("a39_look_ahead.mp4", "The committed fit drops a disc; look-ahead keeps the pair",
                  "Activity 39, control, two discs. The first body alone does not lower both held-out groups, so the committed fit ends with nothing. "
                  "Look-ahead leaves it in place once, adds a partner, and the pair passes. Development row; chosen as the two-disc control row where look-ahead lowers the area error most."))

    g, sid = CLIP_ROWS["born_outside39"]
    t, circles = truth38(g, sid), discs(A38, sid)
    committed = json.loads((A38/"maps/fit"/g/sid/"trajectory/inference.json").read_text())
    floor = rows39["floor", g, sid]
    floor_states = [dict(scene=None, image=t, step="Start: the true discs", check="the floor saves its start and end only", verdict="", tone=None),
                    dict(scene=None, image=load(A39/"floors"/g/sid/"prediction.npz"), step="End: the fit's last stage from the true discs", check="",
                         verdict=f"area error {float(floor['area_error']):.2f} · image error {float(floor['image_error']):.2f}", tone=INK, final=True)]
    clip([("Committed fit, from the score map", fit_states(committed, x, y, load(A38/"maps/fit"/g/sid/"prediction.npz"), final(s38, "fit", g, sid)), "fit"),
          ("The same fit, started at the truth", floor_states, "stretch")],
         "Above the training range the first body is born outside the discs and refused", f"Activity 39, development row · +1.0, two discs ({sid}) · colour scale 1.0 to {top(t):.1f}",
         top(t), box, circles, PAGE/"videos/a39_born_outside.mp4")
    clips.append(("a39_born_outside.mp4", "Above the training range the first body is born outside the discs and refused",
                  "Activity 39, +1.0, two discs. The score map puts the first body's centre outside both discs, at the edge of the upper one. Its fit overlaps that disc in part, but one held-out group loses, so it is refused and the map stays empty. "
                  "Started at the true discs, the same fit holds them: the objective is sound, the search is not. The truth-start run saved only its start and end."))

    record37 = json.loads((A37/"maps/boundary_fit"/case/"receipts/inference.json").read_text())
    states = fit_states(record37, gx, gy, T.clip(load(A37/"maps/boundary_fit"/case/"map.npz")),
                        f"area error {float(row37['boundary_fit']['area_error_strongest']):.2f} · image error {float(row37['boundary_fit']['image_error']):.2f}")
    clip([("Fitted curves over the published target", states, "over_truth"), ("The map these curves give", states, "map_only")],
         "A measured row: the rod is found, too far from the transmitter", "Activity 37, blind; reviewed · FoamDielInt, transmitter 1, measured at 5 GHz · colour scale 1.0 to 3.2",
         3.2, box37, circles37, PAGE/"videos/a37_fresnel.mp4", truth=truth37)
    clips.append(("a37_fresnel.mp4", "A measured row: the rod is found, too far from the transmitter",
                  "Activity 37, the nested target, transmitter 1, measured. The first body takes the rod's material at the 3.2 bound; later bodies add a weak one and a second dense one. "
                  "No body is ever placed inside another, so the foam host is never drawn."))

    g, sid = CLIP_ROWS["guard40"]
    t, circles = truth40(g, sid), discs(A40, sid)
    committed = json.loads((A40/"maps/fit"/g/sid/"trajectory/inference.json").read_text())
    ahead = json.loads((A40/"maps/look_ahead"/g/sid/"record.json").read_text())
    clip([("Committed fit", fit_states(committed, x, y, load(A40/"maps/fit"/g/sid/"prediction.npz"), final(s40, "fit", g, sid)), "fit"),
          ("Look-ahead fit", fit_states(ahead, x, y, load(A40/"maps/look_ahead"/g/sid/"map.npz"), final(s40, "look_ahead", g, sid)), "fit")],
         "Look-ahead keeps a wrong pair on a one-disc row", f"Activity 40, blind; reviewed · +2.0, one disc ({sid}) · colour scale 1.0 to 5.0, the bound",
         5.0, box, circles, PAGE/"videos/a40_wrong_pair.mp4")
    clips.append(("a40_wrong_pair.mp4", "Look-ahead keeps a wrong pair on a one-disc row",
                  "Activity 40, +2.0, one disc: one of the four rows that break the guard (chosen as the one with the largest look-ahead area error). "
                  "The committed fit refuses its first body and returns nothing; look-ahead keeps a pair at the material bound of 5.0 that passes the held-out check. "
                  "Wrong pairs were already there in development; on fresh rows four fell on one-disc rows."))
    g, sid = CLIP_ROWS["dense44"]
    t, circles = load(A44/"truth_scoring_only"/g/f"{sid}.npz"), discs(A44, sid)
    committed = json.loads((A44/"maps/fit"/g/sid/"trajectory/inference.json").read_text())
    repaired = json.loads((A44/"maps/repaired"/g/sid/"record.json").read_text())
    if repaired["attempts"][0]["proposal"].get("took") != "exact_sizes":
        raise SystemExit("The clip rule needs a first body born by the exact scan.")
    clip([("Committed fit", fit_states(committed, x, y, load(A44/"maps/fit"/g/sid/"prediction.npz"), final(s44, "fit", g, sid)), "fit"),
          ("Repaired fit", fit_states(repaired, x, y, load(A44/"maps/repaired"/g/sid/"map.npz"), final(s44, "repaired", g, sid)), "fit")],
         "The repaired birth finds a dense disc", f"Activity 44, blind; reviewed · +2.0, one disc ({sid}) · colour scale 1.0 to {top(t):.1f}",
         top(t), box, circles, PAGE/"videos/a44_dense_disc.mp4")
    ones = [s_ for (m, g_, s_) in s44 if m == "fit" and g_ == g and s44[m, g_, s_]["discs"] == "1"]
    poor = {m: sum(float(s44[m, g, s_]["area_error"]) > .5 for s_ in ones) for m in ("fit", "repaired")}
    empty = sum(s44["fit", g, s_]["bodies"] == "0" for s_ in ones)
    clips.append(("a44_dense_disc.mp4", "The repaired birth finds a dense disc",
                  "Activity 44, +2.0, one disc. The repaired birth scans the exact field of a disc over three sizes and a ladder of materials, so its first body starts "
                  "inside the disc. On this row the committed fit's first body is born outside the disc and still reaches it. That is not typical: over the "
                  f"{len(ones)} one-disc rows at +2.0 the committed fit ends above 0.5 area error on {poor['fit']} ({empty} with nothing kept), the repaired fit on {poor['repaired']}. "
                  "Chosen as the median row by the repaired fit's area error, by a rule written before looking; one-disc rows are where the circle match is closest."))
    g, sid = CLIP_ROWS["empty44"]
    picked = sorted((s_ for s_ in ones if s44["fit", g, s_]["bodies"] == "0"), key=lambda s_: (float(s44["repaired", g, s_]["area_error"]), s_))
    if picked[(len(picked)-1)//2] != sid:
        raise SystemExit("The after-the-look clip row is not the stated rule's row.")
    t, circles = load(A44/"truth_scoring_only"/g/f"{sid}.npz"), discs(A44, sid)
    committed = json.loads((A44/"maps/fit"/g/sid/"trajectory/inference.json").read_text())
    repaired = json.loads((A44/"maps/repaired"/g/sid/"record.json").read_text())
    clip([("Committed fit", fit_states(committed, x, y, load(A44/"maps/fit"/g/sid/"prediction.npz"), final(s44, "fit", g, sid)), "fit"),
          ("Repaired fit", fit_states(repaired, x, y, load(A44/"maps/repaired"/g/sid/"map.npz"), final(s44, "repaired", g, sid)), "fit")],
         "Where the committed fit ends empty, the repaired birth finds the disc",
         f"Activity 44, blind; reviewed \u00b7 +2.0, one disc ({sid}) \u00b7 chosen after the look, illustration only \u00b7 colour scale 1.0 to {top(t):.1f}",
         top(t), box, circles, PAGE/"videos/a44_committed_empty.mp4")
    clips.append(("a44_committed_empty.mp4", "Where the committed fit ends empty, the repaired birth finds the disc",
                  "Activity 44, +2.0, one disc. Chosen after the look, illustration only: of the "
                  f"{len(picked)} one-disc rows at +2.0 where the committed fit ends empty, the median by the repaired fit's area error. "
                  "The committed fit's first body is born outside the disc, at the peak of the first-Born score map, and refused, so its map stays empty; the repaired birth starts a body "
                  "inside the disc and the fit holds it."))
    clip_html = "\n".join(f'<figure class="clip"><video controls muted loop playsinline preload="metadata" src="videos/{n}" width="880" height="500"></video>'
                          f'<figcaption><b>{esc(t)}.</b> {esc(c)}</figcaption></figure>' for n, t, c in clips)

    # --- header ---
    f12 = {a: a12["arms"][a]["clean"]["area_error_truth_level"]["mean"] for a in ("finalist", "april")}
    facts = [(f"{f12['finalist']:.3f} <span>vs {f12['april']:.3f}</span>", "Selector against the April network, 24 cylinder scenes, clean. Activity 12, rescored in 33; post hoc on area."),
             (f"{group_mean(s40, 'selector_look_ahead', 'control', 'area_error'):.3f} <span>vs {group_mean(s40, 'april', 'control', 'area_error'):.3f}</span>",
              "Selector on the look-ahead fit against the April network, 72 fresh control scenes. Activity 40; blind, reviewed; area a secondary."),
             (f"{mean(float(r['area_error_strongest']) for r in r37 if r['method'] == 'boundary_fit' and r['target'] == 'FoamDielInt'):.2f} <span>vs 1.00 empty</span>",
              "The fit on the measured nested target. Activity 37; blind, reviewed. Worse than drawing nothing."),
             (f"{d44['repaired', 'control'][0]:.3f} <span>vs {d44['april', 'control'][0]:.3f}</span>",
              "The repaired fit alone against the April network, 72 fresh disc control scenes: level on area; it leads on image error, the rule. Activity 44; blind, reviewed."),
             (f"{m39['floor']['all']:.3f} <span>vs {m39['committed']['all']:.3f}</span>",
              "The fit started at the truth against its own search, 360 rows. Activity 39; development; computed for this page.")]
    facts_html = "".join(f"<div><strong>{v}</strong><p>{esc(t)}</p></div>" for v, t in facts)
    half38, half40 = read38["eps_plus_0.5"]["selector"], read40["eps_plus_0.5"]["selector"]
    half44 = read44["eps_plus_0.5"]["selector"]
    lede = ("<b>Inside the training range the selector leads:</b> it has the lowest area error in all four blind sets of cylinder scenes, "
            "clear of the April network in three (activities 12, 40 and 44) and level with it in one (38). "
            f"<b>At +0.5 it leads in activities 40 and 44</b> (\u201c{esc(half40['wording'])}\u201d: image error {half40['mean_image_error']:.3f} and "
            f"{half44['mean_image_error']:.3f}, the second {.5-half44['mean_image_error']:.3f} under the line; area {group_mean(s40, 'selector_look_ahead', 'eps_plus_0.5', 'area_error'):.3f} and "
            f"{d44['selector_repaired', 'eps_plus_0.5'][0]:.3f} against April's {group_mean(s40, 'april', 'eps_plus_0.5', 'area_error'):.3f} and {d44['april', 'eps_plus_0.5'][0]:.3f}) "
            f"<b>and narrowly misses the recovery line in activity 38</b> (ahead of all three comparators, at image error {half38['mean_image_error']:.3f} against the rule's 0.5). "
            "<b>From +1.0 up nothing of ours recovers the scenes by the 0.5 line.</b> With the repaired birth (activity 44) ours is far ahead on area there, "
            f"{d44['repaired', 'eps_plus_1.0'][0]:.3f} and {d44['repaired', 'eps_plus_2.0'][0]:.3f} against {min(dense):.2f} to {max(dense):.2f}, but its image errors stay "
            "above the line, and April's area there is set largely by its 1.6 clamp. On measured data the fit draws worse than an empty map. "
            "<b>The training-free fit alone now leads in one place:</b> with the repaired change, its new birth and its look-ahead tested together, "
            "in the disc control on image error, the rule's reading; on area it is level with April there. "
            "<b>The circle match stands beside it:</b> the fit's start scans the exact field of discs on scenes of exact discs, the scenes' own model. "
            f"On the ellipse control, the only measure of how much that helps, the fit alone shows no advantage: {de44['repaired', 'control'][1]:.3f} against "
            f"{de44['april', 'control'][1]:.3f}, {iv(reade44['control']['fit']['comparator_minus_ours']['april']['image_error'])}. "
            "Plain look-ahead failed its one-disc guard on fresh rows; the repaired change's gain held on fresh discs and carried "
            "over to separated ellipses. Simulated data except activity 37; one transmitter, one frequency.")
    template = (Path(__file__).with_name("page_template.html")).read_text()
    page = (template.replace("{{TITLE}}", "Area error: the selector leads inside the training range; from +1.0 up nothing recovers by the 0.5 line")
            .replace("{{LEDE}}", lede).replace("{{FACTS}}", facts_html).replace("{{TRIO}}", trio).replace("{{TRIO_CAPTION}}", esc(trio_caption))
            .replace("{{ACTIVITIES}}", "\n".join(out[k] for k in ("a12", "a37", "a38", "a39", "a40", "a44")))
            .replace("{{CLIPS}}", clip_html).replace("{{SHIFTS}}", "".join(shifts)).replace("{{RECEIVERS}}", receivers_svg()))
    if "{{" in page:
        raise SystemExit("A placeholder was left in the page.")
    (PAGE/"index.html").write_text(page)
    sizes = {p.relative_to(PAGE).as_posix(): p.stat().st_size for p in sorted(PAGE.rglob("*")) if p.is_file()}
    print(f"{len(sizes)} files, {sum(sizes.values())/1e6:.2f} MB; videos", {k: f"{v/1e3:.0f} kB" for k, v in sizes.items() if k.endswith(".mp4")})


if __name__ == "__main__":
    main()
