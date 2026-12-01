# Visualise the topology results

Written 1 December 2026 by `investigator-claude`, before anything was drawn.

## Scope

One web page for the topology work that [activity 22](../22_summarise_the_topology_work/results.md) summarises: end results as pictures, and short videos of how the fitted shapes evolve, on scenes that succeeded and scenes that failed.

No new fit and no new solve. Everything is drawn from saved results, and the page says so.

## Who chose what

| Choice | Who |
|---|---|
| "ask claude to give me a one page visualisation, best with end results as pictures, and some videos of shape evolutions on both successful and failed scenes. as a webpage or whatever they seem fit" | The user, through the coordinator, 1 December 2026 |
| End-result pictures: truth, the outer-only map and the nested map with the decision, for each ring and its filled copy. Videos from saved trajectories: at least one found ring, one missed on the core ceiling, one filled copy kept solid. The look of the legacy renderer: light surface, blue ramp for maps, amber accent. Small committed videos; every linked image and video tracked | The coordinator |
| Format, which scenes get a video, and the page layout | Me, below |

## What is drawn, and from what

| Part | Source |
|---|---|
| Pictures: the ten scenes of [activity 19](../19_test_the_fine_mesh/results.md), clean rows, original 64-node schedule. For each ring and each filled copy: truth, outer-only map, nested map, with the decision and which map was selected | The frozen maps and `calls_original.json` of activity 19, its saved scores, and the released truth maps. The filled copy's truth is rebuilt by the fill rule of activity 15 |
| Videos: the nested fit, move by move. Left, the fitted curves over the truth; right, the map those curves give | The committed `accepted.json` of each fit: every accepted move with its curves and materials. Drawing a saved scene on the grid is rasterising, not solving |
| Numbers on the page | Activity 22 and the saved scores it cites |

**Scenes with a video, chosen before drawing.**

| Scene | Why |
|---|---|
| 215, ring | Found; the best hole overlap among the original's clean calls |
| 246, ring | Found; the largest drop in contrast error against the outer-only map |
| 271, ring | Missed on the core ceiling alone, with the hole in place |
| 271, filled copy | Kept solid: the nested fit keeps a dense core |

## Format

A self-contained HTML page with its images and videos beside it, in `page/` under this activity, so it opens from a checkout. The same page is published as a private Artifact for a link. Images are small PNG panels; videos are short H.264 files, well under a megabyte each.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.visualise_topology_results.build_page
```

It needs the extracted `maps.tar.gz` of activity 19 and the released MNIST archive for the truth maps.

## Outputs

`page/index.html`, `page/panels/*.png`, `page/videos/*.mp4`. The report is `results.md` here with the page path, the link and the sizes.
