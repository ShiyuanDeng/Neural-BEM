# One-page visualisation of the topology results

Made on 1 December 2026 by `investigator-claude`. [Plan](plan.md). No new fit and no new solve: everything on the page is drawn from saved results.

## Where it is

- **In the repository:** [page/index.html](page/index.html), with its images in `page/panels/` and its videos in `page/videos/`. Open the file in a browser from a checkout.
- **As a link:** https://claude.ai/artifact/9XdEv4itCXXjJd8KjbML2j. It is a private Artifact: only its owner, and people the owner shares it with, can open it.

## What is on it

| Part | Content |
|---|---|
| Opening | The question, the answer in one sentence, and four numbers from [activity 22](../22_summarise_the_topology_work/results.md): 12 of 20 rings found, 40 of 40 filled-copy observations kept solid, no hole in the wrong place, 5 to 9 s per observation |
| End results | The ten scenes of [activity 19](../19_test_the_fine_mesh/results.md), clean rows, original 64-node schedule. For each ring and each filled copy: the truth, the outer-only map and the nested map, with the decision, its reason and a frame around the selected map. 6 of the 10 rings were found |
| Shape evolution | Four short clips replaying a nested fit move by move: scene 215 and scene 246 (rings found), scene 271 (ring missed on the core ceiling alone) and scene 271's filled copy (kept solid) |
| Why rings are missed | Four sentences from activities [18](../18_validate_the_revised_schedule/results.md), [19](../19_test_the_fine_mesh/results.md) and [20](../20_check_the_core_estimate/results.md), and the 64% from [15](../15_diagnose_ring_recovery/results.md) |
| The command | The one-input command of [activity 21](../21_deliver_the_cavity_decision/results.md) and its limits |

The look follows the legacy renderer: light surface, the blue ramp for maps, an amber accent for the true air region and the outer curve. The page also has a dark theme.

## How it was drawn

- **Panels.** Each is a saved 64 × 64 map drawn with one colour scale, 1.0 to 2.5. The maps are the frozen ones of activity 19; the decisions are its frozen calls; the overlaps and errors are its saved scores. A filled copy's truth is rebuilt by the fill rule of activity 15.
- **Clips.** Each frame takes one accepted move from the fit's committed `accepted.json`, draws its two curves over the truth and rasterises the scene they describe. Rasterising a saved scene is drawing, not solving.
- **Numbers.** Taken from the reports linked above.

```bash
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.visualise_topology_results.build_page
```

It needs the extracted `maps.tar.gz` of activity 19 and the released MNIST archive. [Script](../../../../experiments/visualise_topology_results/build_page.py) · [Page template](../../../../experiments/visualise_topology_results/page_template.html)

## Sizes

| | Files | Size |
|---|---:|---:|
| Page | 1 | 23 kB |
| Panels, PNG, 256 × 256 | 60 | about 0.34 MB |
| Videos, H.264, 720 × 380, 10 s or less each | 4 | 0.24 MB |
| **All** | **65** | **0.60 MB** |

Every image and video the page links is tracked in Git under `docs/`, where PNG and MP4 files are not ignored.

## Checks

- I looked at one scene's six panels and at one frame from two clips. I did not view the page in a browser.
- The page links 60 images and 4 videos; all 64 exist beside it and all are committed.

## Limits

- The pictures show one blind cohort of ten scenes, clean rows. The counts over three cohorts are in the opening numbers only.
- Clips show the nested fit of four scenes chosen in the plan. They show accepted moves, not rejected trials.
- Simulated data, one release, centred digits.
