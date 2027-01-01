# Late held had the lowest loss at six links

1 January 2027 · [Plan](plan.md) · [Draws, timings, costs and paired comparisons](tables.md) · [State](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/state.json)

**Keep late held at six links only.** Late improved on fixed by 15.3%
(.01064, 95% interval about zero to .03193). It lost to X by 7.1% and
late held by 27.1%. All these intervals include zero. The five-link
incumbent remains late. No safety conclusion from four objects.

| Four shapes, draws 6 and 7 | Loss | Area | Material error | Mean boundary p95 mm | Mean s | Mean links |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | .06958 | .07424 | .00633 | 3.67 | .531 | 6 |
| Fixed held | .06958 | .07424 | .00633 | 3.67 | .609 | 6 |
| X | .05503 | .05640 | .00773 | 2.39 | .960 | 4.38 |
| Late held | .04637 | .04785 | .00846 | 2.02 | .942 | 5.38 |
| Late | .05894 | .06354 | .00932 | 7.45 | .909 | 5.88 |

Late cut star loss .15846 to .02566 then raised it .14921 to .19687.
Late held improved star on both draws (.07361 and .03506) but hurt
hook on draw 6 (.04243 to .05761). C shape improved slightly on draw 7
with late held. Cross barely moved. X gave the lowest mean star loss
but lost to fixed on C shape, hook and cross on both draws.

All 40 answers valid, no failures or execution errors within six links,
30 readings, 1.0071000597410602 s. CPU 6, one thread, `0862b38d5`,
52.32 s wall. Keep separate from the four-link comparison.

Next check four intermediate frequencies for the position, order
and frequency comparison with `bash experiments/joint-inversion/local/cpu.sh menu.py`.
