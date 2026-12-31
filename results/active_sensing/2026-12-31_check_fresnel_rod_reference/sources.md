# Sources checked on 31 December 2026 for activity 47

## Original single-rod measurements

The [IOP supplement](https://iopscience.iop.org/article/10.1088/0266-5611/17/6/301/data)
served eight files. I downloaded the two single-rod files via its first
two links. Both ten-line headers identify Institut Fresnel TEM, 16 September
1999, a circular off-centre dielectric, TM with axial E, 36 views and 49
receivers per view. They give the frequency list and a contact. Neither
specifies centre, placement error, diameter or machining tolerance.

| IOP file | GHz | Rows | Use |
|---|---|---:|---|
| `dielTM_dec8f.exp` | 1 through 8 | 14,112 | 41 and 45 used 2 through 6 from this table |
| `dielTM_dec4f.exp` | 4, 8, 12, 16 | 7,056 | Checked its header and file identity only |

Removing the ten header lines and appending one LF gives the exact
[CC-CSI tables](https://github.com/TUDsun/CC-CSI/tree/73a64e163da34e63fa33f8abe196b9004f45d342/FresnelData/The_first_opus)
including row order. See [the two hash pairs](supplements.json). No new
field files are needed in the checkout. The download links expire.
Use the supplement page for the originals.

## Position and size

- [Belkebir and Saillard, pp. 1567–70](https://www.fresnel.fr/perso/belkebir/Articles/Ip01Introduction_Belkebir.pdf#page=3)
  give the setup, approximate displacement, radius, array geometry and
  file definitions. Fig. 6(a) is the single rod. Fig. 6(b) has two rods.
- [Belkebir et al., pp. 1651–53](https://www.fresnel.fr/perso/belkebir/Articles/Belkebir_JEMWA_00.pdf#page=15)
  describe a 15 mm radius, +28 mm along y, 36 by 49, 2 and 8 GHz for
  the rod. Their receiver distance is 768 ± 3 mm. No file name is given.
  These scanned pages were read visually.
- [Marklein et al., Table 1 and §2.1](https://www.uni-kassel.de/fb16/tet/marklein/paper/paper_ip2001_marklein_balasubramanian_qing_langenberg.pdf#page=6)
  tie the **same eight-frequency file** to a 30 mm diameter centred on
  the y axis at +28 mm. [Fig. 1(a), p. 1604](https://www.uni-kassel.de/fb16/tet/marklein/paper/paper_ip2001_marklein_balasubramanian_qing_langenberg.pdf#page=8)
  shows the reference with axes. Panels (b)–(e) are reconstructions.
  See also the [publisher](https://doi.org/10.1088/0266-5611/17/6/304).
  Section 1 repeats the 720/760 mm distances. The earlier team paper is
  cited. The two papers need not represent independent surveys.
- [Belkebir and Tijhuis, Fig. 6 and §4.2.1](https://www.fresnel.fr/perso/belkebir/Articles/Ip01_Belkebir.pdf#page=9)
  give the same file and positive y. Their +28 mm **search box** followed
  the 1 GHz image. Their approximate source and receiver distances on
  p. 1682 appear in the reverse order to the setup paper.
- [Geffrin et al., Fig. 4 and §§3.1–3.2](https://doi.org/10.1088/0266-5611/21/6/S09)
  redraw the first single rod above the origin at 30 mm diameter. The
  31 mm plastic cylinder and redesigned support belong to the next set.
  The displacement inferred in §5.1 concerns FoamDielExt.
- [Fatone et al., Table 1, p. 1696](https://doi.org/10.1088/0266-5611/17/6/311)
  tabulate (0, −30) mm for both single-rod files. The scalar distance
  agrees with the introduction. The signed position conflicts with
  Marklein in a common frame. The table gives no transformation to our
  reader. [Testorf and Fiddy, Fig. 1 and text](https://doi.org/10.1088/0266-5611/17/6/308)
  illustrate the distinction between source position and propagation
  direction. That example does not establish Fatone's convention.
- [Crocco and Isernia, p. 1577](https://doi.org/10.1088/0266-5611/17/6/302)
  estimate a centre and a half-pixel uncertainty from their image.
  [Baussard et al., §4.1.2](https://doi.org/10.1088/0266-5611/17/6/309)
  discuss a small shift within experimental error. Neither supplies a
  submillimetre survey for the table.
- [Bloemenkamp et al., p. 1616](https://doi.org/10.1088/0266-5611/17/6/305)
  document opposite-receiver calibration by source and frequency and
  the limits of using a line source for a directional horn.

## Access limits and copies

The former Sabouroux and Pezin distribution at
`www.loe.u-3mrs.fr/inverse_scat/`, cited in the issue, did not resolve.
The corresponding paths on the current Fresnel host returned 404.
The archive index lists a [2004 capture](https://web.archive.org/web/20040105124321/http://www.loe.u-3mrs.fr:80/inverse_scat/scattering_exp.htm)
but the archive returned 429. This leaves the former site unverified.
The original IOP data, setup paper and same-file source above were accessible.

[Source hashes](sources.sha256) identify the copies inspected. IOP PDF
downloads may include a varying cover page. Use printed pagination.
