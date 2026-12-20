"""Scores, the choice by misfit, reading rules, tables and figures of activity 04. No fit.

It reads the run's records and maps, and activity 02's and 37's saved ones, scores every returned scene
with activity 37's scorer against the published circles, and applies the plan's rules as written.
Plan: docs/iterations/assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/plan.md.

    PYTHONPATH=solvers:. python -m experiments.join_measured_views.report_candidates --run-date 2026-12-20
"""
import argparse
import json
from pathlib import Path

import numpy as np

from experiments.join_measured_views import candidates as C
from experiments.join_measured_views import report as P
from experiments.join_measured_views import run as J
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import truth as T

LINE_MM = 3.                                            # the 3 mm line of activity 02
IMAGE_BAR = .373                                        # the eight-view host fit's 0.323 plus 0.05, one-sided
LEFT_OFF = (3, 4, 7)                                    # the hosted starts the one-row warm-up left off
GUARD, PICKS_WELL = 1.05, .02
PAPER = dict(FoamDielInt=.566, FoamDielExt=.770, FoamTwinDiel=.810)      # our single-view maps averaged
ALONE = dict(FoamDielInt=1.069, FoamDielExt=1.161, FoamTwinDiel=1.090)   # each view alone, activity 37
WARMUP_OF = dict(host_1view="rod_in_host", host_2views="rod_in_host", host_4views="rod_in_host", lone_2views="densest")
FIGURES = (J.ROOT/"docs/iterations/assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/figures")
ROD = np.array(T.PUBLISHED["FoamDielInt"][-1][:2])


def rms(values):
    """The plan's misfit of a scene: square root of the mean of the squared per-row relative misfits."""
    return float(np.sqrt(np.mean(np.square(values))))


def geometry_ok(target, scene):
    """Activity 37's geometry check of a returned scene."""
    from bem_inverse import single_view as SV
    from bem_inverse.inclusion_geometry import endpoint_bounds
    from bem_inverse.region_scene import RegionScene
    wavelength = 2*np.pi/float(R.read_row(J.SAVED/"inputs"/f"{C.case(target, 1)}.npz")["wavenumber_per_m"])
    return bool(endpoint_bounds(RegionScene.from_record(scene), bounds_m=R.BOX_M, wavelength_m=wavelength, resolution=SV.NODES)["ok"])


def load(run_name):
    """Every slot of the plan with its record; a pointer is followed to the fit it names."""
    rows = []
    for slot in C.resolved(run_name):
        own = J.OUT/run_name/C.folder_of(slot)
        row = dict(part=slot["part"], target=slot["target"], name=slot["name"], view=slot["view"], kind=slot["kind"],
                   folder=str(own.relative_to(J.OUT)), status="not run")
        if (own/"record.json").is_file():
            row["status"] = json.loads((own/"record.json").read_text())["status"]
        source = J.OUT/slot["points_to"] if slot["kind"] == "pointer" else own
        row["fit_folder"] = str(source.relative_to(J.OUT))
        if slot["kind"] == "no_valid_start":
            row.update(status="no_valid_start", reason=slot.get("reason"))
        elif (source/"record.json").is_file():
            record = json.loads((source/"record.json").read_text())
            if record["status"] == "ok":
                image = np.load(source/"map.npz")["relative_permittivity"]
                misfit = record["relative_misfit_by_view"]
                kept = misfit["start"] if record["kept"] == "start" else misfit["offered"]
                score = T.score(image, T.PUBLISHED[slot["target"]])
                row.update(status="ok" if slot["kind"] == "fit" else "pointer", fitted="ok", views=record["views"], stop=record["stop_reason"],
                           kept=record["kept"], last_stage=record["stages"][-1]["reason"] if record["stages"] else None,
                           work_units=record["work_units"], seconds=record["wall_seconds"], image=image, scene=record["scene"],
                           bodies=record["bodies"], walls=len(record["scene"]["interfaces"]), misfit_by_view=kept,
                           misfit=rms(kept), misfit_fitted=rms([kept[v-1] for v in record["views"]]),
                           geometry_ok=geometry_ok(slot["target"], record["scene"]),
                           image_error=score["image_error"], image_error_registered=score["image_error_registered"],
                           strongest_area_error=score["area_error_strongest"], whole_area_error=score["area_error_whole"])
                if slot["target"] == "FoamDielInt":
                    body = P.densest_body(record["bodies"])
                    row.update(rod_offset_mm=float(1e3*np.linalg.norm(np.array(body["centre_m"])-ROD)), rod_radius_mm=1e3*body["radius_m"],
                               rod_permittivity=body["relative_permittivity"])
            elif row["status"] != "pointer" or record["status"] != "ok":
                row.update(status=record["status"], reason=record.get("reason") or record.get("error", "")[-300:])
        rows.append(row)
    return rows


# Part A ------------------------------------------------------------------------------------------------------------

def warmup(folder):
    """Where a fit stood after its band-1 warm-up on the first row, and that stage's losses."""
    state = P.warmup_state(folder)
    receipt = folder/"receipts/accepted.json"
    losses = [row["loss"] for row in json.loads(receipt.read_text()) if row["stage"] == "warmup_real"] if receipt.is_file() else None
    return state, losses


def part_a(rows):
    """Each arm by the plan's rules: the 3 mm line, the one-sided image-error bar, and the starts brought back."""
    out = {}
    for arm in C.PART_A:
        fits = [row for row in rows if row["part"] == "part_a" and row["name"] == arm and row.get("fitted") == "ok"]
        for row in fits:
            state, losses = warmup(J.OUT/row["fit_folder"])
            saved = J.OUT/C.ACTIVITY_02.name/WARMUP_OF[arm]/J.name(WARMUP_OF[arm], row["view"])
            row.update(warmup=state, warmup_repeats=bool(losses is not None and losses == warmup(saved)[1]))
        inside = [row["view"] for row in fits if row["rod_offset_mm"] <= LINE_MM]
        error = None if not fits else float(np.mean([row["image_error"] for row in fits]))
        line, bar = len(fits) == 8 and len(inside) >= 6, error is not None and error <= IMAGE_BAR
        back = [view for view in LEFT_OFF if view in inside]
        reading = dict(fits=len(fits), within_3_mm=len(inside), views_within=inside, mean_image_error=error, passes_line=bool(line),
                       passes_image_bar=bool(bar), warmups_repeat=sum(row["warmup_repeats"] for row in fits))
        if arm == "host_1view":
            reading["reading"] = "the host alone does it" if line and bar else "joining is needed"
        elif arm in ("host_2views", "host_4views"):
            reading.update(brought_back=back, reading=f"{len(C.PART_A[arm][0])} views are enough with a host"
                           if line and bar and len(back) == len(LEFT_OFF) else "not enough by the rule")
        else:
            reading["reading"] = "two views fix the range of a lone body" if line else "not shown"
        out[arm] = reading
    return out


def part_a_table(rows, readings):
    lines = ["| Arm | First view | After the warm-up on one row: rod off, mm | At the end: rod off, mm | Image error | Rod radius, mm | Misfit on its rows | "
             "Stop | Returned | Warm-up repeats activity 02 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for arm in C.PART_A:
        for row in (r for r in rows if r["part"] == "part_a" and r["name"] == arm):
            if row.get("fitted") != "ok":
                lines.append(f"| `{arm}` | {row['view']} | | {row['status']} | | | | | | |")
                continue
            state = row.get("warmup") or {}
            lines.append(f"| `{arm}` | {row['view']} | {state.get('rod_offset_mm', float('nan')):.1f} | {row['rod_offset_mm']:.1f} | {row['image_error']:.3f} | "
                         f"{row['rod_radius_mm']:.1f} | {row['misfit_fitted']:.3f} | {row['stop']}; last stage {row['last_stage']} | {row['kept']} | "
                         f"{'yes' if row.get('warmup_repeats') else 'no'} |")
    return lines


# Part B ------------------------------------------------------------------------------------------------------------

def choose(scenes):
    """The plan's choice: lowest misfit; within 1.05 times it the fewest walls, then the lowest misfit. Geometry failures are left out."""
    allowed = [row for row in scenes if row["geometry_ok"]]
    if not allowed:
        return None
    lowest = min(row["misfit"] for row in allowed)
    return min((row for row in allowed if row["misfit"] <= GUARD*lowest), key=lambda row: (row["walls"], row["misfit"]))


def part_b(rows):
    out = {}
    for target in C.TARGETS:
        scenes, seen = [], set()
        for row in rows:
            if row["part"] == "part_b" and row["target"] == target and row.get("fitted") == "ok" and row["fit_folder"] not in seen:
                seen.add(row["fit_folder"])                    # a fit shared by two candidates counts once
                scenes.append(row)
        chosen = choose(scenes)
        oracle = min(scenes, key=lambda row: row["image_error"]) if scenes else None
        reading = dict(returned_scenes=len(scenes), left_out_by_geometry=sum(not row["geometry_ok"] for row in scenes))
        if chosen is not None:
            keys = ("name", "view", "walls", "misfit", "image_error", "image_error_registered", "strongest_area_error", "whole_area_error", "fit_folder")
            reading.update(chosen={key: chosen[key] for key in keys}, oracle={key: oracle[key] for key in keys},
                           picks_well=bool(chosen["image_error"] <= oracle["image_error"]+PICKS_WELL),
                           helps=bool(chosen["image_error"] < PAPER[target]), paper_bar=PAPER[target], each_view_alone=ALONE[target])
        out[target] = reading
    return out


def candidate_table(rows, target):
    lines = ["| Candidate | Starts fitted | Shared with another | No valid start | Lowest misfit | Image error at that misfit | Image error, lowest to highest | "
             "Left out by the geometry check |", "|---|---|---|---|---|---|---|---|"]
    for name in C.CANDIDATES:
        mine = [row for row in rows if row["part"] == "part_b" and row["target"] == target and row["name"] == name]
        done = [row for row in mine if row.get("fitted") == "ok"]
        best = min(done, key=lambda row: row["misfit"]) if done else None
        lines.append(f"| `{name}` | {sum(row['kind'] == 'fit' for row in done)} | {sum(row['kind'] == 'pointer' for row in done)} | "
                     f"{sum(row['status'] == 'no_valid_start' for row in mine)} | "
                     + ("– | – | – | – |" if best is None else
                        f"{best['misfit']:.3f} (view {best['view']}) | {best['image_error']:.3f} | "
                        f"{min(r['image_error'] for r in done):.3f} to {max(r['image_error'] for r in done):.3f} | {sum(not r['geometry_ok'] for r in done)} |"))
    return lines


def scene_table(rows, target):
    lines = ["| Candidate | First view | Walls | Misfit over all rows | Image error | Registered | Strongest-body area error | Whole-target area error | "
             "Stop | Returned | Geometry check |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in sorted((r for r in rows if r["part"] == "part_b" and r["target"] == target and r.get("fitted") == "ok"), key=lambda r: r["misfit"]):
        note = "" if row["kind"] == "fit" else " (shared fit)"
        lines.append(f"| `{row['name']}`{note} | {row['view']} | {row['walls']} | {row['misfit']:.3f} | {row['image_error']:.3f} | "
                     f"{row['image_error_registered']:.3f} | {row['strongest_area_error']:.3f} | {row['whole_area_error']:.3f} | "
                     f"{row['stop']}; last stage {row['last_stage']} | {row['kept']} | {'passes' if row['geometry_ok'] else '**fails: left out**'} |")
    return lines


# Figures -----------------------------------------------------------------------------------------------------------

def target_figure(rows, target, reading, path):
    """One slide per target: the truth, one view alone, the chosen scene, and every scene's misfit against its image error."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle
    cmap = LinearSegmentedColormap.from_list("permittivity", [P.SURFACE, "#9cc3ee", P.BLUE, "#123a6b"])
    x, y = R.grid_axes()
    extent = 1e3*np.array([x[0]-(x[1]-x[0])/2, x[-1]+(x[1]-x[0])/2, y[-1]+(y[1]-y[0])/2, y[0]-(y[1]-y[0])/2])
    published = T.PUBLISHED[target]
    scenes = {row["fit_folder"]: row for row in rows if row["part"] == "part_b" and row["target"] == target and row.get("fitted") == "ok"}
    chosen = scenes.get(reading.get("chosen", {}).get("fit_folder"))
    allowed = [row for row in scenes.values() if row["geometry_ok"]]
    lowest = min(allowed, key=lambda row: row["misfit"]) if allowed else None
    by_guard = chosen is not None and lowest is not None and chosen is not lowest
    note = ("Not a blind choice: the hosted candidate and its host rule were chosen after seeing this target, and its hosted fits are "
            "activity 02's diagnostic fits." if target == "FoamDielInt" else
            "The 5% guard decided: the lowest misfit belongs to a scene with more walls." if by_guard else "")
    alone = [T.clip(np.load(J.SAVED/"maps/boundary_fit"/C.case(target, view)/"map.npz")["relative_permittivity"]) for view in range(1, C.TARGETS[target]+1)]
    first = next(view for view in range(1, C.TARGETS[target]+1) if C.saved_scene(target, view)[0] is not None)
    fig = plt.figure(figsize=(13.33, 5.9), facecolor=P.SURFACE)
    grid = fig.add_gridspec(1, 5, width_ratios=[1, 1, 1, .2, 1.3], left=.018, right=.985, top=.69, bottom=.19, wspace=.09)
    panels = [("Truth", "published circles", T.raster(published), None, ""),
              ("One view alone", f"view {first} shown, of {len(alone)}", alone[first-1], None, f"image error {ALONE[target]:.2f} (mean of all views)"),
              (f"{len(alone)} views fitted at once", "" if chosen is None else
               f"chosen start: `{chosen['name']}` from view {chosen['view']}"+(", by the 5% guard" if by_guard else ""),
               None if chosen is None else chosen["image"], None if chosen is None else chosen["scene"],
               "" if chosen is None else f"image error {chosen['image_error']:.2f}; misfit {chosen['misfit']:.0%} on all rows")]
    shown = None
    for index, (title, sub, image, scene, text) in enumerate(panels):
        ax = fig.add_subplot(grid[0, index])
        ax.set_facecolor(P.SURFACE)
        if image is not None:
            shown = ax.imshow(T.clip(image), cmap=cmap, vmin=R.RANGE[0], vmax=R.RANGE[1], extent=extent, interpolation="nearest")
        for cx, cy, radius, _ in published:
            ax.add_patch(Circle((1e3*cx, 1e3*cy), 1e3*radius, fill=False, ec=P.INK, lw=1.25, ls=(0, (4, 2.5)), zorder=5))
        for z, permittivity in (P.outlines(scene) if scene else ()):
            ax.plot(z.real, z.imag, color=P.ORANGE if permittivity > 2.2 else P.GREEN, lw=1.6, zorder=6)
        ax.set_xlim(-75, 75), ax.set_ylim(-75, 75), ax.set_aspect("equal")
        ax.set_xticks([]), ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color(P.SPINE)
        ax.set_title(title, fontsize=12.5, fontweight="bold", color=P.INK, pad=19, loc="left")
        ax.text(0., 1.025, sub.replace("`", ""), transform=ax.transAxes, ha="left", va="bottom", fontsize=8.8, color=P.MUTED)
        ax.text(.5, -.05, text, transform=ax.transAxes, ha="center", va="top", fontsize=10, color=P.INK)
    # Every returned scene: its misfit, which needs no truth, against its image error, which does.
    ax = fig.add_subplot(grid[0, 4])
    ax.set_facecolor(P.SURFACE)
    markers = dict(own="o", lone="s", hosted="^", two="D", hosted_two="P", two_hosted="X")
    for name, marker in markers.items():
        mine = [row for row in scenes.values() if row["name"] == name]
        if mine:
            ax.scatter([row["misfit"] for row in mine], [row["image_error"] for row in mine], s=46, marker=marker, facecolor=P.SURFACE,
                       edgecolor=[P.BLUE if row["geometry_ok"] else P.SPINE for row in mine], linewidth=1.5, zorder=3, label=name.replace("_", " "))
    if chosen is not None:
        ax.scatter([chosen["misfit"]], [chosen["image_error"]], s=230, marker="o", facecolor="none", edgecolor=P.INK, linewidth=1.6, zorder=4)
        ax.annotate("chosen"+(", by the guard" if by_guard else ""), (chosen["misfit"], chosen["image_error"]), xytext=(4, -26),
                    textcoords="offset points", fontsize=9.5, fontweight="bold", color=P.INK, ha="center")
        if by_guard:
            ax.annotate("lowest misfit", (lowest["misfit"], lowest["image_error"]), xytext=(-14, 16), textcoords="offset points",
                        fontsize=9, color=P.INK, ha="right", arrowprops=dict(arrowstyle="-", color=P.MUTED, lw=.8))
    for value, label in ((ALONE[target], "one view alone"), (PAPER[target], "single-view maps averaged")):
        ax.axhline(value, color=P.MUTED, lw=1., ls=(0, (2, 2)), zorder=2)
        ax.text(.01, value, " "+label, transform=ax.get_yaxis_transform(), ha="left", va="bottom", fontsize=8.3, color=P.MUTED)
    ax.set_xlabel("misfit on all measured rows (needs no truth)", fontsize=9.5, color=P.MUTED)
    ax.set_ylabel("image error (needs the truth)", fontsize=9.5, color=P.MUTED)
    ax.set_xlim(left=0), ax.set_ylim(bottom=0)
    ax.tick_params(labelsize=8.5, colors=P.MUTED, length=0)
    ax.grid(color=P.SPINE, lw=.6, alpha=.6, zorder=1)
    for side, spine in ax.spines.items():
        spine.set_visible(side in ("left", "bottom"))
        spine.set_color(P.SPINE)
    ax.set_title("Every candidate start", fontsize=12.5, fontweight="bold", color=P.INK, pad=19, loc="left")
    ax.text(0., 1.025, "one point per fitted start", transform=ax.transAxes, ha="left", va="bottom", fontsize=8.8, color=P.MUTED)
    ax.legend(loc="lower right", frameon=False, fontsize=8.5, labelcolor=P.INK, ncol=2, handletextpad=.3, columnspacing=1.)
    if shown is not None:
        cax = fig.add_axes([.02, .075, .3, .018])
        bar = fig.colorbar(shown, cax=cax, orientation="horizontal")
        bar.ax.tick_params(labelsize=8.3, colors=P.MUTED, length=2)
        bar.outline.set_edgecolor(P.SPINE)
        fig.text(.33, .084, "relative permittivity", ha="left", va="center", fontsize=8.8, color=P.MUTED)
    fig.legend(handles=[Line2D([], [], color=P.INK, lw=1.25, ls=(0, (4, 2.5)), label="published"),
                        Line2D([], [], color=P.ORANGE, lw=1.6, label="fitted wall, dense body"),
                        Line2D([], [], color=P.GREEN, lw=1.6, label="fitted wall, weak body or host")],
               loc="lower left", bbox_to_anchor=(.45, .055), ncol=3, frameon=False, fontsize=8.8, labelcolor=P.INK)
    fig.text(.018, .95, f"{target}, measured at 5 GHz: all {len(alone)} views fitted at once, the start chosen by misfit", ha="left", va="center",
             fontsize=16, fontweight="bold", color=P.INK)
    fig.text(.018, .882, "Six start topologies by fixed rules from each single-view scene. The answer has the lowest misfit on the measured rows,\n"
             "or within 5% of it the fewest walls. Development rows, scored before: not an advantage claim.",
             ha="left", va="center", fontsize=9.6, color=P.MUTED, linespacing=1.35)
    if note:
        fig.text(.018, .815, note, ha="left", va="center", fontsize=9.8, fontweight="bold", color=P.INK)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, facecolor=P.SURFACE)
    plt.close(fig)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-date", required=True)
    parser.add_argument("--no-figures", action="store_true")
    args = parser.parse_args()
    run_name = f"{args.run_date}_test_start_topologies"
    rows = load(run_name)
    a, b = part_a(rows), part_b(rows)
    drop = ("image", "scene", "bodies")
    kinds = {}
    for row in rows:
        key = (row["part"], row["target"], row["status"])
        kinds[key] = kinds.get(key, 0)+1
    replays = [json.loads(path.read_text()) for path in sorted((J.OUT/run_name/"replay").glob("*/record.json"))]
    summary = dict(run=dict(replays=len(replays), replays_exact=sum(r["exact"] for r in replays),
                            slots={" ".join(key): value for key, value in kinds.items()},
                            fits=sum(row["kind"] == "fit" and row.get("fitted") == "ok" for row in rows),
                            seconds=sum(row.get("seconds", 0.) for row in rows if row["kind"] == "fit")+sum(r["wall_seconds"] for r in replays)),
                   part_a=a, part_b=b, slots=[{k: v for k, v in row.items() if k not in drop} for row in rows])
    (J.OUT/run_name/"summary.json").write_text(json.dumps(J.portable(summary), indent=1, allow_nan=False)+"\n")
    text = ["## Run", "", str(summary["run"]), "", "## Part A, readings", "", json.dumps(a, indent=1), "", "## Part A, every fit", "",
            *part_a_table(rows, a), ""]
    for target in C.TARGETS:
        text += [f"## Part B, {target}", "", json.dumps(b[target], indent=1), "", *candidate_table(rows, target), "", *scene_table(rows, target), ""]
    (J.OUT/run_name/"summary.md").write_text("\n".join(text))
    print("\n".join(text))
    if not args.no_figures:
        for target in C.TARGETS:
            if b[target].get("chosen"):
                print("figure:", target_figure(rows, target, b[target], FIGURES/f"{target}.png"))


if __name__ == "__main__":
    main()
