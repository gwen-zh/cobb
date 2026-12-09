# Can wild-type structure improve mutation rankings at unseen sites?

We held out entire residue positions in four ProteinGym assays. With **500 measured variants per assay** for training, adding local geometry to substitution features and ESM-2 raised mean test Spearman ρ from **0.321 to 0.403** for gradient-boosted trees (GBT). EstA thermostability showed the largest gain. TrpC growth fitness declined slightly.

[Exhibited poster (PDF)](final_project/results/symposium/COBB2035_Symposium_Poster_36x42.pdf) · [Full report](final_project/REPORT.md) · [EstA cases](#two-esta-mutations) · [Data and splits](#data-and-splits) · [Poster Q&A](#poster-qa) · [Reproduce](#reproduce)

## Results

### A. How much did structure add?

<img src="final_project/results/figures/readme/held_out_positions.png" width="510" alt="Held-out positions, GBT. Geometry improves mean rank correlation at all four training budgets. SaProt alone stays close to zero change.">

This enlarged view of poster A’s held-out GBT panel shows the change in rank correlation from the same sequence baseline. Each point averages four assays over five splits each. Shading shows one standard deviation across the five split means for geometry and SaProt. Higher ρ means closer agreement with the experimental ranking.

| At 500 labels | Baseline ρ | + Geometry ρ | + SaProt ρ |
| --- | ---: | ---: | ---: |
| Ridge | 0.287 | **0.387** | 0.278 |
| GBT | 0.321 | **0.403** | 0.315 |
| MLP | 0.264 | **0.361** | 0.273 |

[Full poster A figure](final_project/results/figures/fig02_learning_curves.pdf) · [Absolute scores](final_project/results/tables/mean_performance.csv) · [Paired changes and SD](final_project/results/tables/mean_paired_effects.csv) · [Plot code](final_project/src/plot.py)

### B. Which assays drove the average?

<img src="final_project/results/figures/readme/gains_by_assay.png" width="510" alt="Five paired splits per assay. All five gains are positive for EstA and PHOT. Four of five are negative for TrpC.">

Each circle pairs two GBT fits on exactly the same training and test variants. The diamond is the five-split mean. **All five EstA splits improved. Only one TrpC split did.**

| Assay | Baseline ρ | + Geometry ρ | Mean Δρ |
| --- | ---: | ---: | ---: |
| EstA | 0.166 | 0.402 | **+0.237** |
| PHOT | 0.379 | 0.479 | +0.100 |
| HMBS | 0.340 | 0.358 | +0.018 |
| TrpC | 0.397 | 0.373 | **−0.025** |

Deltas use the unrounded paired scores. [All 20 plotted pairs (CSV)](final_project/results/symposium/figure_data/gbt_500_held_out_splits.csv) · [Full poster B figure](final_project/results/symposium/assets/analysis/paired_by_assay.pdf) · [All paired effects](final_project/results/tables/paired_effects.csv) · [Poster plot code](final_project/results/symposium/assets/analysis/plot_results.py) · [Phone panel code](final_project/src/plot_readme.py)

### C. Did buried sites benefit more?

<img src="final_project/results/figures/fig03_environments.png" width="720" alt="Poster C at RSA 0.20. Across all three regressors, the mean gain from adding geometry is larger for exposed sites.">

At the poster’s relative solvent accessibility (RSA) cutoff of **0.20**, exposed sites gained more from geometry for each regressor. Moving the boundary changed the answer. With Ridge, buried sites gained more at **0.30**. The same 15 assay–split pairs were scored each time. TrpC had too few exposed test sites for this comparison.

| RSA cutoff · Ridge | Buried Δρ | Exposed Δρ |
| --- | ---: | ---: |
| 0.20 | +0.044 | **+0.066** |
| 0.25 | **+0.064** | +0.050 |
| 0.30 | **+0.085** | +0.022 |

<details>
<summary>Read the six geometry gains plotted at RSA 0.20</summary>

| Geometry gain | Buried Δρ | Exposed Δρ |
| --- | ---: | ---: |
| Ridge | +0.044 | +0.066 |
| GBT | +0.010 | +0.036 |
| MLP | +0.057 | +0.070 |

</details>

[Full poster C figure](final_project/results/figures/fig03_environments.pdf) · [Matched splits](final_project/results/tables/matched_environment_effects.csv) · [Ridge cutoff data](final_project/results/symposium/assets/analysis/cutoff_data.csv) · [Cutoff analysis](final_project/results/symposium/analysis/analyze_fold_sensitivity.py)

## Two EstA mutations

<img src="final_project/results/figures/readme/esta_wild_type.png" width="650" alt="From the exhibited poster. The predicted wild-type EstA fold with Ser158 and Gly135 marked, followed by close-ups of each site near Ser172.">

Both positions are buried in the predicted **wild-type** structure. In the poster’s **ridge regression** examples, geometry moved S158Q closer to its observed thermostability rank and moved G135M farther away. The dashed lines mark distances between oxygen atoms in the wild-type model.

| Variant | Predicted percentile, baseline → geometry | Observed percentile |
| --- | ---: | ---: |
| S158Q | 94 → 20 | 9 |
| G135M | 68 → 2 | 100 |

We selected these two cases after evaluation. Each percentile averages two held-out test appearances with 500 training labels. [Case data](final_project/results/tables/cases.csv) · [Measured EstA scores](final_project/data/processed/ESTA_BACSU_Nutschel_2020/variants.csv) · [Wild-type coordinates](final_project/data/processed/ESTA_BACSU_Nutschel_2020/reference.pdb) · [Case selection](final_project/src/summarize.py)

<details>
<summary>Supplement · See all 377 EstA observations from one GBT split</summary>

![Measured versus predicted EstA thermostability ranks, with and without geometry on the same 377 variants.](final_project/results/symposium/assets/analysis/esta_measured_vs_predicted.png)

For seed 17, both models ranked the same **377 variants at 42 held-out sites**. Spearman ρ went from **0.188 to 0.328**. Each point is one variant. Red diamonds mark median predicted ranks within measured quintiles.

[377 measured scores and both predictions (CSV)](final_project/results/symposium/figure_data/esta_seed17_predictions.csv) · [Vector figure](final_project/results/symposium/assets/analysis/esta_measured_vs_predicted.pdf) · [Scatterplot code](final_project/results/symposium/assets/analysis/plot_results.py)

</details>

## Data and splits

We sampled **1,500 single substitutions per protein** from ProteinGym v1.3 (6,000 total). Each assay has its own measurement scale and its own fitted models. The assay links below open the individual variants, measured scores and wild-type site features.

| Variant data | Experimental readout | Sites sampled |
| --- | --- | ---: |
| [PHOT](final_project/data/processed/PHOT_CHLRE_Chen_2023/variants.csv) | Fluorescence | 118 |
| [EstA](final_project/data/processed/ESTA_BACSU_Nutschel_2020/variants.csv) | Thermostability | 167 |
| [TrpC](final_project/data/processed/TRPC_THEMA_Chan_2017/variants.csv) | Growth fitness | 80 |
| [HMBS](final_project/data/processed/HEM3_HUMAN_Loggerenberg_2023/variants.csv) | Enzyme activity | 338 |

<img src="final_project/results/figures/readme/split_overlap.png" width="510" alt="EstA seed 17. The random split shares 133 positions between training and test. Holding out positions shares zero.">

**Why the split matters.** On EstA (seed 17), both protocols used 500 training variants and 377 test variants. Random splitting put substitutions at **133 of the same sites** in both sets. Holding out whole positions reduced that overlap to **zero**. Across the four assays, the GBT geometry gain was +0.109 with random splitting and +0.082 with position holdout. The latter tests new positions within the same proteins. Transfer to a new protein remains untested.

[Assay metadata](final_project/results/tables/assay_metadata.csv) · [Splits and variant IDs](final_project/results/tables/splits.json) · [Split code](final_project/src/benchmark.py) · [Split figure code](final_project/results/symposium/assets/methods/plot_methods.py)

## Poster Q&A

<details>
<summary>What information went into the baseline, geometry and SaProt?</summary>

The baseline combines amino-acid substitution descriptors with frozen ESM-2 embeddings. Geometry adds relative solvent accessibility, secondary structure and the number of Cα neighbors within 8 Å (more than two positions apart in sequence). SaProt uses sequence and Foldseek 3Di tokens from the wild-type structure. Embedding features use the mutant–wild-type difference at the substituted site. Scaling, PCA and model selection use training data within each budget.

In a held-out Ridge control at 500 labels, adding structure-aware SaProt gave ρ = 0.278. Adding the sequence-only SaProt checkpoint gave 0.317. The checkpoints also differ in pretraining input.

[Features in the report](final_project/REPORT.md#feature-representations) · [Embedding code](final_project/src/embed.py) · [Control scores](final_project/results/tables/mean_performance.csv)

</details>

<details>
<summary>What if we have only 50 measurements per assay?</summary>

| Training labels | GBT baseline ρ | + Geometry ρ |
| ---: | ---: | ---: |
| 50 | 0.129 | 0.199 |
| 100 | 0.179 | 0.277 |
| 250 | 0.260 | 0.368 |
| 500 | 0.321 | 0.403 |

These are held-out-position scores averaged over the four assays. With the sequence embedding omitted at 500 labels, substitution descriptors plus geometry reached **0.390**.

[Mean performance](final_project/results/tables/mean_performance.csv) · [Descriptor-only refit](final_project/results/symposium/assets/analysis/refit_descriptors.csv)

</details>

<details>
<summary>How many predictions were checked?</summary>

The archive contains **3,520 fits**, including 160 sequence-only SaProt control fits, **40 split manifests** and **1,331,616 test predictions**. Test sets contain 359–399 variants. Results use within-split correlations and equal assay weights. The same variants can reappear across seeds, so the five splits describe variation across partitions.

[Prediction audit](final_project/results/tables/audit.json) · [Per-fit metrics](final_project/results/tables/metrics.csv) · [All predictions (CSV.gz)](final_project/results/tables/predictions.csv.gz)

</details>

## Reproduce

From the repository root, regenerate the phone-sized figure panels and both figure-data CSVs using the archived results.

```bash
python final_project/src/plot_readme.py
```

[README figure and data export](final_project/src/plot_readme.py) · [Environment and full benchmark instructions](final_project/README.md) · [Symposium figure sources](final_project/results/symposium/assets/FIGURES.md) · [All result tables](final_project/results/tables/)

**Wenxin Zhang, Ziyi Huang and Yu-Hsin Chen** · Carnegie Mellon University · COBB 2035 Symposium

[Exhibited 36 × 42 in poster](final_project/results/symposium/COBB2035_Symposium_Poster_36x42.pdf) · [Print preview](final_project/results/symposium/COBB2035_Final_Poster_preview.png) · [Conference supplement](final_project/results/symposium/COBB2035_Conference_Supplement.pdf) · [Earlier 48 × 36 in course poster](final_project/results/poster_48x36in.pdf)

Data and reference structures from [ProteinGym v1.3](https://zenodo.org/records/15293562). [Data provenance](final_project/data/provenance.json) · [Data license](final_project/data/PROTEINGYM_LICENSE.txt) · [ESM-2](https://github.com/facebookresearch/esm) · [SaProt](https://github.com/westlake-repl/SaProt) · [Assay and method citations](final_project/REPORT.md#references)
