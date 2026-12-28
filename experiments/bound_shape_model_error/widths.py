"""Compare the ordered lower bound with the widest point of each archived candidate band."""
import csv
import json

import numpy as np

from experiments.quantify_shape_uncertainty import family, spread
from experiments.separate_shape_bias_from_noise import archive
from .verify import OUT


def main():
    index = archive.hashes()
    bound = json.loads((OUT/"witness.json").read_text())["ordered_lower_mm"]
    scores = archive.scores(index)
    rows = []
    for draw in range(archive.DRAWS):
        record = archive.record(index, "minus4_local", draw)
        for name in ("A", "C"):
            score = scores["minus4_local", draw][name]
            fit = record[name]
            if fit["candidate"] != score["candidate"]:
                raise ValueError("Different selection")
            maximum = None
            if fit["candidate"]:
                local = fit["local"]
                sd, B = spread.standard_rows(np.array(local["q"]), np.array(local["H"]), family.FAMILIES[name])
                multiplier = spread.multiplier(B)
                if abs(multiplier-score["band"]["multiplier"]) > 1e-9:
                    raise ValueError("Different band")
                maximum = 1000*multiplier*float(sd.max())
            rows.append(dict(draw=draw, family=name, candidate=fit["candidate"],
                             max_half_width_mm=maximum, below_bound=(maximum < bound if maximum else None)))
    with (OUT/"widths.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for name in ("A", "C"):
        widths = [r["max_half_width_mm"] for r in rows if r["family"] == name and r["candidate"]]
        print(name, "below the ordered bound", sum(v < bound for v in widths), "of", len(widths),
              "range in mm", min(widths), max(widths))


if __name__ == "__main__":
    main()
