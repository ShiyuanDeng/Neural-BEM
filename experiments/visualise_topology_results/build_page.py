"""Build the one-page visualisation of the topology results: panels, shape-evolution videos and the HTML page.

Everything is drawn from saved results of activity 19 (original 64-node schedule, clean rows): frozen maps, frozen
calls, saved scores and the accepted moves of each fit. No fit and no forward solve is run; a saved scene is only
rasterised. Plan: docs/iterations/recover_multiple_interfaces/23_visualise_the_topology_results/plan.md.
"""
import csv
import html
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.animation import FFMpegWriter  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/"results/multiple_interfaces/2026-12-01_test_the_fine_mesh"
PAGE = ROOT/"docs/iterations/recover_multiple_interfaces/23_visualise_the_topology_results/page"
for folder in ("diagnose_ring_recovery", "reconstruct_a_released_ring", "score_topology_cases", "reconstruct_single_view", "single_view_development_baselines"):
    sys.path.insert(0, str(ROOT/"experiments"/folder))
import released_ring as RR  # noqa: E402
import ring_diagnostic as D  # noqa: E402

SURFACE, INK, MUTED, SPINE, BLUE, AMBER = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2", "#2a78d6", "#eb6834"   # the legacy renderer's palette
RAMP = LinearSegmentedColormap.from_list("blue", ["#0a1628", "#123a6b", "#2a78d6", "#9cc7f2", "#f2f8fe"])
VIDEOS = ((215, "ring", "Scene 215, ring: found", "The inner curve opens early and the core falls to air. Best hole overlap of the ten."),
          (246, "ring", "Scene 246, ring: found", "A large ring. The nested map cuts the contrast error from 0.94 to 0.67."),
          (271, "ring", "Scene 271, ring: missed on the core ceiling", "The hole is in place, but the fitted core ends at 1.16, just above 1.15."),
          (271, "copy", "Scene 271, filled copy: kept solid", "The same digit with its hole filled. The inner region stays dense, near 1.96."))
REASONS = {"core_ceiling failed": "fitted core above the 1.15 air ceiling", "half_host_minus_core_contrast failed": "core not below half the host contrast",
           "absolute_held_back_gain failed": "held-back gain under 0.02", "relative_held_back_gain failed": "held-back gain under a tenth",
           "minimum_inner_radius_m failed": "inner region under 0.10 m", "clearance_slack_m failed": "curves too close",
           "valid enclosed inner wall unavailable": "no valid enclosed inner curve"}


def panel(image, air, path):
    """One 64 x 64 map as a small PNG, with the ring's true air region outlined."""
    fig = plt.figure(figsize=(2.56, 2.56), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(image, cmap=RAMP, vmin=1., vmax=2.5, interpolation="nearest", extent=(-1, 1, -1, 1))
    ax.contour(np.linspace(-1, 1, 64), np.linspace(1, -1, 64), air.astype(float), levels=[.5], colors=AMBER, linewidths=1.3, linestyles="--")
    ax.set_axis_off()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def video(case, truth, air, x, y, title, path):
    """The nested fit move by move, from its saved accepted moves: curves over the truth, and the map they give."""
    from bem_inverse import RegionScene
    from bem_inverse.single_view import rasterize_scene
    moves = json.loads((SOURCE/"cases/original"/case/"outer_plus_nested/trajectory/accepted.json").read_text())
    frames = [m for m in moves if m["status"] in ("initial", "accepted")]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.8), dpi=100, facecolor=SURFACE)
    fig.subplots_adjust(left=.03, right=.97, top=.8, bottom=.13, wspace=.06)
    writer = FFMpegWriter(fps=3, codec="libx264", extra_args=["-pix_fmt", "yuv420p", "-crf", "27", "-movflags", "+faststart"])
    count = sum(m["status"] == "accepted" for m in frames)
    with writer.saving(fig, str(path), dpi=100):
        done = 0
        for index, move in enumerate(frames):
            scene = RegionScene.from_record(move["scene"])
            done += move["status"] == "accepted"
            for ax in axes:
                ax.clear()
                ax.set_xticks([])
                ax.set_yticks([])
                for side in ax.spines.values():
                    side.set_color(SPINE)
            axes[0].imshow(truth, cmap=RAMP, vmin=1., vmax=2.5, interpolation="nearest", extent=(-1, 1, -1, 1))
            for interface, colour in zip(scene.interfaces, (AMBER, "#ffffff")):
                points = np.asarray(interface.curve.nodes(240, component_id=interface.id).points)
                axes[0].plot(np.r_[points[:, 0], points[0, 0]], np.r_[points[:, 1], points[0, 1]], color=colour, lw=1.8)
            axes[0].set_title("Fitted curves over the truth", loc="left", fontsize=9, color=MUTED, pad=5)
            axes[1].imshow(rasterize_scene(scene, x, y, 1.), cmap=RAMP, vmin=1., vmax=2.5, interpolation="nearest", extent=(-1, 1, -1, 1))
            axes[1].contour(x, y, air.astype(float), levels=[.5], colors=AMBER, linewidths=1.1, linestyles="--")
            axes[1].set_title("The map these curves give", loc="left", fontsize=9, color=MUTED, pad=5)
            fig.texts.clear()
            fig.text(.03, .93, title, fontsize=11.5, fontweight="bold", color=INK)
            stage = "first stage, coarse shapes" if move["stage"].startswith("warmup") else "second stage, finer shapes"
            fig.text(.03, .045, f"move {done} of {count} · {stage} · host {scene.materials['host']:.2f} · core {scene.materials.get('core', float('nan')):.2f} · "
                     f"training loss {move['loss']:.3f}", fontsize=9, color=INK)
            for _ in range(7 if index == len(frames)-1 else 1):        # hold the last frame
                writer.grab_frame(facecolor=SURFACE)
    plt.close(fig)
    last = RegionScene.from_record(frames[-1]["scene"])
    return dict(moves=count, host=last.materials["host"], core=last.materials.get("core"))


def reason(text):
    parts = [REASONS.get(p, p) for p in text.split("; ")]
    return "; ".join(dict.fromkeys(parts))


def card(scene, ring, copy, selected):
    def figure(kind, name, label, chosen):
        mark = ' class="chosen"' if chosen else ""
        tag = '<span class="tag">selected</span>' if chosen else ""
        return (f'<figure{mark}><img src="panels/s{scene}_{kind}_{name}.png" width="256" height="256" loading="lazy" '
                f'alt="Scene {scene}, {kind}, {label}"><figcaption>{label}{tag}</figcaption></figure>')
    found = ring["outcome"] == "found"
    ring_line = (f"Decision: <b>cavity</b>. Core {float(ring['core']):.2f}, host {float(ring['host']):.2f}. Hole overlap {float(ring['hole_iou']):.2f}. "
                 f"Contrast error {float(ring['contrast_error']):.2f}, against {float(ring['contrast_error_outer_only']):.2f} for the outer-only map."
                 if found else
                 f"Decision: <b>cavity not supported</b>: {html.escape(reason(ring['reason']))}. Fitted core {float(ring['core']):.2f}. "
                 f"The nested map's hole overlaps the true one by {float(ring['nested_map_hole_iou'] or 0):.2f}.")
    copy_line = (f"Decision: <b>cavity not supported</b>: {html.escape(reason(copy['reason']))}. Kept solid."
                 if copy["outcome"] == "kept_solid" else "Decision: <b>cavity</b>. A false hole.")
    return f"""<article class="scene">
  <header><h3>Scene {scene}</h3><span class="badge {'ok' if found else 'miss'}">{'ring found' if found else 'ring missed'}</span><span class="badge ok">copy kept solid</span></header>
  <div class="rows">
    <section><h4>The ring</h4><div class="strip">{figure('ring', 'truth', 'Truth', False)}{figure('ring', 'outer', 'Outer boundary only', selected['ring'] == 'outer')}{figure('ring', 'nested', 'With a nested interface', selected['ring'] == 'nested')}</div><p>{ring_line}</p></section>
    <section><h4>Its filled copy</h4><div class="strip">{figure('copy', 'truth', 'Truth, hole filled', False)}{figure('copy', 'outer', 'Outer boundary only', selected['copy'] == 'outer')}{figure('copy', 'nested', 'With a nested interface', selected['copy'] == 'nested')}</div><p>{copy_line}</p></section>
  </div>
</article>"""


def main():
    (PAGE/"panels").mkdir(parents=True, exist_ok=True)
    (PAGE/"videos").mkdir(parents=True, exist_ok=True)
    cohort = json.loads((SOURCE/"cohort_source.json").read_text())
    with (SOURCE/"scores/per_observation.csv").open() as handle:
        rows = {(int(r["scene"]), r["object"]): r for r in csv.DictReader(handle) if r["arm"] == "original" and float(r["noise_level"]) == 0.}
    cases = {(o["scene"], o["object"]): case for case, o in cohort["observations"].items() if o["noise_level"] == 0.}
    archive = RR.load_archive()
    x, y = np.asarray(archive["data"]["x_dom"], float), np.asarray(archive["data"]["y_dom"], float)
    truths = {scene: np.asarray(archive["data"]["epsilon_gt"][scene], float) for scene in cohort["chosen"]}
    del archive
    cards, clips = [], []
    for scene, truth in truths.items():
        air = RR.ring(truth)["hole"]
        control = D.fill_hole(truth)[0]
        selected = {}
        for kind, reference in (("ring", truth), ("copy", control)):
            panel(reference, air, PAGE/"panels"/f"s{scene}_{kind}_truth.png")
            for name, topology in (("outer", "outer_only"), ("nested", "outer_plus_nested")):
                with np.load(SOURCE/"cases/original"/cases[scene, kind]/topology/"prediction.npz", allow_pickle=False) as z:
                    panel(np.asarray(z["relative_permittivity"], float), air, PAGE/"panels"/f"s{scene}_{kind}_{name}.png")
            selected[kind] = "nested" if rows[scene, kind]["call"] == "True" else "outer"
        cards.append(card(scene, rows[scene, "ring"], rows[scene, "copy"], selected))
    for scene, kind, title, text in VIDEOS:
        truth = truths[scene]
        name = f"s{scene}_{kind}.mp4"
        facts = video(cases[scene, kind], truth if kind == "ring" else D.fill_hole(truth)[0], RR.ring(truth)["hole"], x, y, title, PAGE/"videos"/name)
        clips.append(f'<figure class="clip"><video controls muted loop playsinline preload="metadata" src="videos/{name}" width="720" height="380"></video>'
                     f'<figcaption><b>{html.escape(title)}.</b> {html.escape(text)} {facts["moves"]} accepted moves.</figcaption></figure>')
    found = sum(rows[s, "ring"]["outcome"] == "found" for s in truths)
    template = (Path(__file__).with_name("page_template.html")).read_text()
    (PAGE/"index.html").write_text(template.replace("{{CARDS}}", "\n".join(cards)).replace("{{CLIPS}}", "\n".join(clips)).replace("{{FOUND}}", str(found)))
    sizes = {p.relative_to(PAGE).as_posix(): p.stat().st_size for p in sorted(PAGE.rglob("*")) if p.is_file()}
    print(f"{len(cards)} scene cards, {len(clips)} videos, {len(sizes)} files, {sum(sizes.values())/1e6:.2f} MB in all; videos",
          {k: f"{v/1e3:.0f} kB" for k, v in sizes.items() if k.endswith('.mp4')})


if __name__ == "__main__":
    main()
