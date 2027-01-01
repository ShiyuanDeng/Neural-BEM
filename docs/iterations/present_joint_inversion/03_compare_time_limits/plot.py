"""Draw the three fixed schedules directly from the stored paired fits."""
import json
from math import cos, sin, radians
from pathlib import Path
from statistics import mean

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3] / "results/joint_inversion"
CLOCKS = HERE.parents[1] / "test_joint_inversion/16_test_double_time/clocks.md"
batches = ["test_half_time", "recheck_nonuniform_layout", "test_double_time"]
uniform = [0, 144, 288, 72, 216]
layouts = [
    ("fixed", uniform, "Even spacing", "All five at the start", "#526878"),
    ("fixed_quarter", [0, 90, 180, 270, 45], "Four quadrants + 45°", "All five at the start", "#007E73"),
    ("000", uniform, "Even spacing in stages", "Three at first, then one at a time", "#315E9B"),
]
limits = []
samples = []
for batch in batches:
    folder = ROOT / ("2027-01-01_" + batch)
    state = json.loads((folder / "state.json").read_text())
    assert state["status"] == "complete"
    limits.append(state["limit"])
    cases = {(draw, p.parent.name): json.loads(p.read_text())["paths"]
             for draw in [10, 11] for p in folder.glob(f"draw_{draw}/*/block.json")}
    assert len(cases) == 8 and len({key[1] for key in cases}) == 4
    if samples:
        assert cases.keys() == samples[0].keys()
    samples.append(cases)

ink, muted = "#102E3A", "#405D65"
plt.rcParams["font.family"] = "Liberation Sans"
fig = plt.figure(figsize=(16, 9), dpi=120)
ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1600), ylim=(900, 0))
ax.set_axis_off()


def label(x, y, text, size=17, color=ink, bold=False, align="left"):
    ax.text(x, y, text, fontsize=size, color=color, weight="bold" if bold else "normal",
            ha=align, va="center")


label(68, 68, "Extra time lets the staged fit use all five pairs", 34, bold=True)
label(70, 129, "Mean shape loss at three time limits. Shorter bars mean better overlap with the true outline.", 21, muted)
columns = [575, 906, 1237]
for x, cap in zip(columns, limits):
    label(x, 213, f"{cap:.3f} seconds", 20, bold=True)
ax.plot([68, 1532], [248, 248], color="#B5C7C6", lw=1.4)
for row, (key, angles, name, subtitle, color) in enumerate(layouts):
    y = 331 + row * 162
    ax.add_patch(plt.Circle((131, y), 54, ec="#A5BCBD", fc="none", lw=2))
    for i, angle in enumerate(angles):
        x0, y0 = 131 + 54*cos(radians(angle)), y - 54*sin(radians(angle))
        fill = "white" if key == "000" and i >= 3 else color
        ax.add_patch(plt.Circle((x0, y0), 8, ec=color, fc=fill, lw=2.5))
    label(229, y-17, name, 19, color, True)
    label(229, y+19, subtitle, 15, muted)
    line = next(l for l in CLOCKS.read_text().splitlines() if l.startswith(f"| {key} |"))
    cells = line.split("|")
    for j, (x, cases) in enumerate(zip(columns, samples)):
        runs = [paths[key] for paths in cases.values()]
        for r in runs:
            assert r["seconds"] <= limits[j] and r["reads"] <= 25 and r["answer"]
            assert r["links"] == [[a, a] for a in angles][:r["pairs"]]
            assert r["checkpoints"][0]["links"] == (3 if key == "000" else 5)
        loss = mean(r["scores"]["E"] for r in runs)
        fails = sum(r["scores"]["failure"] for r in runs)
        assert cells[2].strip().split(" / ")[j] == f"{loss:.4f}"
        assert cells[3].strip().split(" / ")[j] == str(fails)
        width = loss*825
        ax.barh(y, width, left=x, color=color, height=34)
        label(x+width+13, y, f"{loss:.2%}", 18, color, True)
        if key == "000":
            count = sum(r["pairs"] == 5 for r in runs)
            label(x, y+44, f"All five pairs in {count} of 8 fits", 14, muted)
        print(key, j, loss, fails, mean(r["pairs"] for r in runs))
ax.axhspan(752, 900, color="#ECF4F2")
label(70, 798, "At the shortest limit, staging failed the accuracy test in 4 of 8 fits. Both upfront layouts passed all eight.", 18, bold=True)
label(70, 852, "TG-002 simulations   ·   Four known shapes   ·   Noise draws 10 and 11   ·   Up to 25 readings   ·   Open circles mark later pairs.", 15, muted)
fig.savefig(HERE / "figures/time_limits.png")
