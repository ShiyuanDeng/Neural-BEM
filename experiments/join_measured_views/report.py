"""Scores, reading rules, tables and the slide figure of the joined-views run. No fit.

It reads the run's records and maps and activity 37's saved maps, scores every map with activity 37's
scorer against the published circles, and applies the plan's reading rules as written.
Plan: docs/iterations/assess_shape_tracking_ideas/02_join_views_of_the_measured_nested_target/plan.md.

    PYTHONPATH=solvers:. python -m experiments.join_measured_views.report --run-date 2026-12-20
"""
import argparse
import json
from pathlib import Path

import numpy as np

from experiments.join_measured_views import run as J
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import truth as T

BODIES = T.PUBLISHED[J.TARGET]
ROD = np.array(BODIES[-1][:2])
LINE_M = .003                                          # the plan's 3 mm line
PAPER_AVERAGE, PAPER_DISC, ROD_ALONE = .566, .588, .475  # check 5 of the assessment
COMPARATORS = dict(network_april="April network (trained)", gaugal="GauGal", mrcsi="MR-CSI", bim="BIM")
FIGURES = (J.ROOT/"docs/iterations/assess_shape_tracking_ideas/02_join_views_of_the_measured_nested_target/figures")
# The project's figure palette. Each panel names its numbers in words; no reading rests on colour alone.
SURFACE, INK, MUTED, SPINE = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2"
BLUE, GREEN, ORANGE = "#2a78d6", "#1baf7a", "#eb6834"


def densest_body(bodies):
    """The plan's rule on a record's bodies: highest permittivity; within the tie, the largest area."""
    top = max(body["relative_permittivity"] for body in bodies)
    return max((body for body in bodies if body["relative_permittivity"] >= top-J.TIE), key=lambda body: body["radius_m"])


def scored(image, bodies):
    """Activity 37's scores of one map, and where its densest body sits."""
    row = T.score(image, BODIES)
    out = dict(image_error=row["image_error"], image_error_registered=row["image_error_registered"],
               rod_area_error=row["area_error_strongest"], whole_area_error=row["area_error_whole"])
    if bodies:
        body = densest_body(bodies)
        out.update(rod_offset_mm=float(1e3*np.linalg.norm(np.array(body["centre_m"])-ROD)), rod_radius_mm=1e3*body["radius_m"],
                   rod_permittivity=body["relative_permittivity"], bodies=len(bodies), nested=sum(body["nested"] for body in bodies))
    return out


def saved_view(view):
    """Activity 37's single-view fit of one view: its map, scores and bodies."""
    folder = J.SAVED/"maps/boundary_fit"/J.case(view)
    image = np.load(folder/"map.npz")["relative_permittivity"]
    record = json.loads((folder/"record.json").read_text())
    return dict(view=view, image=image, scene=json.loads((folder/"receipts/inference.json").read_text())["scene"],
                **scored(image, record["bodies"]))


def fit_row(folder, arm, first):
    """One fit of the run, scored. A failed or missing fit has no scores."""
    path = folder/arm/J.name(arm, first)
    if not (path/"record.json").is_file():
        return dict(arm=arm, first=first, status="not run")
    record = json.loads((path/"record.json").read_text())
    row = dict(arm=arm, first=first, status=record["status"])
    if record["status"] != "ok":
        return dict(row, error=record.get("error", "")[-300:])
    image = np.load(path/"map.npz")["relative_permittivity"]
    misfit = record["relative_misfit_by_view"]
    kept = misfit["start"] if record["kept"] == "start" else misfit["offered"]
    row.update(views=record["views"], stop=record["stop_reason"], kept=record["kept"], kept_reason=record["kept_reason"],
               stages=[(stage["stage"], stage["reason"]) for stage in record["stages"]], work_units=record["work_units"],
               warmup=warmup_state(path),
               seconds=record["wall_seconds"], image=image, scene=record["scene"], start_scene=record["start"]["scene"],
               misfit_start=misfit["start"], misfit_kept=kept,
               fitted_misfit=float(np.sqrt(J.misfit(kept, record["views"]))), **scored(image, record["bodies"]))
    return row


def warmup_state(path):
    """Where a fit stood after its band-1 warm-up on the first row alone: the state the stage on all rows started from."""
    from bem_inverse import single_view as SV
    from bem_inverse.region_scene import RegionScene
    from experiments.test_measured_fresnel_targets.run_fit import bodies
    receipt = path/"receipts/accepted.json"
    if not receipt.is_file():
        return None
    state = next((row for row in json.loads(receipt.read_text()) if row["stage"] == "full_real" and row["status"] == "initial"), None)
    if state is None:
        return None
    scene = RegionScene.from_record(state["scene"])
    x, y = np.meshgrid(*R.grid_axes(), indexing="xy")
    row = scored(SV.rasterize_scene(scene, x, y, 1.0), bodies(scene))
    return {key: row[key] for key in ("image_error", "rod_offset_mm", "rod_radius_mm")}


def warmup_table(arms):
    """After the warm-up on view j's row alone, before any other row is fitted."""
    lines = ["| Arm | Rod centre off after the warm-up on one row, mm (by first view) | Within 3 mm | Image error then, mean [lowest, highest] |",
             "|---|---|---|---|"]
    for arm, rows in arms.items():
        states = [row["warmup"] for row in rows if row["status"] == "ok" and row.get("warmup")]
        if states:
            offsets = ", ".join(format(state["rod_offset_mm"], ".1f") for state in states)
            inside = sum(state["rod_offset_mm"] <= 1e3*LINE_M for state in states)
            lines.append(f"| `{arm}` | {offsets} | {inside} of {len(states)} | {spread(states, 'image_error')} |")
    return lines


def row_table(arms):
    """The plan's per-row report: each fitted row's misfit beside the ``one`` fit's misfit on its own row."""
    own = {row["first"]: row["misfit_kept"][row["first"]-1] for row in arms["one"] if row["status"] == "ok"}
    joint = [arm for arm in arms if arm != "one"]
    lines = ["| Row | `one` on its own row | "+" | ".join(f"`{arm}`" for arm in joint)+" |", "|---|---|"+"---|"*len(joint)]
    raised = {arm: [0, 0] for arm in joint}
    for view in range(1, J.VIEWS+1):
        cells = []
        for arm in joint:
            values = [row["misfit_kept"][view-1] for row in arms[arm] if row["status"] == "ok" and view in row["views"]]
            raised[arm][0] += sum(value > own[view]+1e-12 for value in values)
            raised[arm][1] += len(values)
            cells.append("–" if not values else f"{np.mean(values):.3f} [{min(values):.3f}, {max(values):.3f}]")
        lines.append(f"| {view} | {own[view]:.3f} | "+" | ".join(cells)+" |")
    lines.append("| **Fitted rows above their `one` misfit** | | "+" | ".join(f"**{a} of {b}**" for a, b in raised.values())+" |")
    return lines, {arm: dict(raised=a, of=b) for arm, (a, b) in raised.items()}


def range_rule(rows):
    """The plan's 3 mm line: at least six of the eight fits of an arm."""
    inside = sum(row.get("rod_offset_mm", np.inf) <= 1e3*LINE_M for row in rows)
    return dict(within_3_mm=inside, of=len(rows), passes=bool(len(rows) == 8 and inside >= 6))


def mean(rows, key):
    values = [row[key] for row in rows if key in row]
    return None if not values else float(np.mean(values))


def verdict(arms):
    """The plan's reading rules, as written."""
    eight, two = range_rule(arms["eight"]), range_rule(arms["two"])
    error = mean(arms["eight"], "image_error")
    if eight["passes"] and two["passes"]:
        reading = "joining fixes the range"
    elif eight["passes"]:
        reading = "the eight-view fit balances; a range fix is not shown"
    else:
        reading = "no gain from joining"
    return dict(range_rule=dict(eight=eight, two=two, reading=reading),
                beats_joining_on_paper=bool(error is not None and error < PAPER_AVERAGE),
                draws_foam_material_bodies=bool(error is not None and error < ROD_ALONE),
                eight_mean_image_error=error, bars=dict(maps_averaged=PAPER_AVERAGE, one_disc=PAPER_DISC, rod_alone=ROD_ALONE),
                densest=dict(range_rule(arms["densest"]), reading="joining fixes the range of a lone body"
                             if range_rule(arms["densest"])["passes"] else "not shown"),
                rod_in_host=dict(diagnostic=True, rod_inside_host=sum(row.get("nested", 0) == 1 for row in arms["rod_in_host"]),
                                 of=len(arms["rod_in_host"])))


def averaged(method):
    """A comparator's eight saved single-view maps, averaged pixel by pixel, and its single-view mean score."""
    maps = [T.clip(np.load(J.SAVED/"maps"/method/J.case(view)/"map.npz")["relative_permittivity"]) for view in range(1, J.VIEWS+1)]
    return np.mean(maps, axis=0), float(np.mean([T.score(m, BODIES)["image_error"] for m in maps]))


def spread(rows, key, digits=3, scale=1.):
    values = [scale*row[key] for row in rows if key in row]
    if not values:
        return "–"
    return f"{np.mean(values):.{digits}f} [{min(values):.{digits}f}, {max(values):.{digits}f}]"


def arm_table(arms, single):
    lines = ["| Arm | Rows | Start | Image error, mean [lowest, highest] | Rod centre off, mm | Within 3 mm | Rod area error | Whole-target area error | "
             "Misfit on the fitted rows | Returned: last / earlier / start |", "|---|---|---|---|---|---|---|---|---|---|",
             f"| Activity 37, each view alone | 1 | centred box | {spread(single, 'image_error')} | {spread(single, 'rod_offset_mm', 1)} | "
             f"{range_rule(single)['within_3_mm']} of 8 | {spread(single, 'rod_area_error')} | {spread(single, 'whole_area_error')} | – | – |"]
    for arm, rows in arms.items():
        done = [row for row in rows if row["status"] == "ok"]
        kept = [sum(row["kept"] == label for row in done) for label in ("endpoint", "earlier", "start")]
        lines.append(f"| `{arm}` | {len(J.ARMS[arm][0])} | {J.ARMS[arm][1]} | {spread(done, 'image_error')} | {spread(done, 'rod_offset_mm', 1)} | "
                     f"{range_rule(done)['within_3_mm']} of {len(done)} | {spread(done, 'rod_area_error')} | {spread(done, 'whole_area_error')} | "
                     f"{spread(done, 'fitted_misfit', 2)} | {kept[0]} / {kept[1]} / {kept[2]} |")
    return lines


def fit_table(arms):
    lines = ["| Arm | First view | Stop | Returned | Image error | Rod centre off, mm | Rod radius, mm | Rod permittivity | Bodies | "
             "Misfit on its fitted rows: start to returned | Seconds |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for arm, rows in arms.items():
        for row in rows:
            if row["status"] != "ok":
                lines.append(f"| `{arm}` | {row['first']} | {row['status']} | | | | | | | | |")
                continue
            before = float(np.sqrt(J.misfit(row["misfit_start"], row["views"])))
            lines.append(f"| `{arm}` | {row['first']} | {row['stop']}; last stage {row['stages'][-1][1]} | {row['kept']} | {row['image_error']:.3f} | {row['rod_offset_mm']:.1f} | "
                         f"{row['rod_radius_mm']:.1f} | {row['rod_permittivity']:.2f} | {row['bodies']} | {before:.2f} to {row['fitted_misfit']:.2f} | "
                         f"{row['seconds']:.0f} |")
    return lines


def misfit_table(arms):
    """Each joint arm's misfit on a row it fitted, beside the ``one`` fit's misfit on its own row."""
    own = {row["first"]: row["misfit_kept"][row["first"]-1] for row in arms["one"] if row["status"] == "ok"}
    lines = ["| Arm | Misfit on the fitted rows: mean of the rows, pooled over fits [lowest, highest] | The `one` fits on their own rows | Misfit on rows not fitted |",
             "|---|---|---|---|"]
    for arm, rows in arms.items():
        fitted, held = [], []
        for row in (r for r in rows if r["status"] == "ok"):
            fitted += [row["misfit_kept"][view-1] for view in row["views"]]
            held += [row["misfit_kept"][view-1] for view in range(1, J.VIEWS+1) if view not in row["views"]]
        text = lambda values: "–" if not values else f"{np.mean(values):.2f} [{min(values):.2f}, {max(values):.2f}]"
        lines.append(f"| `{arm}` | {text(fitted)} | {text(list(own.values()))} | {text(held)} |")
    return lines


def outlines(scene, count=256):
    """Each body's wall as millimetre points, with its permittivity."""
    from bem_inverse.continuation.geometry import values
    out = []
    for interface in scene["interfaces"]:
        c = np.array(interface["coefficients"]["real"])+1j*np.array(interface["coefficients"]["imag"])
        z = 1e3*values(c, count)
        out.append((np.r_[z, z[:1]], scene["materials"][scene["regions"][interface["inside"]]]))
    return out


def figure(arms, single, comparators, path):
    """One 16:9 slide: the truth, one view alone, eight maps averaged, and the three eight-view fits; beside them the image errors."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle
    cmap = LinearSegmentedColormap.from_list("permittivity", [SURFACE, "#9cc3ee", BLUE, "#123a6b"])
    x, y = R.grid_axes()
    extent = 1e3*np.array([x[0]-(x[1]-x[0])/2, x[-1]+(x[1]-x[0])/2, y[-1]+(y[1]-y[0])/2, y[0]-(y[1]-y[0])/2])
    paper = np.mean([T.clip(row["image"]) for row in single], axis=0)
    paper_error = T.score(paper, BODIES)["image_error"]
    done = {arm: [row for row in rows if row["status"] == "ok"] for arm, rows in arms.items()}
    sources = [R.read_row(J.SAVED/"inputs"/f"{J.case(view)}.npz")["sources_m"][0] for view in range(1, J.VIEWS+1)]

    def typical(rows):
        """The fit whose image error is the median of its arm."""
        return sorted(rows, key=lambda row: row["image_error"])[(len(rows)-1)//2]

    def dense_only(scene):
        walls = outlines(scene)
        top = max(value for _, value in walls)
        return [max((wall for wall in walls if wall[1] >= top-J.TIE), key=lambda wall: np.ptp(wall[0].real))]

    def numbers(rows):
        return (f"image error {np.mean([r['image_error'] for r in rows]):.2f}",
                f"rod {np.mean([r['rod_offset_mm'] for r in rows]):.1f} mm off; within 3 mm in {range_rule(rows)['within_3_mm']} of {len(rows)}")

    panels = [dict(title="Truth", sub="published: rod 3.0 in foam 1.45", image=T.raster(BODIES), walls=[], text=("", "")),
              dict(title="One view alone", sub="map: view 1 (thick tick); ticks: the 8 transmitters", image=single[0]["image"],
                   walls=[wall for row in single for wall in dense_only(row["scene"])], ticks=True,
                   text=(f"image error {np.mean([r['image_error'] for r in single]):.2f}",
                         f"rod {min(r['rod_offset_mm'] for r in single):.0f} to {max(r['rod_offset_mm'] for r in single):.0f} mm off,\nalong the line of sight")),
              dict(title="8 maps averaged", sub="on paper, no joint fit", image=paper, walls=[],
                   text=(f"image error {paper_error:.2f}", "the eight range errors cancel"))]
    for arm, title, sub, every in (("eight", "8 views fitted: own bodies", "start: each view's own bodies; they collide", False),
                                   ("densest", "8 views fitted: dense body", "start: the dense body alone", False),
                                   ("rod_in_host", "8 views fitted: host offered", "diagnostic start: a disc around the rod", True)):
        rows = done.get(arm) or []
        if rows:
            walls = [wall for row in rows for wall in (outlines(row["scene"]) if every else dense_only(row["scene"]))]
            panels.append(dict(title=title, sub=sub, image=typical(rows)["image"], walls=walls, text=numbers(rows)))
    fig = plt.figure(figsize=(13.33, 7.5), facecolor=SURFACE)
    grid = fig.add_gridspec(2, 4, width_ratios=[1, 1, 1, 1.22], left=.018, right=.985, top=.835, bottom=.105, wspace=.07, hspace=.3)
    shown = None
    for index, panel in enumerate(panels):
        ax = fig.add_subplot(grid[index//3, index % 3])
        ax.set_facecolor(SURFACE)
        shown = ax.imshow(T.clip(panel["image"]), cmap=cmap, vmin=R.RANGE[0], vmax=R.RANGE[1], extent=extent, interpolation="nearest")
        for cx, cy, radius, _ in BODIES:                       # the published circles on every panel
            ax.add_patch(Circle((1e3*cx, 1e3*cy), 1e3*radius, fill=False, ec=INK, lw=1.25, ls=(0, (4, 2.5)), zorder=5))
        for z, permittivity in panel["walls"]:
            ax.plot(z.real, z.imag, color=ORANGE if permittivity > 2.2 else GREEN, lw=1.5, alpha=.95, zorder=6)
        if panel.get("ticks"):
            for number, source in enumerate(sources):
                way = source/np.linalg.norm(source)
                ax.plot(*np.outer([74., 66.], way).T, color=INK if number == 0 else MUTED, lw=3. if number == 0 else 1.3, zorder=7,
                        solid_capstyle="butt")
        ax.set_xlim(-75, 75), ax.set_ylim(-75, 75), ax.set_aspect("equal")
        ax.set_xticks([]), ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color(SPINE)
        ax.set_title(panel["title"], fontsize=12.5, fontweight="bold", color=INK, pad=19, loc="left")
        ax.text(0., 1.025, panel["sub"], transform=ax.transAxes, ha="left", va="bottom", fontsize=8.6, color=MUTED)
        label = dict(transform=ax.transAxes, ha="left", color=INK, zorder=8, bbox=dict(fc=SURFACE, ec="none", pad=1.5, alpha=.9))
        if panel["text"][0]:
            ax.text(.03, .965, panel["text"][0], va="top", fontsize=12.5, fontweight="bold", **label)
            ax.text(.03, .035, panel["text"][1], va="bottom", fontsize=8.5, linespacing=1.25, **label)
    side = grid[:, 3].subgridspec(3, 1, height_ratios=[3.0, 2.3, .12], hspace=.5)
    # Image errors as bars: our fits, then every method's eight single-view maps averaged.
    ax = fig.add_subplot(side[0])
    ax.set_facecolor(SURFACE)
    ours = [("one view alone", np.mean([r["image_error"] for r in single]))]
    diagnostic = "8 views, host (diagnostic)"
    for arm, label in (("eight", "8 views, own bodies"), ("densest", "8 views, dense body"), ("rod_in_host", diagnostic)):
        if done.get(arm):
            ours.append((label, np.mean([r["image_error"] for r in done[arm]])))
    others = [("ours", paper_error)]+[(label.replace(" (trained)", ""), value["eight_maps_averaged"]) for label, value in comparators.items()]
    others = [others[0]]+sorted(others[1:], key=lambda item: -item[1])
    rows = [("Our boundary fit", None), *ours, ("", None), ("8 single-view maps averaged (no joint fit)", None), *others]
    position = len(rows)
    for label, value in rows:
        position -= 1
        if value is None:
            ax.text(-.8, position, label, ha="left", va="center", fontsize=9.6, fontweight="bold", color=INK, clip_on=False)
            if not label:
                ax.text(.975, position, "empty map = 1", ha="right", va="center", fontsize=8.3, color=MUTED)
            continue
        if label == diagnostic:                                 # a diagnostic, not one of the plan's arms: outlined and hatched
            ax.barh(position, value, height=.56, facecolor=SURFACE, edgecolor=BLUE, hatch="////", linewidth=1.3, zorder=3)
        else:
            ax.barh(position, value, height=.56, color=BLUE if (label, value) in ours else SPINE, zorder=3)
        ax.text(-.03, position, label, ha="right", va="center", fontsize=9.3, color=INK)
        ax.text(value+.02, position, f"{value:.2f}", ha="left", va="center", fontsize=9.6, color=INK, zorder=4,
                bbox=dict(fc=SURFACE, ec="none", pad=.8))
    ax.axvline(1., color=MUTED, lw=1., ls=(0, (2, 2)), zorder=2)
    ax.set_xlim(0, 1.3), ax.set_ylim(-.6, len(rows)-.2)
    ax.set_yticks([]), ax.set_xticks([0, .5, 1.])
    ax.tick_params(labelsize=8.5, colors=MUTED, length=0)
    ax.set_xlabel("image error (lower is better)", fontsize=9, color=MUTED)
    for name_, spine in ax.spines.items():
        spine.set_visible(name_ == "bottom")
        spine.set_color(SPINE)
    box = ax.get_position()
    ax.set_position([box.x0+.105, box.y0, box.width-.105, box.height])
    # What the host fit returned, beside the published values, and the line legend.
    ax = fig.add_subplot(side[1])
    ax.axis("off")
    lines = []
    if done.get("rod_in_host"):
        host = [max(outline_bodies(row["scene"]), key=lambda body: body["radius_mm"]) for row in done["rod_in_host"]]
        rod = done["rod_in_host"]
        lines = ["With a host offered, all 8 starts end at one scene:",
                 f"rod radius {np.mean([r['rod_radius_mm'] for r in rod]):.1f} mm (published 15.5)",
                 f"foam radius {np.mean([b['radius_mm'] for b in host]):.1f} mm (40), permittivity {np.mean([b['permittivity'] for b in host]):.2f} (1.45)",
                 f"rod permittivity {np.mean([r['rod_permittivity'] for r in rod]):.2f}, the upper limit (3.0)",
                 f"misfit on the 8 measured rows {np.mean([r['fitted_misfit'] for r in rod]):.0%}"]
        states = [r["warmup"] for r in rod if r.get("warmup")]
        placed = sorted(state["rod_offset_mm"] for state in states if state["rod_offset_mm"] <= 1e3*LINE_M)
        if placed:
            lines.append(f"One view with the host already puts the rod\nwithin {placed[-1]:.1f} mm in {len(placed)} of {len(states)} starts (one-row warm-up)")
    for number, line in enumerate(lines):
        ax.text(0., 1.04-.098*number, line, transform=ax.transAxes, ha="left", va="top", fontsize=9.1, color=INK,
                fontweight="bold" if number in (0, 5) else "normal", linespacing=1.25)
    ax.legend(handles=[Line2D([], [], color=INK, lw=1.25, ls=(0, (4, 2.5)), label="published rod and foam"),
                       Line2D([], [], color=ORANGE, lw=1.6, label="fitted wall, dense body"),
                       Line2D([], [], color=GREEN, lw=1.6, label="fitted wall, host")],
              loc="lower left", bbox_to_anchor=(-.02, -.2), ncol=1, frameon=False, fontsize=9, labelcolor=INK, handlelength=2.4,
              title="Outlines: fits from all eight starts", title_fontsize=9, alignment="left")
    cax = fig.add_subplot(side[2])
    bar = fig.colorbar(shown, cax=cax, orientation="horizontal")
    bar.set_label("relative permittivity", fontsize=8.8, color=MUTED)
    bar.ax.xaxis.set_label_position("top")
    bar.ax.tick_params(labelsize=8.3, colors=MUTED, length=2)
    bar.outline.set_edgecolor(SPINE)
    fig.text(.018, .955, "Measured rod-in-foam target: one view alone, and eight views fitted together", ha="left", va="center",
             fontsize=17, fontweight="bold", color=INK)
    fig.text(.018, .912, "FoamDielInt of the Fresnel database, 5 GHz, eight single-transmitter rows of 241 receivers. Our boundary fit, 20 December 2026.",
             ha="left", va="center", fontsize=10.5, color=MUTED)
    fig.text(.018, .032, "Image error: map minus truth over truth minus background. Development rows, scored before. The host (hatched bar) is offered by a fixed "
             "rule chosen after seeing the target's class: a diagnostic, not an advantage claim.\nGrey bars are pixel averages of saved single-view maps; MR-CSI, BIM "
             "and GauGal can take all views at once and were not run so. By the plan's fixed rule the fit from each view's own bodies reads \"no gain\".",
             ha="left", va="center", fontsize=8.1, color=MUTED, linespacing=1.35)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, facecolor=SURFACE)
    plt.close(fig)
    return path


def outline_bodies(scene):
    """Area radius and permittivity of each body of a scene record."""
    out = []
    for z, permittivity in outlines(scene, 1024):
        w = z[:-1]
        area = .5*abs(np.sum(w.real*np.roll(w.imag, -1)-np.roll(w.real, -1)*w.imag))
        out.append(dict(radius_mm=float(np.sqrt(area/np.pi)), permittivity=permittivity))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-date", required=True)
    parser.add_argument("--no-figure", action="store_true")
    args = parser.parse_args()
    folder = J.OUT/f"{args.run_date}_join_measured_views"
    single = [saved_view(view) for view in range(1, J.VIEWS+1)]
    arms = {arm: [fit_row(folder, arm, first) for first in range(1, J.VIEWS+1)] for arm in J.ARMS}
    replays = [json.loads(path.read_text()) for path in sorted((folder/"replay").glob("*/record.json"))]
    result = verdict({arm: [row for row in rows if row["status"] == "ok"] for arm, rows in arms.items()})
    comparators = {}
    for method, label in COMPARATORS.items():
        image, alone = averaged(method)
        both = T.score(image, BODIES)
        comparators[label] = dict(each_view_alone=alone, eight_maps_averaged=both["image_error"],
                                  eight_maps_averaged_registered=both["image_error_registered"])
    drop = ("image", "scene", "start_scene")
    summary = dict(run=dict(replays=len(replays), replays_exact=sum(r["exact"] for r in replays),
                            fits={arm: dict(ok=sum(row["status"] == "ok" for row in rows), failed=sum(row["status"] == "failed" for row in rows),
                                            not_run=sum(row["status"] == "not run" for row in rows)) for arm, rows in arms.items()},
                            seconds=sum(row.get("seconds", 0.) for rows in arms.values() for row in rows)+sum(r["wall_seconds"] for r in replays)),
                   verdict=result, comparators_pixel_averages=comparators,
                   single_view=[{k: v for k, v in row.items() if k not in drop} for row in single],
                   arms={arm: [{k: v for k, v in row.items() if k not in drop} for row in rows] for arm, rows in arms.items()})
    per_row, raised = row_table(arms)
    summary["fitted_rows_above_their_one_misfit"] = raised
    summary["after_the_warmup_on_one_row"] = {arm: [row.get("warmup") for row in rows] for arm, rows in arms.items()}
    text = ["## Run", "", str(summary["run"]), "", "## Verdict", "", json.dumps(result, indent=1), "", "## Arms", "", *arm_table(arms, single), "",
            "## Misfit", "", *misfit_table(arms), "", "## Misfit row by row, against the `one` fit of that row", "", *per_row, "",
            "## After the warm-up on the first row alone", "", *warmup_table(arms), "",
            "## Comparators, pixel averages of saved single-view maps (not run jointly)", "",
            *[f"- {label}: each view alone {value['each_view_alone']:.3f}, eight maps averaged {value['eight_maps_averaged']:.3f} "
              f"(registered {value['eight_maps_averaged_registered']:.3f})" for label, value in comparators.items()], "",
            "## Registered image error (best shift of the circles within 5 mm)", "",
            *[f"- `{arm}`: {spread([row for row in rows if row['status'] == 'ok'], 'image_error_registered')}" for arm, rows in arms.items()],
            f"- Activity 37, each view alone: {spread(single, 'image_error_registered')}", "", "## Every fit", "", *fit_table(arms), ""]
    (folder/"summary.json").write_text(json.dumps(J.portable(summary), indent=1, allow_nan=False)+"\n")
    (folder/"summary.md").write_text("\n".join(text))
    print("\n".join(text))
    if not args.no_figure:
        print("figure:", figure(arms, single, comparators, FIGURES/"joined_views.png"))


if __name__ == "__main__":
    main()
