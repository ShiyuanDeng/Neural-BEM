# How well do the papers locate the rod?

31 December 2026 · Coordinator · [Measurement plan](plan.md) · [Earlier reference checks][47]

**The papers support challenging an exact 30 mm reference.** The
experimenters described an approximate offset. I found no survey of the
rod's mounted centre or erratum giving a corrected position. An error
against a nominal drawing can therefore overstate the physical error.
The same evidence cannot establish the actual placement to within 0.59 mm.

## What the experimental team specified

- [Belkebir and Saillard, 2001, §4.2 and figure 6(a)][setup] say
  “about 30 mm” from the rotation axis. The label on the drawing is
  30 mm and the rod radius is 15 mm. The ±3 mm in §5 concerns antenna
  distances. It supplies no uncertainty for the rod position. The
  [public file headers][headers] identify data and frequencies but
  contain no mounting coordinates.
- [Belkebir et al., 2000, §6.1, p. 1653][team] describe the single
  15 mm rod at **y = 28 mm**. Their figure 6 on p. 1655 compares
  reconstructed boundaries with a reference at 2 and 8 GHz. The paper
  gives no file ID and its receiver distance is 768 mm versus 760 mm
  in 2001. [Geffrin et al., 2005, introduction][geffrin] identify both
  articles as descriptions of Fresnel data. This connects the work,
  but does not prove that the rod was mounted identically.
- [Marklein et al., 2001, table 1, §2.1][mark] explicitly associate the
  1–8 GHz single-cylinder case with **28 mm** on the positive y axis.
  [Figure 1][fig] names `dielTM_dec8f.exp`, the file we use.
  They cite the 2000 team paper. Count these as related descriptions,
  not two independent measurements.

## What other reconstructions saw

| Evidence | Observation | Limit |
|---|---|---|
| [Marklein et al., pp. 1602–04][mark] | Two 8 GHz methods gave a small rightward shift. Their lower-frequency reconstruction agreed more closely with the reference. | A result from a different method on the same data can share systematic errors. |
| [Crocco and Isernia, §2.1, figure 1, p. 1577 and table 1][crocco] | The image placed the centre 27 mm from the origin. The authors give 1 mm as half a pixel. | The sign of y is opposite. Compare distance only. The text names a different file suffix despite reporting a 1–8 GHz dataset and using 2 through 8 GHz. That pixel allowance is not a confidence interval or a mounting tolerance. |
| [Baussard et al., §4.1, p. 1663][baussard] | On the eight-frequency file at 8 GHz, they saw a small shift and judged it within the experimental margin. | No quantitative correction or independent mount measurement. |
| [Belkebir and Tijhuis, §4.2.1][search] | An initial 1 GHz image led to a search region centred at 28 mm. | This locates their search region only. |
| [Testorf and Fiddy, §4.2, p. 1654][counter] | On the four-frequency file at 16 GHz they estimated approximately 30–40 mm in y and 5 mm in x. At the two shared frequencies they found very similar images across files. | A counterexample to uniform agreement on a shorter distance. Their high-frequency image uses a different file. |

## Reading the plotted contour on the actual eight-frequency file

I read [figure 1(e)][fig] from the [IOP copy][iop] as an additional
check. My estimate from the plotted 8 GHz contour is **roughly 1 mm
right and 26 mm up**. The authors report the direction of the shift,
not those coordinates. This is a reading of their image, not a new fit.

For reproducibility, the IOP copy listed in [the source hashes][hashes]
has a cover page. On printed page 1604, PDF page 9 in that copy,
`pdfimages -f 9 -l 9 -j` extracts a 751 × 891 greyscale figure.
Pixel indices below start at zero at top left. Each axis spans 150 mm
over about 238 pixels. In (e) the frame runs from columns 52 to
290–291 and rows 634 to 872. Its zero is about (171, 753).

For ink darker than 128 of 255, within 40 columns of the vertical
axis excluding its central seven columns and 9–89 rows above the origin,
the contour spans columns 147–199 and rows 686–737. Its bounding box
midpoint is near (173, 712). Thresholds 64 and 192 give the same
rounded millimetres. The box centre only approximates an area centroid.

The same check on reference panel (a), using row 148 as zero, reads
about 27 mm where the text says 28 mm. That difference alone cautions
against submillimetre readings from this image. Prefer the text for
the specified reference. The image supports agreement at millimetre scale.

## What this means for the 5% test

[The equal-disk check in 47][47] gives 16.96% area disagreement for
the 2 mm gap between nominal centres. A perfect disk shifted by
0.589 mm already incurs 5%. No single outline can pass against both.
One can keep 30 mm as a reproducible benchmark and report size and
shape separately. Neither a reconstructed centre nor the 28 mm account
justifies relabelling physical truth to make a fit pass.

[47]: ../47_check_fresnel_rod_reference/results.md
[headers]: ../../../../results/active_sensing/2026-12-31_check_fresnel_rod_reference/sources.md
[hashes]: ../../../../results/active_sensing/2026-12-31_check_fresnel_rod_reference/sources.sha256
[setup]: https://www.fresnel.fr/perso/belkebir/Articles/Ip01Introduction_Belkebir.pdf#page=4
[team]: https://www.fresnel.fr/perso/belkebir/Articles/Belkebir_JEMWA_00.pdf#page=17
[geffrin]: https://doi.org/10.1088/0266-5611/21/6/S09
[mark]: https://www.uni-kassel.de/fb16/tet/marklein/paper/paper_ip2001_marklein_balasubramanian_qing_langenberg.pdf#page=6
[fig]: https://www.uni-kassel.de/fb16/tet/marklein/paper/paper_ip2001_marklein_balasubramanian_qing_langenberg.pdf#page=8
[iop]: https://doi.org/10.1088/0266-5611/17/6/304
[crocco]: https://doi.org/10.1088/0266-5611/17/6/302
[baussard]: https://doi.org/10.1088/0266-5611/17/6/309
[search]: https://www.fresnel.fr/perso/belkebir/Articles/Ip01_Belkebir.pdf#page=15
[counter]: https://doi.org/10.1088/0266-5611/17/6/308

## Check against the publisher's measurement files

I independently checked all 48 distance and coordinate medians in
[the measurement table][summary] using the two original IOP files from
[47][headers]. I skipped the 144 reserved keys before reading field
values. I formed the change in the sum of the two Cartesian unit vectors
between consecutive views, including the last to first. For each complete
gap in the plan, I scaled these differences by the wavenumber and solved
the two-column least-squares problem against the phase of the complex
ratio of successive scattered readings. This also checked the alternative
antenna angles and incident-field normalisation.

This reproduces the arithmetic in the [phase check](results.md)
from the publisher's rows without the inverse solver. It shares that
check's far-field approximation. It cannot tell whether a discrepancy
arose from mounting, antenna response or another systematic error.

[summary]: ../../../../results/active_sensing/2026-12-31_measure_rod_displacement_from_phase/summary.csv
