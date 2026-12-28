"""Draw the fixed ellipse, ten disks and the five separating directions."""
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Circle, Patch
from matplotlib.lines import Line2D
import numpy as np

from .verify import OUT, DOC, ellipse

INK, GREY, TEAL, ORANGE, PALE = "#132E45", "#415F74", "#00776C", "#C04719", "#E6EDF2"


def main():
    proof = json.loads((OUT/"witness.json").read_text())
    points = proof["controls"]["minus4"]["disks"]
    radius = proof["ordered_lower_mm"]
    angle = np.linspace(0, 2*np.pi, 4097)
    terms = {int(k): complex(*v)/1000 for k, v in proof["terms_um"].items()}
    z = sum(c*np.exp(1j*k*angle) for k, c in terms.items())
    A = np.array([[1230., 343.], [343., 770.]])
    offset = .5*np.linalg.solve(A, [3904., 2272.])
    level = -ellipse(*offset)
    values, vectors = np.linalg.eigh(A)
    oval = offset[:, None]+vectors@(np.sqrt(level/values)[:, None]*np.stack([np.cos(angle), np.sin(angle)]))
    x, y = z.real, z.imag
    value = ellipse(x, y)
    gradient = np.hypot(2460*x+686*y-3904, 686*x+1540*y-2272)
    lower = 2*value/(gradient+np.sqrt(gradient**2+4*1414*abs(value)))

    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 7.15), dpi=150, gridspec_kw={"width_ratios": [1., 1.24]})
    fig.subplots_adjust(left=.06, right=.96, top=.76, bottom=.182, wspace=.21)
    fig.text(.045, .93, "The −4 outline needs ten crossings. The fitted families allow eight.",
             color=INK, weight="bold", fontsize=19)
    fig.text(.045, .873, "Every marked disk has radius 1.33 mm. An outline following them in order must cross the dashed ellipse between each pair.",
             fontsize=11.6, color=GREY)
    fig.legend([Line2D([], [], color=INK, lw=2), Line2D([], [], color=GREY, ls="--", lw=1.5),
                Patch(color=TEAL), Patch(color=ORANGE)],
               ["Target", "Test ellipse", "Outside", "Inside"], frameon=False, ncols=4, loc="center left",
               bbox_to_anchor=(.035, .815), labelcolor=GREY, fontsize=11)
    left.plot(x, y, color=INK, lw=1.9)
    left.plot(*oval, "--", lw=1.6, color=GREY)
    for ray in proof["rays"]["origins_um"]:
        pos = np.array(ray)/1000
        left.plot(*np.outer(pos, [0, 1]), color="#DCE4EA", lw=.95, zorder=0)
        left.plot(*np.outer(pos, [1, 3]), color="#94A9B9", lw=1.6, zorder=0)
    left.scatter([0], [0], c=GREY, s=15)
    left.set_aspect("equal", adjustable="box")
    left.set(xlim=(-45, 45), ylim=(47, -43), xlabel="Horizontal offset (mm)", ylabel="Depth offset (mm)")
    right.axhspan(-radius, radius, color=PALE)
    right.axhline(0, lw=.8, color=GREY)
    right.plot(np.rad2deg(angle), lower, c=INK, lw=1.9)
    right.set(xticks=[0, 90, 180, 270, 360], xlim=(-8, 368), ylim=(-8, 8),
              xlabel="True curve parameter (degrees)", ylabel="Signed distance bound (mm)")
    for j, row in enumerate(points, 1):
        p = np.array([row["x_mm"], row["y_mm"]])
        color = TEAL if row["sign"] > 0 else ORANGE
        left.add_patch(Circle(p, radius, facecolor=color, edgecolor="white", linewidth=.65, zorder=5))
        label = p+(4.5 if row["sign"] > 0 else -4.5)*p/np.linalg.norm(p)
        left.text(*label, str(j), color=color, fontsize=10.5, weight="bold", ha="center", va="center")
        node = row["node"]
        deg, d = np.rad2deg(angle[node]), lower[node]
        right.scatter([deg], [d], color=color, edgecolor="white", linewidth=.65, s=60, zorder=5)
        right.text(deg, d+row["sign"]*.81, str(j), color=color, fontsize=10.5, weight="bold",
                   ha="center", va="center")
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
        for edge in ("bottom", "left"):
            ax.spines[edge].set_color("#B5C6D1")
        ax.tick_params(length=0, pad=6, colors=GREY)
        for axis in (ax.xaxis, ax.yaxis):
            axis.label.set_color(GREY)
            axis.labelpad = 9
    fig.text(.045, .074, "Five grey rays separate the outer disks. They give the same bound even if the fitted points change order.",
             fontsize=10.8, color=GREY)
    fig.text(.045, .032, "On the right, each dot clears the shaded ±1.33 mm strip. The curve shows a conservative bound on distance to the ellipse.",
             fontsize=10.8, color=GREY)
    folder = DOC/"figures"
    folder.mkdir(exist_ok=True)
    fig.savefig(folder/"witness.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
