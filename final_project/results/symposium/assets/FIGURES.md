# Figure sources and reproduction

These figures accompany *Ranking mutations at unseen residue positions with sequence embeddings and wild-type structure* by Yu-Hsin Chen, Ziyi Huang and Wenxin Zhang.

Use the course project's [archived revision](https://github.com/gwen-zh/cobb/tree/094f1bf68b352658091015307b356cc96f9ce593/final_project). Set PROJECT to its final_project directory and run the following commands from this figure folder. The plotting scripts require Python, NumPy, SciPy, pandas, Matplotlib and Pillow. The coordinate renders additionally require the open-source PyMOL Python package (pymol2).

```sh
python chem/render_structure.py "$PROJECT/data/processed/ESTA_BACSU_Nutschel_2020"
python chem/render_targets.py "$PROJECT/data/processed"
python methods/plot_methods.py --project "$PROJECT"
python analysis/plot_results.py --project "$PROJECT"
python analysis/plot_cutoff.py "$PROJECT"
python math/render_equations.py
```

| Figure | Inputs and interpretation |
| --- | --- |
| Wild-type EstA and detail views | Chain A of the deposited AlphaFold2 reference model. The fold shows residues 32–205. The dotted lines in the local views report O–O separations to Ser172. These model coordinates support a geometric measurement. The project does not contain experimental mutant conformations. See chem/structure_sources.json. |
| Introductory cases | The two cases were selected after evaluation. Percentiles are the means of two test appearances per variant for Ridge, 500 training labels. Exact values are in results/tables/cases.csv within the project. |
| Target ribbons | Wild-type references for PHOT, EstA, TrpC and HMBS. Each covers its sampled sequence span and is scaled independently. See chem/target_sources.json for chain and residue boundaries. |
| Contact map and split diagram | 212 EstA Cα positions, 638 unique contacts. The map uses <8 Å and excludes residues within two sequence positions. The split diagram reconstructs seed 17 directly from splits.json. See methods/method_data.json. |
| Learning curves and assay gains | metrics.csv, five seeds and four assays. Models are compared within the same assay, seed, training budget and partition. Error bars on the learning curves are the SD of five seed-level means. |
| Matched EstA scatterplots | 377 deposited predictions per configuration on the same 42 held-out sites. First prespecified seed, 500 labels, gradient-boosted trees. Percentiles and correlations were recalculated from individual predictions. See analysis/data_check.json. |
| RSA sensitivity | Archived Ridge predictions were reclassified at RSA cutoffs of 0.20, 0.25 and 0.30. All three comparisons use the same 15 assay-by-seed folds. The structural feature used for training was continuous RSA. See analysis/cutoff_data.csv. |
| Mathematical notation | STIX math typography, typeset from the implemented definitions of embedding difference and nonlocal Cα neighbor count. |

The print poster cites ProteinGym v1.3 and the individual method papers. Institutional mark artwork is available from [Carnegie Mellon University](https://brand.cmu.edu/visual-identity/carnegie-mellon-trademarks/university-logo). The reported main benchmark uses the archived model predictions.
