# What SingleTX measures and which cases have multiple interfaces

**The remembered digit rings and separated circular targets are synthetic.** SingleTX-EISP also includes real Institut Fresnel measurements of a dielectric core inside foam. A different Fresnel measurement provides two dielectric cylinders with a known air gap. [SingleTX paper, Appendix C.1](https://arxiv.org/html/2506.21349v6#A3.SS1) · [Fresnel 2005, Fig. 5](https://doi.org/10.1088/0266-5611/21/6/S09) · [Fresnel 2001, Fig. 6](https://www.fresnel.fr/perso/belkebir/Articles/Ip01Introduction_Belkebir.pdf)

## Synthetic fields and ground truth

Yizhe Cheng, Chunxun Tian, Haoru Wang, Wentao Zhu, Xiaoxuan Ma and Yizhou Wang released SingleTX-EISP. The 2D MNIST and CYLINDER tests each have 1,200 scenes. Their simulated acquisition uses 0.4 GHz, a 2 m square, 16 line-source positions and 32 receiver positions on a 3 m radius circle. The single-view setting selects the source at (3 m, 0). [Paper, Appendix C.1](https://arxiv.org/html/2506.21349v6#A3.SS1) · [Authors’ code and downloads](https://github.com/gomenei/SingleTX-EISP) · [Repository reference check](../../../../2D-MOM-ESI/tests/test_singletx_reference.py)

The MNIST ground-truth column shows a hollow **0** in Fig. 12 and looped **6** and **9** examples in Fig. 14. Digit intensity sets relative permittivity, so an exact pixel boundary requires a stated threshold. These figures identify example shapes without assigning them archive indices. [Paper, Figs. 12 and 14](https://arxiv.org/pdf/2506.21349#page=15)

I checked the retained CYLINDER pickle against its recorded SHA-256 and read all 1,200 `epsilon_gt` arrays. Each stores a 64 × 64 map of dimensionless relative permittivity over coordinates from −1 to 1 m. Each clean scattered field contains 32 × 16 complex values in receiver-by-source order. The label gives pixel geometry. The paper describes a 224 × 224 simulation mesh. [Retained archive](https://drive.google.com/file/d/1Lqp7uqJ5Dix-6tAFecIHwV0d7dVHeIem/view) · [Local checksum and member path](/home/drdeng/Gau-Gal/data/singletx/cylinder/provenance.json) · [Paper, Appendix C.1](https://arxiv.org/html/2506.21349v6#A3.SS1)

| CYLINDER case, zero-based | What the stored labels show |
| --- | --- |
| 2 and 3 | Two and three separated objects, respectively. Each object has its own constant permittivity. |
| 81 | A 136-pixel core at 1.42799 enclosed by material at 1.33627, plus a separate object at 1.32672. The core is filled. |
| 353, 543, 1008 | Each has just one enclosed background pixel. These are the only enclosed background areas in this archive under the rule below. |
| 8 | One solid 93-pixel object at 1.40425. The four extra frequencies in the earlier local study were generated from its pixels. [Historical report](/home/drdeng/Neural_SDF_BEM_AD/results/validation/cleaned_interfaces/GGB-002/README.md) |

For the table, adjacent object pixels share an edge and have permittivity different from 1. Background pixels can also connect diagonally. This gives 569 scenes with multiple components. Checking each material value separately finds filled cores in cases 81, 448, 542, 864 and 887. [Inspected pickle](/home/drdeng/Gau-Gal/data/singletx/cylinder/cylinder_test.pkl)

## Measured fields and ground truth

Jean-Michel Geffrin, Pierre Sabouroux and Christelle Eyraud measured the 2005 targets with a fixed transmitter, a rotating target and a moving receiver. Each view has 241 receiver angles, 60° through 300°, at a radius of 1.67 m. The original dielectric files contain nine frequencies, 2–10 GHz. Cheng et al. used 5 GHz. The seven raw columns give two antenna indices, frequency in GHz, then complex total and incident fields. Subtraction yields the scattered field. [Measurement paper, Table 1 and §4](https://doi.org/10.1088/0266-5611/21/6/S09) · [SingleTX selection](https://arxiv.org/html/2506.21349v6#A3.SS1)

| Lab target | What the physical geometry can test | Recorded TM data |
| --- | --- | --- |
| FoamDielInt | A 31 mm diameter plastic rod embedded 5 mm off-centre in 80 mm diameter foam. Both interfaces transmit. | [8 views × 241 receivers × 9 frequencies](/home/drdeng/neural_bem_external/CC-CSI/FresnelData/The_second_opus/FoamDielIntTM.txt) |
| FoamDielExt and FoamTwinDiel | The exterior rod touches the foam at nominal dimensions. Twin adds the embedded rod. These cases require handling contact. | [Ext, 8 views](/home/drdeng/neural_bem_external/CC-CSI/FresnelData/The_second_opus/FoamDielExtTM.txt) · [Twin, 18 views](/home/drdeng/neural_bem_external/CC-CSI/FresnelData/The_second_opus/FoamTwinDielTM.txt) |
| 2001 twodielTM_8f | Two filled rods of radius 15 mm, centres 90 mm apart, giving a **60 mm air gap**. This is a separate Fresnel release. | [36 views × 49 receivers × 8 frequencies, 1–8 GHz](/home/drdeng/neural_bem_external/CC-CSI/FresnelData/The_first_opus/twodielTM_8f.txt) |

The lab reference is the fixture geometry and independently measured material values. The 2005 foam and plastic have relative permittivities of 1.45 ± 0.15 and 3.0 ± 0.3. The 2001 rods are 3.0 ± 0.3. A measured cavity-recovery claim would still need a known enclosed air core. The digit loops supply synthetic evidence for that geometry. [2005 measurements, §3.2 and Fig. 5](https://doi.org/10.1088/0266-5611/21/6/S09) · [2001 measurements, §4.2 and Fig. 6](https://www.fresnel.fr/perso/belkebir/Articles/Ip01Introduction_Belkebir.pdf)
