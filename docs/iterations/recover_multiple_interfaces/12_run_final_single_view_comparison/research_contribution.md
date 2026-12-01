# Choosing between a boundary fit and a learned dielectric image

The finalist makes two complete maps from the same transmitter’s 32 complex receiver samples. A boundary-element inverse fits interfaces and material values independently of the network. The supervised April network predicts induced current. Its solver converts that current to permittivity, and the finalist clips the map to [1, 1.5]. A common forward solver replays each map and returns the one with the smaller discrepancy on those same samples. [Locked protocol](../11_prepare_final_replay_controls/plan.md) · [Activity 09 prior-art memo](../09_correct_learned_images_with_boundary_fits/prior_art.md)

## Closest primary work

| Source | What the authors combine |
|---|---|
| Chehelgami, LoVetri and Khoshdel | Direct precedent for the selection rule. In their single-frequency example, they replay 100 permittivity maps sampled from one conditional diffusion model and choose the smallest scattered-field error on a 24 × 24 multistatic acquisition. [§§II-B.4 and III-A](https://arxiv.org/html/2510.25729v1) · [Journal article](https://doi.org/10.1109/OJAP.2026.3727556) |
| Hagemann et al. and Michalski | Hagemann et al. fit a penetrable boundary from one incident plane wave with prescribed material constants. Michalski fits both elliptical geometry and dielectric properties using 26 source positions. Each uses the field residual to update the physical inverse. [Hagemann et al., §6](https://www.waves.kit.edu/downloads/CRC1173_Preprint_2018-34.pdf) · [Michalski, §§4–5](https://www.jpier.org/ac_api/download.php?id=13030907) |
| Cheng et al. | Their earlier network supplies the learned current-to-permittivity candidate. Their CVPR model directly predicts permittivity from one transmitter and compares it with separate inverse methods. [Earlier method, §4](https://arxiv.org/html/2506.21349v1) · [CVPR paper, Fig. 5](https://openaccess.thecvf.com/content/CVPR2026/papers/Cheng_Electromagnetic_Inverse_Scattering_from_a_Single_Transmitter_CVPR_2026_paper.pdf) |
| Han, Zhong and Fei | Their multiview hybrid uses a U-Net to refine a linear-sampling shape estimate. The Born iterative method (BIM) then fits dielectric properties in the refined region. The three stages produce one reconstruction. [Authors’ paper, §§II–III](https://cemi-lab.github.io/papers/%5BJ53%5D.pdf) |

On 1 December 2026 we searched publicly indexed electromagnetic inverse-scattering and microwave-imaging papers and author manuscripts. Keywords included “single transmitter”, “single illumination”, “single incident wave”, “boundary element”, “level set”, “induced current”, “hybrid”, “ensemble”, “algorithm selection” and “data discrepancy”. In the sources checked, we found no paper that replays both an independently fitted boundary/material map and a supervised map to choose one for the same single illumination. Priority remains open.

## What the matched controls establish

On 24 sealed, simulated CYLINDER scenes, the two-candidate control kept clipped April, the input and the replay rule fixed. It replaced the boundary fit with BIM. A second control also offered clipped October. October was never selected, so both controls returned the same images. [Scores and pool choices](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/scores/summary.json)

Each entry gives the mean reduction in relative image contrast error (control minus finalist) and its 95% paired bootstrap interval.

| Control | Clean | Stored 5% noise |
|---|---:|---:|
| Clipped April alone | +0.091 [0.026, 0.156] | +0.082 [0.034, 0.134] |
| Boundary/material fit alone | +0.078 [0.004, 0.168] | +0.067 [0.004, 0.150] |
| April + BIM, with or without October | +0.181 [0.113, 0.253] | +0.173 [0.102, 0.248] |

The finalist selected the boundary fit on 18 scenes and April on six in each condition. The pairing reduced mean image error against either constituent alone and against both controls using the same replay rule on these piecewise-constant scenes. Mean charged time was 8.75 s clean and 8.67 s noisy, versus 0.84 s and 0.85 s for April + BIM. [Independent comparison](results.md) · [Method receipts](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/method_receipts.json)
