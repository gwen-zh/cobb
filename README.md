# Ranking mutation effects at unseen residue positions

Can a protein’s wild-type structure help rank mutations at sites with no training measurements? Across four ProteinGym assays, adding local geometry to a sequence baseline raised mean test Spearman ρ from **0.321 to 0.403** for gradient-boosted trees trained on 500 variants per assay. The largest gain was in EstA thermostability. TrpC growth fitness declined slightly.

[Symposium poster (PDF)](final_project/results/symposium/COBB2035_Symposium_Poster_36x42.pdf) · [Full report](final_project/REPORT.md) · [Result tables](final_project/results/tables/)

<img src="final_project/results/figures/readme/poster_a_gbt_position.png" width="510" alt="Poster A, gradient-boosted trees. Local geometry improves mean test rank correlation at all four training budgets.">

**Poster A.** Each curve shows the change in rank correlation from adding geometry, SaProt, or both to the baseline at held-out sites. Shading spans one standard deviation across five splits after averaging the four assays. [Plotted values](final_project/results/tables/mean_paired_effects.csv) · [Full figure](final_project/results/figures/fig02_learning_curves.pdf) · [Plot code](final_project/src/plot.py)

[Data](#data) · [Methods](#methods) · [Models](#models) · [Results](#results) · [Reproduce](#reproduce)

## Data

We sampled **1,500 single amino-acid substitutions per assay** from ProteinGym v1.3, for 6,000 measured variants. Each assay link opens the variant-level measurements and wild-type site features.

| Assay and readout | Sites sampled |
| --- | ---: |
| [PHOT](final_project/data/processed/PHOT_CHLRE_Chen_2023/variants.csv) · fluorescence | 118 |
| [EstA](final_project/data/processed/ESTA_BACSU_Nutschel_2020/variants.csv) · thermostability | 167 |
| [TrpC](final_project/data/processed/TRPC_THEMA_Chan_2017/variants.csv) · growth fitness | 80 |
| [HMBS](final_project/data/processed/HEM3_HUMAN_Loggerenberg_2023/variants.csv) · enzyme activity | 338 |

[Assay metadata](final_project/results/tables/assay_metadata.csv) · [Reference structures](final_project/data/processed/) · [Data provenance](final_project/data/provenance.json)

## Methods

**Hold out whole positions.** All substitutions at a residue position go into the same partition. In one EstA split, random sampling shared **133 positions** between training and test. Position holdout shared **zero**, with the same sample sizes of 500 training and 377 test variants.

<img src="final_project/results/figures/readme/poster_esta_split.png" width="510" alt="EstA seed 17. Training and test sets share 133 residue positions under random splitting and zero under position holdout.">

**Score ranking agreement.** We compared models on the same test variants at training budgets of 50, 100, 250 and 500 labels per assay. We calculated Spearman ρ within each test split and gave each assay equal weight. At 500 labels, the mean GBT gain from geometry was **+0.109** with random splitting and **+0.082** with position holdout. The latter tests transfer to new sites within the four studied proteins.

[Split assignments](final_project/results/tables/splits.json) · [Split figure code](final_project/results/symposium/assets/methods/plot_methods.py) · [Paired gains](final_project/results/tables/mean_paired_effects.csv)

## Models

We fit **ridge regression**, **gradient-boosted trees (GBT)** and a **multilayer perceptron (MLP)** separately for each assay. On identical splits, each model started with substitution descriptors and the change in the frozen ESM-2 embedding at the mutated site. We added the following features individually and together.

- **Local geometry.** Wild-type solvent accessibility, secondary structure and the count of Cα neighbors within 8 Å, excluding positions within two residues along the sequence.
- **SaProt.** The mutant–wild-type difference in the frozen SaProt embedding at the site. Both sequences use the same wild-type Foldseek 3Di tokens.

Scaling, embedding reduction and model selection used training data within each label budget. [Feature definitions](final_project/REPORT.md#feature-representations) · [Embedding code](final_project/src/embed.py) · [Model fitting](final_project/src/benchmark.py)

## Results

### Model performance at held-out sites

At 500 labels, geometry improved the mean ranking for all three regressors. Adding SaProt alone changed mean ρ by −0.009 to +0.009.

| Model | Baseline → geometry | + SaProt |
| --- | ---: | ---: |
| Ridge | 0.287 → **0.387** | 0.278 |
| GBT | 0.321 → **0.403** | 0.315 |
| MLP | 0.264 → **0.361** | 0.273 |

[Mean scores for every model and budget](final_project/results/tables/mean_performance.csv)

### Assay differences

<img src="final_project/results/figures/readme/poster_b_paired_splits.png" width="510" alt="Poster B. Twenty paired GBT splits. Geometry improved all five EstA splits and one of five TrpC splits.">

**Poster B.** Each circle compares GBT fits with and without geometry on the same split at 500 labels. Diamonds mark five-split means. EstA improved in all five splits. TrpC improved in one.

| Assay | Baseline → geometry | Mean Δρ |
| --- | ---: | ---: |
| EstA | 0.166 → 0.402 | **+0.237** |
| PHOT | 0.379 → 0.479 | +0.100 |
| HMBS | 0.340 → 0.358 | +0.018 |
| TrpC | 0.397 → 0.373 | **−0.025** |

Δρ uses the unrounded scores. [20 plotted pairs (CSV)](final_project/results/symposium/figure_data/gbt_500_held_out_splits.csv) · [All paired effects](final_project/results/tables/paired_effects.csv) · [Plot code](final_project/src/plot_readme.py)

### Buried and exposed sites

<img src="final_project/results/figures/fig03_environments.png" width="720" alt="Poster C. At an RSA cutoff of 0.20, adding geometry gave a larger mean gain for exposed sites in all three models.">

**Poster C.** Exposed sites gained more from geometry in all three models at a relative solvent accessibility (RSA) cutoff of 0.20. Changing only the cutoff reversed the ordering for ridge regression. This comparison uses the same 15 splits across three assays. TrpC had too few exposed test sites to include.

| RSA cutoff · Ridge | Buried Δρ | Exposed Δρ |
| --- | ---: | ---: |
| 0.20 | +0.044 | **+0.066** |
| 0.25 | **+0.064** | +0.050 |
| 0.30 | **+0.085** | +0.022 |

[Panel C data](final_project/results/tables/matched_environment_effects.csv) · [Plot code](final_project/src/plot.py) · [Cutoff data](final_project/results/symposium/assets/analysis/cutoff_data.csv) · [Cutoff analysis](final_project/results/symposium/analysis/analyze_fold_sensitivity.py)

### Two EstA mutations

<img src="final_project/results/figures/readme/esta_wild_type.png" width="650" alt="Wild-type EstA and close-ups of Ser158 and Gly135, taken from the exhibited poster.">

Both sites are buried in the predicted wild-type structure. Adding geometry moved the ridge prediction for **S158Q** closer to its measured thermostability rank and **G135M** farther away. These two cases were selected after evaluation. Each percentile averages two held-out test appearances at 500 labels.

| Variant | Predicted percentile, baseline → geometry | Observed percentile |
| --- | ---: | ---: |
| S158Q | 94 → 20 | 9 |
| G135M | 68 → 2 | 100 |

[Case data](final_project/results/tables/cases.csv) · [Wild-type coordinates](final_project/data/processed/ESTA_BACSU_Nutschel_2020/reference.pdb) · [Case selection](final_project/src/summarize.py)

The supplement shows all **377 EstA variants at 42 held-out sites** from one GBT split (seed 17). On those same variants, geometry raised ρ from 0.188 to 0.328. [Measured scores and both predictions (CSV)](final_project/results/symposium/figure_data/esta_seed17_predictions.csv) · [Predicted vs. measured ranks](final_project/results/symposium/assets/analysis/esta_measured_vs_predicted.pdf)

## Reproduce

From the repository root, rebuild the README figures and the two figure-data CSVs from the archived results.

```bash
python final_project/src/plot_readme.py
```

[Environment and full benchmark](final_project/README.md) · [Symposium figure sources](final_project/results/symposium/assets/FIGURES.md) · [All test predictions (CSV.gz)](final_project/results/tables/predictions.csv.gz) · [Prediction audit](final_project/results/tables/audit.json)

**Wenxin Zhang, Ziyi Huang and Yu-Hsin Chen** · Carnegie Mellon University · COBB 2035 Symposium

Data and reference structures from [ProteinGym v1.3](https://zenodo.org/records/15293562). Encoders from [ESM-2](https://github.com/facebookresearch/esm) and [SaProt](https://github.com/westlake-repl/SaProt). [Data license](final_project/data/PROTEINGYM_LICENSE.txt) · [Assay and method citations](final_project/REPORT.md#references)
