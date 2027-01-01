# Earlier detail recovered one draw of star 5

1 January 2027 · [Plan](plan.md) · [448 paths](tables.md). 45.75 s.
**Keep for screening.** Earlier detail improved joint from .05450 to
.05084 with no new failures. The gain interval includes zero. It used
the same readings as the matched joint arm. All 320 choices entered
the fit. Five fell behind by .01677 [.00532,.03050].

| Method | Loss | Failed | Mean s |
|---|---:|---:|---:|
| Five | .06761 | 2 | .4582 |
| Five with reuse and cheaper warm-up | .06741 | 2 | .3420 |
| Joint with reuse and cheaper warm-up | .05450 | 2 | .3695 |
| Same joint with earlier release | .05084 | 1 | .3620 |

The cheaper warm-up saved .079 s on joint. Maximum change in the
warm centre or radius was .0000033 mm. Even this changed 11 rounded
pair coordinates, which also changes their noise. No new failures.
Time fell 21% versus original five. Equally optimised five was still
20 ms faster. A speed gain from adaptation is unsupported.

Star 5 draw 0 improved from .352 to .151. Draw 1 went from .327 to
.347 even though both used the same order and frequency schedules.
The third-stage cost fell to 45 on draw 1, better than 57 on draw 0.
The outline moved the wrong way. The last two stages did not recover
it. Material error was only 5%. All failures in this batch were star 5.
Star 21 draw 1 regressed most against five, smooth 4 was typical and
star 29 draw 0 gained most. These are development indices only.

Stage five took 97 ms. Of 382 accepts, 61 cut cost by less than .1%.
The last step worsened loss by .00019 on average, but that does not
justify dropping every last step. Test an online stop and smaller
frequency increments in [26](../26_shorten_frequency_jumps/plan.md).

`bash experiments/joint-inversion/local/cpu.sh choices.py jump dev`
