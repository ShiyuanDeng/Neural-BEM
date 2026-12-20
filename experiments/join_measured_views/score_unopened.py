"""Plan 05 of assess_shape_tracking_ideas: the sealed scoring step, the reading rules and one figure per block.

``freeze`` writes the hashes of every record and map of the run. ``score`` refuses unless that file is
committed, pushed and unchanged; then it applies activity 04's choice by misfit, scores every map with
activity 37's scorer against the published circles, and applies the plan's reading rules as written.
Plan: docs/iterations/assess_shape_tracking_ideas/05_test_the_frozen_joined_fit_on_unopened_frequencies/plan.md.

    PYTHONPATH=solvers:. python -m experiments.join_measured_views.score_unopened freeze --run-date 2026-12-20
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.score_unopened score --run-date 2026-12-20
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np

from experiments.join_measured_views import candidates as C
from experiments.join_measured_views import report as P
from experiments.join_measured_views import report_candidates as PC
from experiments.join_measured_views import run as J
from experiments.join_measured_views import unopened as U
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import truth as T

EXPLAINED, RECOVERS, PICKS_WELL = .15, .373, .02       # the plan's lines
NESTED = "FoamDielInt"
REQUIRED, BESIDE = ("mrcsi", "bim"), ("gaugal",)       # a block counts for a lead only if both required ones ran
LABELS = dict(mrcsi="MR-CSI", bim="BIM", gaugal="GauGal")
FIGURES = (J.ROOT/"docs/iterations/assess_shape_tracking_ideas/05_test_the_frozen_joined_fit_on_unopened_frequencies/figures")
KEYS = ("image_error", "image_error_registered", "area_error_strongest", "area_error_whole")


def parse(name):
    """A block's name back into its target and frequency."""
    found = re.fullmatch(r"(\w+?)_([\d.]+)GHz", name)
    return found.group(1), float(found.group(2))


def hashed_files(run):
    run = Path(run)
    paths = [path for folder in ("joined", "single_view", "comparators") for path in sorted((run/folder).rglob("*"))
             if path.name in ("record.json", "map.npz")]
    return {str(path.relative_to(run)): J.sha256(path) for path in [*paths, run/"blocks.json"]}


def freeze(run):
    """The hashes of every record and map, to be committed and pushed before any score is read."""
    run = Path(run)
    (run/"maps_freeze.json").write_text(json.dumps(dict(frozen=True, files=hashed_files(run)), indent=1)+"\n")
    return run/"maps_freeze.json"


def check_freeze(run):
    run = Path(run)
    path = run/"maps_freeze.json"
    if not U.pushed(str(path.resolve().relative_to(J.ROOT))):
        raise SystemExit("Commit and push the freeze of the maps before any score is read.")
    content = json.loads(path.read_text())
    if content.get("frozen") is not True or content["files"] != hashed_files(run):
        raise SystemExit("A record or a map changed since the freeze of the maps.")
    return J.sha256(path)


def scores(image, target):
    row = T.score(image, T.PUBLISHED[target])
    return {key: row[key] for key in KEYS}


def our_scenes(run, target, ghz):
    """Every scene the joined fits of a block returned, scored, with its misfit over all rows."""
    from bem_inverse import single_view as SV
    from bem_inverse.inclusion_geometry import endpoint_bounds
    from bem_inverse.region_scene import RegionScene
    where = U.folders(run, ghz)
    U.use(where["rows"], where["single"]/"boundary_fit")
    wavelength = 2*np.pi/float(R.read_row(where["rows"]/f"{C.case(target, 1)}.npz")["wavenumber_per_m"])
    out = []
    for slot in U.slots(target, ghz):
        folder = where["joined"]/C.folder_of(slot)
        if slot["kind"] != "fit" or not (folder/"record.json").is_file():
            continue
        record = json.loads((folder/"record.json").read_text())
        if record["status"] != "ok":
            out.append(dict(name=slot["name"], view=slot["view"], status=record["status"]))
            continue
        misfit = record["relative_misfit_by_view"]
        kept = misfit["start"] if record["kept"] == "start" else misfit["offered"]
        image = np.load(folder/"map.npz")["relative_permittivity"]
        check = endpoint_bounds(RegionScene.from_record(record["scene"]), bounds_m=R.BOX_M, wavelength_m=wavelength, resolution=SV.NODES)
        out.append(dict(name=slot["name"], view=slot["view"], status="ok", walls=len(record["scene"]["interfaces"]), misfit=PC.rms(kept),
                        geometry_ok=bool(check["ok"]), kept=record["kept"], stop=record["stop_reason"], seconds=record["wall_seconds"],
                        image=image, scene=record["scene"], folder=str(folder.relative_to(run)), **scores(image, target)))
    return out


def single_views(run, target, ghz):
    """Our single-view maps of a block: each alone, and averaged pixel by pixel."""
    folder = U.folders(run, ghz)["single"]/"boundary_fit"
    maps = [T.clip(np.load(folder/C.case(target, view)/"map.npz")["relative_permittivity"]) for view in range(1, C.TARGETS[target]+1)
            if (folder/C.case(target, view)/"map.npz").is_file()]
    alone = [scores(image, target) for image in maps]
    return dict(views=len(maps), each_alone={key: float(np.mean([row[key] for row in alone])) for key in KEYS},
                averaged=scores(np.mean(maps, axis=0), target), image=maps[0] if maps else None)


def comparator(run, target, ghz, method):
    folder = Path(run)/"comparators"/U.band(ghz)/method/target
    if not (folder/"record.json").is_file():
        return dict(status="not run")
    record = json.loads((folder/"record.json").read_text())
    if record["status"] != "ok":
        return dict(status=record["status"], reason=str(record.get("reason") or record.get("error", ""))[-300:])
    image = np.load(folder/"map.npz")["relative_permittivity"]
    trace = record.get("relative_residual_per_update")          # BIM's own data residual after each update
    own = None if not trace else float(trace[-1])
    return dict(status="ok", seconds=record.get("wall_seconds"), label=record.get("label"), image=image, own_residual=own,
                diverged=bool(own is not None and own > 1.), **scores(image, target))


def read_block(run, target, ghz):
    scenes = [row for row in our_scenes(run, target, ghz) if row["status"] == "ok"]
    chosen = PC.choose(scenes)
    oracle = min(scenes, key=lambda row: row["image_error"]) if scenes else None
    allowed = [row for row in scenes if row["geometry_ok"]]
    lowest = min(allowed, key=lambda row: row["misfit"]) if allowed else None
    block = dict(target=target, ghz=ghz, scenes=scenes, chosen=chosen, oracle=oracle, lowest=lowest, single=single_views(run, target, ghz),
                 comparators={method: comparator(run, target, ghz, method) for method in (*REQUIRED, *BESIDE)})
    if chosen is not None:
        block.update(explained=bool(chosen["misfit"] <= EXPLAINED), picks_well=bool(chosen["image_error"] <= oracle["image_error"]+PICKS_WELL),
                     by_guard=chosen is not lowest, helps=bool(chosen["image_error"] < block["single"]["averaged"]["image_error"]),
                     counts=all(block["comparators"][method]["status"] == "ok" for method in REQUIRED))
        if target == NESTED:
            block["recovers"] = bool(chosen["image_error"] <= RECOVERS)
        if block["counts"]:
            ours = chosen["image_error"]
            block["differences"] = {method: block["comparators"][method]["image_error"]-ours for method in (*REQUIRED, *BESIDE)
                                    if block["comparators"][method]["status"] == "ok"}
            block["ours_ahead"] = all(ours < block["comparators"][method]["image_error"] for method in REQUIRED)
            block["comparator_ahead"] = {method: bool(block["comparators"][method]["image_error"] < ours) for method in REQUIRED}
    return block


def readings(blocks):
    """The plan's rules over the blocks that ran."""
    done = [block for block in blocks if block["chosen"] is not None]
    nested = {block["ghz"]: block for block in done if block["target"] == NESTED}
    out = dict(nested_recovers={U.band(ghz): block["recovers"] for ghz, block in nested.items()},
               replicates=bool(len(nested) == 2 and all(block["recovers"] for block in nested.values())), warns={}, leads={})
    for block in done:
        if block["target"] == NESTED:
            continue
        confirmed = block["ghz"] in nested and nested[block["ghz"]]["explained"]
        out["warns"][U.block_name(block["target"], block["ghz"])] = (
            "line not confirmed at this frequency" if not confirmed else
            "the misfit warns" if not block["explained"] else "explained: no warning")
    for target in dict.fromkeys(block["target"] for block in done):
        mine = [block for block in done if block["target"] == target]
        counting = [block for block in mine if block["counts"]]
        missing = [U.block_name(target, block["ghz"]) for block in mine if not block["counts"]]
        if not counting:
            reading = "no reading: no block with MR-CSI and BIM"
        elif not missing and all(block["ours_ahead"] for block in mine):
            reading = "ours leads"
        else:
            ahead = [method for method in REQUIRED if not missing and all(block["comparator_ahead"][method] for block in mine)]
            reading = "the comparator leads: "+", ".join(LABELS[m] for m in ahead) if ahead else "no lead"
        out["leads"][target] = dict(reading=reading, blocks=[U.block_name(target, b["ghz"]) for b in mine], blocks_without_both=missing,
                                    differences={U.block_name(target, b["ghz"]): b.get("differences") for b in mine})
    return out


def block_figure(block, path):
    """One slide per block: the truth, our answer, each comparator's map, and every candidate's misfit against its image error."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle
    target, ghz, chosen = block["target"], block["ghz"], block["chosen"]
    cmap = LinearSegmentedColormap.from_list("permittivity", [P.SURFACE, "#9cc3ee", P.BLUE, "#123a6b"])
    x, y = R.grid_axes()
    extent = 1e3*np.array([x[0]-(x[1]-x[0])/2, x[-1]+(x[1]-x[0])/2, y[-1]+(y[1]-y[0])/2, y[0]-(y[1]-y[0])/2])
    published = T.PUBLISHED[target]
    panels = [("Truth", "published circles", T.raster(published), None, "")]
    if chosen is not None:
        panels.append(("Ours, joined", f"start by misfit: {chosen['name'].replace('_', ' ')}, view {chosen['view']}"
                       + (" (by the 5% guard)" if block["by_guard"] else ""), chosen["image"], chosen["scene"],
                       f"image error {chosen['image_error']:.2f}\nmisfit {chosen['misfit']:.0%}: "+("explained" if block["explained"] else "not explained")
                       + ("\nthe joined fit kept its start" if chosen["kept"] == "start" else "")))
    for method in (*REQUIRED, *BESIDE):
        entry = block["comparators"][method]
        if entry["status"] == "ok" and entry.get("diverged"):
            panels.append((LABELS[method]+": diverged", "our several-view runner", entry["image"], None,
                           f"image error {entry['image_error']:.2f}\nown residual {entry['own_residual']:.2f}\ncause not established"))
        elif entry["status"] == "ok":
            panels.append((LABELS[method], "all views at once", entry["image"], None, f"image error {entry['image_error']:.2f}"))
        else:
            panels.append((LABELS[method], "all views at once", None, None, entry["status"]))
    fig = plt.figure(figsize=(13.33, 5.9), facecolor=P.SURFACE)
    grid = fig.add_gridspec(1, len(panels)+2, width_ratios=[1]*len(panels)+[.22, 1.25], left=.015, right=.985, top=.71, bottom=.25, wspace=.08)
    shown = None
    for index, (title, sub, image, scene, text) in enumerate(panels):
        ax = fig.add_subplot(grid[0, index])
        ax.set_facecolor(P.SURFACE)
        if image is not None:
            shown = ax.imshow(T.clip(image), cmap=cmap, vmin=R.RANGE[0], vmax=R.RANGE[1], extent=extent, interpolation="nearest")
        for cx, cy, radius, _ in published:
            ax.add_patch(Circle((1e3*cx, 1e3*cy), 1e3*radius, fill=False, ec=P.INK, lw=1.1, ls=(0, (4, 2.5)), zorder=5))
        for z, permittivity in (P.outlines(scene) if scene else ()):
            ax.plot(z.real, z.imag, color=P.ORANGE if permittivity > 2.2 else P.GREEN, lw=1.5, zorder=6)
        ax.set_xlim(-75, 75), ax.set_ylim(-75, 75), ax.set_aspect("equal")
        ax.set_xticks([]), ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color(P.SPINE)
        ax.set_title(title, fontsize=12, fontweight="bold", color=P.INK, pad=19, loc="left")
        ax.text(0., 1.03, sub, transform=ax.transAxes, ha="left", va="bottom", fontsize=7.6, color=P.MUTED)
        ax.text(.5, -.06, text, transform=ax.transAxes, ha="center", va="top", fontsize=9.5, color=P.INK, linespacing=1.3)
    ax = fig.add_subplot(grid[0, len(panels)+1])
    ax.set_facecolor(P.SURFACE)
    markers = dict(own="o", lone="s", hosted="^", two="D", hosted_two="P", two_hosted="X")
    for name, marker in markers.items():
        mine = [row for row in block["scenes"] if row["name"] == name]
        if mine:
            ax.scatter([row["misfit"] for row in mine], [row["image_error"] for row in mine], s=42, marker=marker, facecolor=P.SURFACE,
                       edgecolor=[P.BLUE if row["geometry_ok"] else P.SPINE for row in mine], linewidth=1.4, zorder=3, label=name.replace("_", " "))
    if chosen is not None:
        ax.scatter([chosen["misfit"]], [chosen["image_error"]], s=220, marker="o", facecolor="none", edgecolor=P.INK, linewidth=1.6, zorder=4)
        ax.annotate("chosen", (chosen["misfit"], chosen["image_error"]), xytext=(4, -26), textcoords="offset points", fontsize=9.5,
                    fontweight="bold", color=P.INK, ha="center")
    ax.axvline(EXPLAINED, color=P.MUTED, lw=1., ls=(0, (2, 2)), zorder=2)
    ax.text(EXPLAINED, .99, " explained\n left of this", transform=ax.get_xaxis_transform(), ha="left", va="top", fontsize=8, color=P.MUTED)
    ax.set_xlabel("misfit on all rows (needs no truth)", fontsize=9.2, color=P.MUTED)
    ax.set_ylabel("image error (needs the truth)", fontsize=9.2, color=P.MUTED)
    ax.set_xlim(left=0), ax.set_ylim(bottom=0)
    ax.tick_params(labelsize=8.3, colors=P.MUTED, length=0)
    ax.grid(color=P.SPINE, lw=.6, alpha=.6, zorder=1)
    for side, spine in ax.spines.items():
        spine.set_visible(side in ("left", "bottom"))
        spine.set_color(P.SPINE)
    ax.set_title("Our candidate starts", fontsize=12, fontweight="bold", color=P.INK, pad=19, loc="left")
    ax.text(0., 1.03, "one point per fitted start", transform=ax.transAxes, ha="left", va="bottom", fontsize=7.6, color=P.MUTED)
    ax.legend(loc="lower right", frameon=False, fontsize=8, labelcolor=P.INK, ncol=2, handletextpad=.3, columnspacing=1.)
    if shown is not None:
        cax = fig.add_axes([.02, .06, .3, .018])
        bar = fig.colorbar(shown, cax=cax, orientation="horizontal")
        bar.ax.tick_params(labelsize=8.3, colors=P.MUTED, length=2)
        bar.outline.set_edgecolor(P.SPINE)
        fig.text(.33, .069, "relative permittivity", ha="left", va="center", fontsize=8.8, color=P.MUTED)
    fig.legend(handles=[Line2D([], [], color=P.INK, lw=1.1, ls=(0, (4, 2.5)), label="published"),
                        Line2D([], [], color=P.ORANGE, lw=1.5, label="our fitted wall, dense body"),
                        Line2D([], [], color=P.GREEN, lw=1.5, label="our fitted wall, weak body or host")],
               loc="lower left", bbox_to_anchor=(.45, .04), ncol=3, frameon=False, fontsize=8.8, labelcolor=P.INK)
    fig.text(.015, .95, f"{target} at {ghz:g} GHz, measured: rows opened after every setting was frozen", ha="left", va="center",
             fontsize=16, fontweight="bold", color=P.INK)
    fig.text(.015, .88, f"All {C.TARGETS[target]} views fitted at once by every method; our start is chosen by misfit as in activity 04. "
             "The target itself is known: only the rows and the scores are new.\nOne run per method. GauGal is reported beside the others"
             +(": "+block["comparators"]["gaugal"].get("label", "") if block["comparators"]["gaugal"].get("label") else "")+".",
             ha="left", va="center", fontsize=9.4, color=P.MUTED, linespacing=1.35)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, facecolor=P.SURFACE)
    plt.close(fig)
    return path


def plain(block):
    """A block without its arrays, for the summary file."""
    drop = ("image", "scene")
    strip = lambda row: None if row is None else {k: v for k, v in row.items() if k not in drop}
    return dict(target=block["target"], ghz=block["ghz"], chosen=strip(block["chosen"]), oracle=strip(block["oracle"]), lowest=strip(block["lowest"]),
                scenes=[strip(row) for row in block["scenes"]], single=strip(block["single"]),
                comparators={method: strip(entry) for method, entry in block["comparators"].items()},
                **{key: block[key] for key in ("explained", "picks_well", "by_guard", "helps", "counts", "recovers", "differences", "ours_ahead",
                                               "comparator_ahead") if key in block})


def score(run, guard=True, figures=True):
    run = Path(run)
    digest = check_freeze(run) if guard else None
    state = json.loads((run/"blocks.json").read_text())
    blocks = [read_block(run, *parse(name)) for name, row in state["blocks"].items() if row["status"] == "done"]
    summary = dict(maps_freeze_sha256=digest, spent=state.get("spent"), block_status={name: row["status"] for name, row in state["blocks"].items()},
                   readings=readings(blocks), blocks=[plain(block) for block in blocks])
    (run/"scores.json").write_text(json.dumps(J.portable(summary), indent=1, allow_nan=False)+"\n")
    if figures:
        for block in blocks:
            block_figure(block, FIGURES/f"{U.block_name(block['target'], block['ghz'])}.png")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("freeze", "score"))
    parser.add_argument("--run-date", required=True)
    args = parser.parse_args()
    run = J.OUT/f"{args.run_date}_test_unopened_frequencies"
    if args.step == "freeze":
        print(freeze(run))
        return
    summary = score(run)
    print(json.dumps(summary["readings"], indent=1))
    for block in summary["blocks"]:
        chosen = block["chosen"] or {}
        print(U.block_name(block["target"], block["ghz"]), "ours", chosen.get("name"), chosen.get("view"), "misfit", chosen.get("misfit"),
              "image error", chosen.get("image_error"), {m: e.get("image_error", e["status"]) for m, e in block["comparators"].items()})


if __name__ == "__main__":
    main()
