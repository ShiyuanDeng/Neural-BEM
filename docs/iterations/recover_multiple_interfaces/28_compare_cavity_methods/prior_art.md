# Prior work on finding a cavity from one view

Written 1 December 2026 by `investigator-claude`. Part 1 of [activity 28](plan.md).
It adds to the memos of [activity 06](../06_reconstruct_single_view/prior_art.md) and [activity 12](../12_run_final_single_view_comparison/research_contribution.md).

## Answer

**No source found does what we do as a whole, but most of the parts are published.** Fitting two nested curves from one wave with boundary integrals is published. Fixing a void at air and alternating shape and material steps are published. What was not found is the decision step: choosing "cavity or solid" on receivers held out of the same illumination, checked against a filled copy of each object. A search that finds nothing is not proof that something is new.

## The four elements

- **E1.** A boundary-integral fit of two nested Fourier curves and the wall permittivity, from one view at one frequency.
- **E2.** The inner region held at the background value; the wall value refitted alone between curve stages.
- **E3.** "Cavity or solid" decided on receivers of the same illumination that were held out of the fit.
- **E4.** A filled copy of every ring as a control, to count false holes.

## Closest sources

| Source | Setup | What is fitted | E1 | E2 | E3 | E4 |
|---|---|---|---|---|---|---|
| Zhang and Zhang (2012), [arXiv:1211.5454](https://arxiv.org/abs/1211.5454) | Far field; one to four plane waves; one or four wavenumbers. The abstract speaks of multi-frequency data; the one-wave case is example 1 in section 5, figure 2(a), with exact data at one wavenumber | A penetrable interface and a buried impenetrable obstacle, two curves. Section 3 solves the integral equations by the Nyström method; section 4 uses Levenberg–Marquardt. The wall index is given | mostly | no | no | no |
| Yaman (2009), [PhD thesis, ITU](https://polen.itu.edu.tr/bitstream/11527/7628/1/10008.pdf) | One plane wave, one frequency, far field | A conductor inside a dielectric cylinder whose outer shape is known; shape and conductivity steps alternate | partly | partly | no | no |
| Mindrinos, Pallikarakis and Tsitsas (2025), [arXiv:2511.20681](https://arxiv.org/abs/2511.20681) | Mostly one incident wave, one frequency | The inner curve of a doubly connected cylinder, by a trained network; outer circle and materials given | partly | no | partly | no |
| Carpio, Iakunin and Stadler (2020), Inverse Problems 36, 105001, [arXiv:2003.09318](https://arxiv.org/abs/2003.09318) | One incident wave, one frequency | Fourier curves of one to three separate objects. For an unknown number of objects the abstract says they "devise a stochastic model selection framework"; section 8 computes "the evidence for model m" (equation 18) and finds "a clear maximum for m = 3" | partly | no | partly | no |
| Benedetti, Donelli and Massa (2007), [doi](https://doi.org/10.1109/TAP.2006.888399) | Four plane waves, one frequency | One to three cracks in a known host, fixed as air; one run per count, lowest cost wins | no | partly | partly | partly |
| Zacharopoulos et al. (2006), [doi](https://doi.org/10.1088/0266-5611/22/5/001) | Optical tomography, many sources | An inclusion's surface and its values, by boundary elements; shape steps and material steps alternate | partly | yes, other physics | no | no |
| Carpio et al. (2019), [arXiv:1903.12202](https://arxiv.org/abs/1903.12202) | One incident wave, one frequency | Components and holes created by topological derivatives, refined by Gauss–Newton; materials given | partly | no | no | no |
| Cheng et al. (2026), SingleTX-EISP, [arXiv:2506.21349](https://arxiv.org/abs/2506.21349) | One transmitter, one frequency | A permittivity image, by a trained network | no | no | no | no |

## What is new here and what is not

| Element | Verdict | Closest source and the difference |
|---|---|---|
| E1, nested curve fit from one wave | **Published; ours is a variation** | Zhang and Zhang fit two nested curves with one wave in their example 1 (figure 2(a)); their main results use several waves and four wavenumbers. Their inner body is impenetrable and their wall index is given. Ours has an air core and fits the wall value |
| E2, air core and alternating steps | **Published in parts** | Benedetti et al. fix voids as air; Zacharopoulos et al. alternate shape and material steps. A report that the joint fit gets trapped was not found; [activity 24](../24_fit_curves_with_known_materials/results.md) measured it |
| E3, held-out receivers decide the topology | **Not found** | Carpio, Iakunin and Stadler choose the number of objects by a model selection step that computes each model's evidence (their section 8), and Benedetti et al. by lowest cost. Sun, Kooij and Yarovoy hold receivers out to choose a stopping point. None holds receivers out to choose between a solid and a hollow object |
| E4, filled-copy control | **Standard elsewhere, not found for holes** | Breast microwave sensing uses tumour-free phantoms as controls (Reimer and Pistorius, 2023). No filled copy was found in inverse scattering |
| All four together | **Not found** | |

## What weakens a claim

- **One wave is known to be weak.** Zhang and Zhang write that "using more incident plane waves yields a better reconstruction result", and rely on four wavenumbers for their good results.
- **The problem may not have one answer.** Mindrinos et al. show two inner shapes with nearly the same far field and call unique solvability an open problem.
- **Wall value and thickness trade off.** Zacharopoulos et al. recover only the product of contrast and volume reliably.
- **A learned model already shows holes from one transmitter.** Any claim must rest on being free of training data and on the count of false holes, not on seeing holes at all.
- **Boundary fits may be less robust than pixel fits.** Borges, Rachh and Greengard (2022) report that for their problems; a reviewer may ask for that baseline.

## How this was read

A search agent of this session read the sources in full text on 1 December 2026, from open copies, and reported sections and quotations. I checked three of them against the papers myself: Zhang and Zhang (abstract, section 1, example 1), Carpio, Iakunin and Stadler (sections 1 and 8), and the 2023 precursor of Mindrinos et al. Their claims above hold. Carpio et al. (2019) I read for [activity 25](../25_design_a_topology_change/proposal.md).

Not read: the journal version of Yaman's work, the Kress–Rundell shape-and-impedance papers, Altundag and Kress (2012), and the "shape and contrast" level-set work of Lesselier's group. IEEE and *Inverse Problems* papers were reached mostly through preprints. Core–shell particle sizing in optics was not searched.
