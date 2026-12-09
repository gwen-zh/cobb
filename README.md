# Can structure improve mutation rankings at unseen sites?

With **500 training labels per assay**, adding wild-type geometry to substitution features and ESM-2 improved mean test Spearman ρ from **0.321 to 0.403** for boosted trees. We evaluated four ProteinGym assays with five position-held-out splits each.

[Poster](final_project/results/symposium/COBB2035_Symposium_Poster_36x42.pdf) · [Results](#results) · [Data and splits](#data-and-splits) · [Poster Q&A](#poster-qa) · [Reproduce](#reproduce)

![Wild-type geometry raises mean test Spearman rho from 0.321 to 0.403 on held-out residue positions.](final_project/results/figures/readme/held_out_positions.png)

[Mean performance CSV](final_project/results/tables/mean_performance.csv) · [Full report](final_project/REPORT.md) · [Plotting script](final_project/src/plot_readme.py)

## Results

**Adding geometry helped all three regressors on average.** At 500 labels and held-out positions, each entry is the change in Spearman ρ from the same substitution + ESM-2 baseline. Higher ρ means the predicted order is closer to the observed order.

| Regressor | + Geometry | + SaProt |
| --- | ---: | ---: |
| Ridge | +0.101 | −0.009 |
| Boosted trees | +0.082 | −0.005 |
| MLP | +0.097 | +0.009 |

[Mean paired effects CSV](final_project/results/tables/mean_paired_effects.csv) · [Full model comparison](final_project/results/figures/fig01_performance.pdf)

**EstA gained the most. TrpC declined on average.** With the same boosted-tree settings, adding geometry helped EstA in five of five splits and TrpC in one of five.

![Mean gain after adding geometry at held-out positions. EstA +0.237, PHOT +0.100, HMBS +0.018, TrpC −0.025.](final_project/results/figures/readme/gains_by_assay.png)

[Per-split paired effects CSV](final_project/results/tables/paired_effects.csv) · [Individual-split figure](final_project/results/symposium/assets/analysis/paired_by_assay.pdf) · [Plotting script](final_project/src/plot_readme.py)

## Data and splits

We sampled **6,000 single substitutions** from ProteinGym v1.3, with **1,500 variants per assay**. We trained and evaluated a separate model for each assay.

| Protein | Experimental readout | Sites sampled |
| --- | --- | ---: |
| PHOT | Fluorescence | 118 |
| EstA | Thermostability | 167 |
| TrpC | Growth-based fitness | 80 |
| HMBS | Enzyme activity | 338 |

[Assay metadata](final_project/results/tables/assay_metadata.csv) · [Processed variants and structures](final_project/data/processed/) · [ProteinGym v1.3](https://zenodo.org/records/15293562)

**Holding out a site keeps all its substitutions in one partition.** In the EstA example below, 133 positions appear in both train and test with random variant splitting, compared with zero for the position split. Orange marks shared positions. Both runs use 500 training variants and 377 test variants.

![Training and test residue positions for EstA seed 17. Random variant splits share 133 sites. Position holdout shares zero.](final_project/results/figures/readme/split_overlap.png)

Across the four assays at 500 labels, the same GBT feature comparison gained **+0.109** in mean ρ with random splits and **+0.082** with position holdout. The protocols use different test sets. Position holdout provides evidence for new positions within the four studied proteins. Performance on an entirely new protein remains open.

[Split manifest](final_project/results/tables/splits.json) · [Full split figure](final_project/results/symposium/assets/methods/esta_split_occupancy.pdf) · [Split code](final_project/src/benchmark.py) · [Plotting script](final_project/src/plot_readme.py)

## Poster Q&A

<details>
<summary><strong>What did geometry and SaProt add?</strong></summary>

The baseline used amino-acid substitution descriptors and frozen ESM-2 embeddings. Geometry added DSSP relative solvent accessibility (RSA), three secondary-structure classes, and Cα contacts within 8 Å, excluding the two closest sequence positions on either side. SaProt added a frozen sequence–structure embedding using Foldseek 3Di tokens from the predicted wild-type structure. The embedding features capture the difference between mutant and wild-type sequences at the substituted site. PCA, scaling and model selection used training data within each budget.

At 500 labels, SaProt increased mean ρ by **0.020–0.048** across the regressors with random splits. Its gains ranged from **−0.009 to +0.009** on held-out positions. In a separate held-out Ridge comparison, the baseline plus structure-aware SaProt reached **0.278**, and the same baseline plus the sequence-only SaProt checkpoint reached **0.317**. The checkpoints differ in pretraining input, which limits what this control tells us about 3Di tokens alone.

[Full feature definitions](final_project/REPORT.md#feature-representations) · [Mean performance CSV](final_project/results/tables/mean_performance.csv) · [Embedding code](final_project/src/embed.py)

</details>

<details>
<summary><strong>Does geometry help with fewer labels?</strong></summary>

These are mean test Spearman ρ values for boosted trees on held-out positions. The same five splits per assay were used at each budget.

| Labels per assay | Baseline | + Geometry |
| ---: | ---: | ---: |
| 50 | 0.129 | 0.199 |
| 100 | 0.179 | 0.277 |
| 250 | 0.260 | 0.368 |
| 500 | 0.321 | 0.403 |

At 500 labels, boosted trees with **substitution descriptors + geometry** reached **0.390** on held-out positions and **0.537** under random splitting. That configuration uses the mutation descriptors and wild-type structural features.

[Mean performance CSV](final_project/results/tables/mean_performance.csv) · [Full learning curves](final_project/results/figures/fig02_learning_curves.pdf) · [Figure script](final_project/src/plot.py)

</details>

<details>
<summary><strong>What happened to individual EstA variants?</strong></summary>

In the first archived **boosted-tree** split (seed 17), geometry increased ρ from **0.188 to 0.328** on the same **377 variants across 42 held-out sites**. Each marker in the scatterplot is one variant. [Predicted vs. measured ranks](final_project/results/symposium/assets/analysis/esta_measured_vs_predicted.pdf) · [Split metrics](final_project/results/symposium/assets/analysis/data_check.json)

The two poster examples use **ridge regression**, 500 labels and the mean percentile across two held-out test appearances per variant. Both positions are buried in the predicted wild-type EstA structure. The cases were selected after evaluation. Arrows show the change from the baseline to the model with geometry.

| EstA variant | Predicted percentile | Observed percentile |
| --- | ---: | ---: |
| S158Q | 94 → 20 | 9 |
| G135M | 68 → 2 | 100 |

[Wild-type EstA and both model rankings](final_project/results/figures/fig05_structural_cases.pdf) · [Cases CSV](final_project/results/tables/cases.csv) · [Case selection code](final_project/src/summarize.py)

</details>

<details>
<summary><strong>Did buried sites benefit more?</strong></summary>

The answer depended on the cutoff used to define burial. The **same 15 Ridge splits** were regrouped at each RSA cutoff with 500 training labels. TrpC had too few exposed test positions for this comparison, leaving three assays.

![Ridge results cross as the RSA cutoff changes. At 0.20 exposed sites gain more. At 0.25 and 0.30 buried sites gain more.](final_project/results/symposium/assets/analysis/cutoff.png)

| RSA cutoff | Buried Δρ | Exposed Δρ |
| ---: | ---: | ---: |
| 0.20 | +0.044 | +0.066 |
| 0.25 | +0.064 | +0.050 |
| 0.30 | +0.085 | +0.022 |

[Cutoff values CSV](final_project/results/symposium/assets/analysis/cutoff_data.csv) · [Per-fold data](final_project/results/symposium/analysis/rsa_by_fold.csv) · [Analysis script](final_project/results/symposium/analysis/analyze_fold_sensitivity.py)

</details>

<details>
<summary><strong>How were results checked, and what can we conclude?</strong></summary>

Spearman ρ was computed within each test split. The headline gives every assay equal weight after averaging across its five splits. The archive contains **3,520 fitted models**, including 160 sequence-only SaProt controls, **40 split manifests**, and **1,331,616 test predictions**. Each test set contains 359–399 variants.

The comparisons are descriptive because repeated splits can overlap. The structural features come from one predicted wild-type conformation per protein. The benchmark evaluates ranking agreement for these four assays. How mutations change folding or activity, and how the results transfer to new proteins, remain open questions.

[Prediction audit](final_project/results/tables/audit.json) · [Per-fit metrics](final_project/results/tables/metrics.csv) · [Archived predictions (CSV.gz)](final_project/results/tables/predictions.csv.gz) · [Supplemental analyses and refit](final_project/results/symposium/)

</details>

## Reproduce

Rebuild the three README figures from the original result tables and split manifest with Python and Matplotlib. Run this from the repository root.

```bash
python final_project/src/plot_readme.py
```

[Full report](final_project/REPORT.md) · [Result tables](final_project/results/tables/) · [Detailed methods and rerun instructions](final_project/README.md) · [Source code](final_project/src/)

## Symposium materials and credits

[Exhibited poster PDF (36 × 42 in)](final_project/results/symposium/COBB2035_Symposium_Poster_36x42.pdf) · [Poster preview image](final_project/results/symposium/COBB2035_Final_Poster_preview.png) · [Five-page supplement](final_project/results/symposium/COBB2035_Conference_Supplement.pdf) · [Earlier course-report poster (48 × 36 in)](final_project/results/poster_48x36in.pdf)

Wenxin Zhang, Ziyi Huang, and Yu-Hsin Chen · COBB 2035 · Fall 2026.

Data and wild-type reference structures come from ProteinGym v1.3. The benchmark uses upstream ESM-2 and SaProt checkpoints. [Data provenance](final_project/data/provenance.json) · [ProteinGym license](final_project/data/PROTEINGYM_LICENSE.txt) · [ESM-2](https://github.com/facebookresearch/esm) · [SaProt](https://github.com/westlake-repl/SaProt) · [Assay and methods citations](final_project/REPORT.md#references)
