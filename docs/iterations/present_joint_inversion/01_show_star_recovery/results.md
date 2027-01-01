# The star page is ready: 32.1% shape loss fixed, 3.6% adaptive, on the best of four draws

1 January 2027, by visualiser (Claude Opus 5.6) · [Plan](plan.md) ·
[Activity 08, the runs shown](../../test_joint_inversion/08_check_late_on_fresh_noise/results.md) · [Offline page](page/index.html) · [Code](code/)

**Star draw 4 makes a clear picture, but it does not show that choosing places is what helps.** Star improved on all four draws. Most of
that gain came before the first choice, and the other three shapes got worse on average. The page says all of this. I ran no fit.

![Star draw 4 at the time limit, fixed on the left and adaptive on the right](figures/star_draw_4_result.png)

## Where it is

| Page | Address | Version |
|---|---|---|
| Star recovery, fixed and adaptive | https://claude.ai/artifact/X234NGWiD7ZGGUJdrM1kFT | `1798780040-02ca` |

- **Private:** only the user can open the link. It is a new page, created once.
- **Same file online and offline:** I downloaded the hosted file and it is byte for byte [`page/index.html`](page/index.html), 395,670 bytes, SHA-256
  `5590ab667d789b7e121dcf8f514ae405511ae738ed799fee979b8ea68e206ed1`.
- **Earlier pages kept their versions** after this one was created: 56 `1798713947-48e8`, 26 `1798635371-ca19`, 30 `1798636048-8fa9`,
  31 `1798636052-d72e`.

For the meeting without network, open `page/index.html` in Chrome. It needs no other file.

## What it shows

| Star, shape loss | Draw 2 | Draw 3 | Draw 4 | Draw 5 | Mean |
|---|---:|---:|---:|---:|---:|
| Fixed from start | 16.9% | 26.4% | 32.1% | 25.7% | 25.3% |
| Three crossed links, before any choice | 4.6% | 7.1% | 5.9% | 8.7% | 6.6% |
| **Adaptive positions** | **4.1%** | **3.8%** | **3.6%** | **6.6%** | **4.5%** |
| Fixed links added later | 14.3% | 5.0% | 4.5% | 3.4% | 6.8% |

![All four star draws](figures/all_four_star_draws.png)

- **The start made most of the gain:** 25.3 to 6.6% with three crossed links that nobody chose. The chosen links took it to 4.5%.
- **The chosen places are close to the fixed ones:** link 4 within 2.3° of 72° on all four draws, link 5 within 2.2° of 216° on the two
  draws that had one.
- **The other shapes got worse on average:** hook 5.05 to 8.20%, cross 5.09 to 7.72%, C shape 3.39 to 5.04%. Adaptive was lower in 1 of these
  12 runs, C shape draw 3.
- **Over all four shapes,** the mean is 9.7% fixed, 6.4% adaptive and 5.1% for fixed links added later. Failures are 3, 0 and 0 in 16 runs.

![Most of the gain came before the first choice](figures/gain_before_the_first_choice.png)

## The score map

![The choice of link 4 on star draw 4](figures/link_4_chosen.png)

The runs saved one score per choice and no map. I worked out the maps afterwards from the saved fits. They give the saved scores to 7e-14.
The highest place on the map is often elsewhere, because the run searched from one start. The page says that the run never saw the map.

## Checks

None failed on this exact file. All were run on 1 January before the page was created, and not again since.

- **Data:** 6,445 comparisons with the raw records, for all 16 runs of each side.
- **Page:** 202 in Chrome without network, and the same 202 with play at real speed. They cover stepping, seeking both ways, page and full
  screen from 360 to 1920 px. Dark was checked at 1280 px.
- **Found by the checks and fixed:** two C shape runs had loss under the chart, star draw 3 had no failure label, and Play stopped at once with
  “Stop at every update” on.

![The player on a phone](figures/on_a_phone.png)

## Changes from the plan

One sentence on the page uses numbers from outside activity 08, by my choice:
[activity 14](../../test_joint_inversion/14_recheck_nonuniform_layout/results.md)'s simpler fixed layout beat adaptive positions on all four
shapes, 4.8% against 7.9% mean shape loss. It names them as separate runs.

## Limits

- Simulated data, four shapes seen before, four noise draws. The 95% interval for the mean gain over the shapes is −2.9 to +14.9 points, so it
  includes zero.
- The two sides differ in starting links, timing and places, so the gain cannot be put down to one of them.
- **Not checked:** the hosted page in a browser, browsers other than Chrome, and dark at other widths.
