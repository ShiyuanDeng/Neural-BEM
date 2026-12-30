# After wide starts, all 72 paired picks brought Tx and Rx together

30 December 2026 · [Plan](plan.md) · [All picks and scores](../../../../results/active_sensing/2026-12-30_start_with_separated_sensors/picks.csv) · [Area errors](../../../../results/active_sensing/2026-12-30_start_with_separated_sensors/areas.csv) · [Run record](../../../../results/active_sensing/2026-12-30_start_with_separated_sensors/state.json)

**Yes, when each transmitter is read only by its paired receiver (A).**
Starting 60° or 180° apart, all 36 later pairs at each start landed
within 0.01°. The largest gap was 0.00110°. Of the 72 pairs, 33 had
exactly equal angles. Allowing two free angles gained less than
0.000000001 nat over the best equal-angle choice found in every case.

**No, when every receiver hears every transmitter and the rule chooses
the new pair jointly (C).** None of the 72 later pairs landed within
0.01°. The smallest gap was 0.799°. Each start gave 13 gaps below 5°
and 19 above 30°. The score advantage was often small at the fifth pick.

Both starts used the same six initial sites. We kept three
transmitters and three receivers. The 60° start paired 0° with 60°,
120° with 180° and 240° with 300°. The 180° start used the same
transmitters with receivers at 180°, 300° and 60° respectively.
Later picks could use any angle. The six sites constrain only the start.

## How often did the angles coincide?

Columns 4–6 count gaps at most 0.01° out of 12 picks each. The next
four counts use all 36 picks per row. Each gap is the shorter arc.
The thresholds overlap. The last two rows used the earlier rule that
merged reciprocal links within 0.001°. The other C rows count every
ordered reading, including independent noisy readings of reciprocal links.

| Rule and start | 4 | 5 | 6 | ≤0.01° | <5° | >30° | >90° | Median gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A 0° | 12 | 12 | 9 | 33 | 33 | 3 | 3 | <0.0001° |
| A 10° | 12 | 12 | 10 | 34 | 34 | 2 | 2 | <0.0001° |
| A 60° | 12 | 12 | 12 | 36 | 36 | 0 | 0 | <0.0001° |
| A 180° | 12 | 12 | 12 | 36 | 36 | 0 | 0 | 0° |
| C 0° | 8 | 7 | 5 | 20 | 24 | 12 | 11 | <0.0001° |
| C 60° | 0 | 0 | 0 | 0 | 13 | 19 | 6 | 33.20° |
| C 180° | 0 | 0 | 0 | 0 | 13 | 19 | 7 | 32.45° |
| C 10° merged | 0 | 0 | 0 | 0 | 17 | 15 | 12 | 8.18° |
| C 0° merged | 6 | 5 | 3 | 14 | 19 | 17 | 15 | 1.89° |

The five saved counts agree with the coordinator’s count. The smallest
gap in the older merged 0° joint run was 0.001575°, just above the merge
threshold. None of its 14 close picks was exactly coincident. The 10°
joint run also used merging, so comparisons with ordered C use 0° as the
direct reference. Activity 15 checked that paired A repeated activity 14.

Starting wide did not weaken A’s preference for one angle. All exceptions
in the saved paired runs came at pick 6, both peanut draws at each start
and asymmetric draw 3 at 0°. For ordered C the starting layout mattered.
The count within 0.01° fell from 20 of 36 at 0° to zero at either wide start.

## Earlier stations or fitted shape?

**The earlier layout alone can change the joint decision.** At pick 4
we kept the fitted ten numbers and misfit from each new history. Giving
the selector a hypothetical layout of three coincident pairs at 0°, 120°
and 240° brought **21 of 24** joint choices together, up from zero.
That is 10 of 12 using fits from 60° and 11 of 12 from 180°. The three
exceptions were circles. With paired readings all 24 stayed together.

The rule uses earlier angles to tell which measurements would add
information. For C the new transmitter also reaches the old receivers
and the new receiver hears the old transmitters. When the old Tx and Rx
sites coincide, exchanging the new Tx and Rx leaves the set of clean
links unchanged by reciprocity. Separating the two sets removes that
symmetry. The check changes both the earlier links and the new links
to those stations. It cannot separate their effects.

The two wide C starts have the **same** three Tx sites and the **same**
three Rx sites. They measure the same nine links. Pair labels change
which noise draw lands on a link. At a fixed fit, swapping those two
layouts moved the fourth gap by less than 0.000032°. Changing the fit
at a fixed layout moved the gap by up to 29.8°. The fit affects the
size of the separation even though every fourth pick remained separate.

At picks 4–6 we also exchanged the 60° and 180° histories at each
shape and draw. The table counts changes of the together decision.
Original compares the two actual picks. Stations holds each fit fixed
and changes the earlier positions. Fit holds each layout fixed and
changes the fitted numbers and misfit. The final two columns repeat
those checks for gaps above 30°.

| Rule | Pick | Original changes / 12 | Earlier stations / 24 | Fit / 24 | Stations, 30° / 24 | Fit, 30° / 24 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 4 | 0 | 0 | 0 | 0 | 0 |
| A | 5 | 0 | 0 | 0 | 0 | 0 |
| A | 6 | 0 | 0 | 0 | 0 | 0 |
| C | 4 | 0 | 0 | 0 | 0 | 0 |
| C | 5 | 0 | 0 | 0 | 0 | 0 |
| C | 6 | 0 | 0 | 0 | 4 | 0 |

The two nearby states used by the rule were recalculated for each
layout. Here “fit” includes material and misfit as well as outline.
The selector never reads past field values directly. Their effect enters
through the fit. The coincident-layout check isolates the first new pick
only. Later decisions also inherit earlier choices. These [192 placement
checks](../../../../results/active_sensing/2026-12-30_start_with_separated_sensors/diagnosis/)
acquired no data and used no old fit or reading.

## How much did two free angles gain?

Median score differences in nats by pick, then the number of numerical
ties out of 36 and the largest difference. Each difference is the
selected pair’s score minus the best equal-angle score found. Absolute
differences up to 0.000001 nat are printed as ≈0. A tiny negative value
is possible because the comparison search runs after the choice.

| Rule and start | Pick 4 | Pick 5 | Pick 6 | Ties | Largest gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| A 0° | ≈0 | ≈0 | ≈0 | 33 | 0.122 |
| A 10° | ≈0 | ≈0 | ≈0 | 33 | 0.0787 |
| A 60° | ≈0 | ≈0 | ≈0 | 36 | ≈0 |
| A 180° | ≈0 | ≈0 | ≈0 | 36 | ≈0 |
| C 60° | 0.164 | 0.00201 | 0.0219 | 0 | 0.311 |
| C 180° | 0.183 | 0.00203 | 0.0237 | 0 | 0.345 |

For C the fifth pick gained a median of about 0.002 nat at either
wide start. Across all three picks 27 of 72 gains were below 0.01 nat.
For example, asymmetric draw 3 at 180° gained just 0.00987 nat at
pick 6 despite a 112.79° separation. The score predicts information
gain. Area error is measured separately below.

The new equal-angle search kept the best sampled point and refined
every local peak among the 36 samples spaced by 10°. It also kept A’s
original equal-angle candidate. The lowest signed difference was
−0.000000000000057 nat. Both searches give the best values found
with finite sampling and local refinement. They cannot certify a
global maximum.

### New picks by shape and draw

Each cell gives **draw 2 / draw 3**, in degrees with the gain in nats
in parentheses. Counts out of six are **≤0.01° / <5° / >30° / >90°**.

| Rule and start | Shape | 4 | 5 | 6 | Counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| A 60° | Circle | 0 (≈0) / 0 (≈0) | 0 (≈0) / 0 (≈0) | <0.0001 (≈0) / 0 (≈0) | 6/6/0/0 |
| A 60° | Kite | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / 0 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 60° | Peanut | 0 (≈0) / 0.0001 (≈0) | 0.0009 (≈0) / 0 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 60° | Star | 0 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / 0 (≈0) | 6/6/0/0 |
| A 60° | Asymmetric | <0.0001 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / 0 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 60° | C shape | 0 (≈0) / 0.0004 (≈0) | 0.0003 (≈0) / 0.0011 (≈0) | 0.0011 (≈0) / 0.0007 (≈0) | 6/6/0/0 |
| A 180° | Circle | <0.0001 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / 0 (≈0) | 6/6/0/0 |
| A 180° | Kite | <0.0001 (≈0) / 0 (≈0) | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 180° | Peanut | 0 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | 0 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 180° | Star | 0 (≈0) / <0.0001 (≈0) | 0 (≈0) / 0 (≈0) | 0 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 180° | Asymmetric | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / 0 (≈0) | 0 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 180° | C shape | 0 (≈0) / <0.0001 (≈0) | 0 (≈0) / 0 (≈0) | 0.0002 (≈0) / 0.0001 (≈0) | 6/6/0/0 |
| C 60° | Circle | 40.75 (0.145) / 69.31 (0.311) | 162.41 (0.14) / 163.49 (0.115) | 37.36 (0.0903) / 4.61 (0.00273) | 0/1/5/2 |
| C 60° | Kite | 31.51 (0.202) / 34.90 (0.224) | 69.61 (0.0551) / 68.57 (0.0538) | 72.57 (0.083) / 72.49 (0.0739) | 0/0/6/0 |
| C 60° | Peanut | 26.16 (0.105) / 28.07 (0.111) | 2.25 (0.000465) / 2.53 (0.000603) | 3.88 (0.00149) / 2.94 (0.0009) | 0/4/0/0 |
| C 60° | Star | 3.06 (0.00353) / 1.87 (0.000699) | 2.27 (0.00171) / 2.47 (0.00196) | 16.13 (0.0234) / 14.71 (0.0204) | 0/4/0/0 |
| C 60° | Asymmetric | 74.71 (0.253) / 80.22 (0.203) | 2.80 (0.00203) / 0.922 (0.000227) | 112.61 (0.0101) / 177.27 (0.0186) | 0/2/4/2 |
| C 60° | C shape | 77.05 (0.164) / 75.96 (0.164) | 3.54 (0.00226) / 3.30 (0.00199) | 90.64 (0.0342) / 90.45 (0.0353) | 0/2/4/2 |
| C 180° | Circle | 70.55 (0.345) / 50.40 (0.295) | 172.71 (0.0923) / 166.47 (0.122) | 3.83 (0.00179) / 146.36 (0.0389) | 0/1/5/3 |
| C 180° | Kite | 31.21 (0.198) / 33.69 (0.211) | 68.14 (0.0518) / 68.03 (0.047) | 72.63 (0.079) / 72.60 (0.079) | 0/0/6/0 |
| C 180° | Peanut | 27.52 (0.111) / 27.47 (0.0995) | 2.35 (0.000487) / 1.69 (0.000294) | 3.73 (0.0014) / 3.61 (0.00127) | 0/4/0/0 |
| C 180° | Star | 2.85 (0.00234) / 2.97 (0.00289) | 2.50 (0.002) / 2.28 (0.00169) | 15.92 (0.023) / 14.97 (0.0208) | 0/4/0/0 |
| C 180° | Asymmetric | 79.46 (0.192) / 74.16 (0.253) | 0.799 (0.00017) / 2.84 (0.00203) | 177.21 (0.0244) / 112.79 (0.00987) | 0/2/4/2 |
| C 180° | C shape | 77.10 (0.174) / 76.30 (0.164) | 3.51 (0.00229) / 3.29 (0.00203) | 90.36 (0.0322) / 90.30 (0.0325) | 0/2/4/2 |

### Saved picks by shape and draw

Same columns. Saved A retained a refined equal-angle choice. At 10°,
asymmetric draw 3, pick 4, the free search found an almost equal pair
at a different angle from the saved equal candidate. Its 0.000854 nat
advantage need not come from separating the antennas. For saved C only
the best equal-angle **grid** seed was stored. Values marked ≤ are
upper bounds on the gain over an optimised equal choice, rounded for
display. The merged rule can change the number of readings at equality.
We used only the saved records, without rescoring or refitting.

| Rule and start | Shape | 4 | 5 | 6 | Counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| A 0° | Circle | 0 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / 0 (≈0) | 6/6/0/0 |
| A 0° | Kite | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / <0.0001 (≈0) | 0 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 0° | Peanut | <0.0001 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / 0 (≈0) | 160.12 (0.071) / 160.19 (0.0411) | 4/4/2/2 |
| A 0° | Star | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 0° | Asymmetric | <0.0001 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / 168.05 (0.122) | 5/5/1/1 |
| A 0° | C shape | 0 (≈0) / 0.0003 (≈0) | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 10° | Circle | <0.0001 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | 0 (≈0) / 0 (≈0) | 6/6/0/0 |
| A 10° | Kite | <0.0001 (≈0) / 0 (≈0) | 0 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / 0 (≈0) | 6/6/0/0 |
| A 10° | Peanut | <0.0001 (≈0) / 0 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | 158.63 (0.0151) / 164.26 (0.0787) | 4/4/2/2 |
| A 10° | Star | 0 (≈0) / 0 (≈0) | 0 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 10° | Asymmetric | 0 (≈0) / <0.0001 (0.000854) | <0.0001 (≈0) / <0.0001 (≈0) | <0.0001 (≈0) / <0.0001 (≈0) | 6/6/0/0 |
| A 10° | C shape | 0.0003 (≈0) / 0.0003 (≈0) | 0 (≈0) / <0.0001 (≈0) | 0 (≈0) / 0.0004 (≈0) | 6/6/0/0 |
| C 0° | Circle | <0.0001 (≤0.0178) / 121.54 (≤0.0147) | 163.13 (≤0.021) / 34.51 (≤0.0297) | 2.76 (≤0.0104) / 110.77 (≤0.0604) | 1/2/4/3 |
| C 0° | Kite | <0.0001 (≤0.000253) / <0.0001 (≤0.00228) | <0.0001 (≤0.00138) / <0.0001 (≤0.00725) | <0.0001 (≤0.00571) / <0.0001 (≤0.000241) | 6/6/0/0 |
| C 0° | Peanut | <0.0001 (≤0.0292) / <0.0001 (≤0.019) | <0.0001 (≤0.00393) / <0.0001 (≤0.00628) | <0.0001 (≤0.00108) / <0.0001 (≤0.000433) | 6/6/0/0 |
| C 0° | Star | 111.62 (≤0.124) / 111.86 (≤0.113) | 113.76 (≤0.152) / 113.49 (≤0.159) | 0.085 (≤0.0135) / 0.104 (≤0.0146) | 0/2/4/4 |
| C 0° | Asymmetric | <0.0001 (≤0.00231) / <0.0001 (≤0.00279) | <0.0001 (≤0.000853) / <0.0001 (≤0.000202) | 173.60 (≤0.0164) / 173.74 (≤0.0192) | 4/4/2/2 |
| C 0° | C shape | <0.0001 (≤0.00659) / 174.98 (≤0.0104) | <0.0001 (≤0.00765) / 2.07 (≤0.00997) | <0.0001 (≤0.0122) / 174.88 (≤0.0294) | 3/4/2/2 |
| C 10° merged | Circle | 9.85 (≤0.0166) / 148.43 (≤0.176) | 140.85 (≤0.0543) / 4.57 (≤0.00329) | 89.45 (≤0.0725) / 10.24 (≤0.00778) | 0/1/3/2 |
| C 10° merged | Kite | 6.52 (≤0.00692) / 67.67 (≤0.0237) | 21.32 (≤0.00515) / 81.22 (≤0.0755) | 1.31 (≤0.00307) / 3.15 (≤0.00296) | 0/2/2/0 |
| C 10° merged | Peanut | 1.97 (≤0.014) / 2.74 (≤0.0119) | 0.934 (≤0.00135) / 0.877 (≤0.000103) | 0.196 (≤1.11e-05) / 0.041 (≤0.000194) | 0/6/0/0 |
| C 10° merged | Star | 110.93 (≤0.152) / 111.27 (≤0.137) | 114.60 (≤0.152) / 114.28 (≤0.16) | 0.067 (≤7.22e-05) / 0.083 (≤4.72e-05) | 0/2/4/4 |
| C 10° merged | Asymmetric | 0.380 (≤0.00525) / 0.331 (≤0.00629) | 1.20 (≤0.00186) / 1.46 (≤0.00104) | 173.98 (≤0.0338) / 174.15 (≤0.0372) | 0/4/2/2 |
| C 10° merged | C shape | 175.44 (≤0.0367) / 174.41 (≤0.0553) | 1.84 (≤0.0041) / 1.76 (≤0.00452) | 170.86 (≤0.0197) / 170.26 (≤0.0201) | 0/2/4/4 |
| C 0° merged | Circle | 139.19 (≤1.2) / 144.73 (≤1.28) | 138.05 (≤0.681) / 161.20 (≤0.678) | 0.856 (≤0.432) / 111.91 (≤0.493) | 0/1/5/5 |
| C 0° merged | Kite | 0.0016 (≤1.03) / 71.14 (≤1.03) | 0.0027 (≤0.605) / 76.09 (≤0.764) | 0.0016 (≤0.382) / 1.44 (≤0.369) | 3/4/2/0 |
| C 0° merged | Peanut | 0.0027 (≤1.2) / 0.0030 (≤1.2) | 0.0019 (≤0.61) / 0.0020 (≤0.614) | 0.0016 (≤0.402) / 0.0017 (≤0.403) | 6/6/0/0 |
| C 0° merged | Star | 112.12 (≤1.22) / 112.18 (≤1.22) | 112.95 (≤0.834) / 113.05 (≤0.829) | 0.045 (≤0.393) / 0.050 (≤0.392) | 0/2/4/4 |
| C 0° merged | Asymmetric | 0.0024 (≤1.05) / 0.0017 (≤1.05) | 0.0019 (≤0.701) / 0.0017 (≤0.7) | 174.04 (≤0.399) / 174.11 (≤0.401) | 4/4/2/2 |
| C 0° merged | C shape | 0.0020 (≤1.15) / 175.78 (≤1.18) | 109.30 (≤0.576) / 2.35 (≤0.599) | 108.50 (≤0.513) / 175.90 (≤0.47) | 1/2/4/4 |

## Area error was secondary

Mean percentage of true area missing or added. The first four columns
average two draws of circle and kite. The next four average two draws
of peanut, star, asymmetric and C shape. The ten-number family cannot
draw those four exactly. Each count includes all fits, even failed data
checks, with errors capped at 200% and invalid fits charged 200%.

| Rule and start | Circle and kite, 3 | 4 | 5 | 6 | Other four, 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A 0° | 3.49 | 3.03 | 2.02 | 1.30 | 26.62 | 26.87 | 22.30 | 19.13 |
| A 10° | 3.27 | 2.62 | 1.92 | 1.40 | 37.48 | 36.60 | 20.58 | 19.57 |
| A 60° | 5.99 | 2.55 | 1.92 | 1.72 | 31.77 | 23.13 | 22.20 | 22.14 |
| A 180° | 68.71 | 7.61 | 2.42 | 1.83 | 120.66 | 68.10 | 20.09 | 20.56 |
| C 0° | 1.77 | 1.00 | 0.71 | 0.47 | 23.90 | 21.18 | 20.91 | 20.84 |
| C 60° | 2.04 | 1.34 | 0.95 | 0.65 | 25.47 | 21.74 | 18.56 | 19.65 |
| C 180° | 2.12 | 1.11 | 0.84 | 0.71 | 25.29 | 21.69 | 18.52 | 19.71 |
| C 10° merged | 1.71 | 0.99 | 0.89 | 0.55 | 23.31 | 20.09 | 20.67 | 20.12 |
| C 0° merged | 1.98 | 1.02 | 0.80 | 0.47 | 23.06 | 20.91 | 18.94 | 18.65 |

Opposite paired sensors gave especially poor first fits. The two kite
errors were 66.64% and 198.67% at three pairs. C shape draw 3 reached
270.32%, capped at 200%. By six pairs the circle and kite mean for
that start fell to 1.83%. Equal-angle placement persisted even after
poor fits. These results describe six shapes with only two draws each.
Successive picks in a draw share readings.

## Run and checks

[Runner](../../../../experiments/choose_next_pair/separated_starts.py) · [Timing](../../../../results/active_sensing/2026-12-30_start_with_separated_sensors/timing.json) · [Fits and decisions](../../../../results/active_sensing/2026-12-30_start_with_separated_sensors/fits/) · [Field checks](../../../../results/active_sensing/2026-12-30_start_with_separated_sensors/checks/)

The plan was pushed in `3e62cf418`. Circle draw 2 at 60° took 12.51
seconds for both arms on one thread. We kept its eight fits in
`a6fb09aa5`. Four one-thread CPU workers took another 95.45 seconds
for the other 184 fits, placement checks and tables. No missing cases,
fallbacks or extra fits. All 192 fits were valid. We checked Tx and Rx
roles, slot counts and unchanged prefixes for every new record.

TG-002, contrast 4 estimated, noise 0.0004445 per real component matched
by slot, five real frequencies from 0.4 to 1.2 GHz in steps of 0.2 GHz.
One centred start per fit, modal Müller and slider band-1 warm-up on
the lowest frequency, no localisation, then activity 15’s ten-number
fit and conditional continuation. Both arms used the original three-state
placement score. Truth was confined to generating measurements and
checking errors. No defaults changed and no wider fit ran.

- At 60° A and C each passed the paired or ordered data check on 16 of
  48 fits. At 180° A passed 14 and C passed 16. Only circle and kite
  passed. Both three-pair kites failed in A at 180°. Settled counts were
  40 and 39 at 60°, then 35 and 40 at 180°, in A and C order.
- All 24 field checks passed. The largest relative discrepancy against
  finer or independent predictions was below 0.00000000000017.
- A reported 14 precision warnings across eight picks. C reported none.
  Three additional equal-angle refinements warned in A at 180°. The
  separate layout checks reported 16 warnings in A and one in C.
  We retained all results. No actual pick used an invalid neighbouring state.

Saved comparisons use [11 paired](../../../../results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl),
[12 joint](../../../../results/active_sensing/2026-12-29_cross_pair_reception_continued/fits/)
including its [first shared fit](../../../../results/active_sensing/2026-12-29_cross_pair_reception/steps.jsonl),
[14 paired and joint](../../../../results/active_sensing/2026-12-29_zero_gap_start/fits/)
and [15 ordered joint](../../../../results/active_sensing/2026-12-29_ordered_readings/fits/).
