# Can wild-type structure improve mutation rankings at unseen residue positions?

With **500 training labels per assay**, adding local geometry to substitution features and ESM-2 raised mean test Spearman ρ from **0.321 to 0.403** for gradient-boosted trees. The benchmark held out entire residue positions within each protein and averaged over five splits in each of four ProteinGym assays.

[Poster](final_project/results/symposium/COBB2035_Symposium_Poster_36x42.pdf) · [Full report](final_project/REPORT.md) · [Result tables](final_project/results/tables/) · [Reproduce](#reproduce)

![Test Spearman rho at held-out positions increased from 0.321 for the baseline to 0.403 with local geometry](final_project/results/figures/readme/held_out_positions.png)

Spearman ρ measures agreement with the experimental ranking. Both models were evaluated on the same splits. [Mean performance table](final_project/results/tables/mean_performance.csv) · [Full comparison across models](final_project/results/figures/fig01_performance.pdf) · [Plotting script](final_project/src/plot_readme.py)

## Why hold out whole positions?

Each assay contributed **1,500 single substitutions**, for **6,000 variants** across four proteins. In the position-held-out split, all variants at a residue are assigned together to the training pool or the test set. A random variant split can put different substitutions at the same residue on both sides, where they share the same wild-type geometry.

![Training and test positions from one EstA split, with 133 shared positions under random variant splitting and zero when whole positions are held out](final_project/results/figures/readme/split_overlap.png)

For EstA in the split shown, random splitting shared **133** positions at the 500-label budget. Position holdout shared **zero**. Orange marks positions shared by training and testing. Across all four assays at that budget, adding local geometry to boosted trees gained **0.109** under random splitting and **0.082** on held-out positions. The two splits evaluate different test sets. The held-out result measures transfer to new positions within the same protein. [Split manifest](final_project/results/tables/splits.json) · [Mean performance](final_project/results/tables/mean_performance.csv) · [Full split figure](final_project/results/symposium/assets/methods/esta_split_occupancy.pdf) · [Split implementation](final_project/src/benchmark.py) · [Plotting script](final_project/src/plot_readme.py)

## How much did geometry help each assay?

![Mean change in test Spearman rho with geometry: EstA plus 0.237, PHOT plus 0.100, HMBS plus 0.018, TrpC minus 0.025](final_project/results/figures/readme/gains_by_assay.png)

With boosted trees and 500 labels per assay, geometry helped most for **EstA thermostability (+0.237 Δρ)**. For **TrpC growth-based fitness (−0.025 Δρ)**, the mean ranking got slightly worse. Each value is the mean of five paired position-held-out comparisons. [Per-split paired effects](final_project/results/tables/paired_effects.csv) · [Full figure with individual splits](final_project/results/symposium/assets/analysis/paired_by_assay.pdf) · [Plotting script](final_project/src/plot_readme.py)

### Two EstA variants from the print poster

In two examples selected after evaluation, adding local geometry moved **S158Q** closer to its measured thermostability rank (94th → 20th percentile, observed 9th). It moved **G135M** farther away (68th → 2nd, observed 100th). This comparison uses **ridge regression** with 500 labels and averages two held-out splits per variant. Both sites are buried in the predicted **wild-type** structure shown in the figure. [Case data](final_project/results/tables/cases.csv) · [Wild-type structure and rank figure](final_project/results/figures/fig05_structural_cases.pdf) · [Case selection and ranking code](final_project/src/summarize.py) · [Figure script](final_project/src/plot.py)

## Reproduce

From the repository root, rebuild the three README figures using the stored benchmark results. This command uses Python with Matplotlib and runs on a CPU.

```bash
python final_project/src/plot_readme.py
```

The script reads the mean and paired result tables and the original split manifest. For dependencies, feature extraction, model fitting, and the full regeneration workflow, see the [detailed project README](final_project/README.md). [All figure panels](final_project/results/figures/) · [Code](final_project/src/) · [Processed data](final_project/data/processed/)

## Symposium materials and credits

[Exhibited poster PDF (36 × 42 in)](final_project/results/symposium/COBB2035_Symposium_Poster_36x42.pdf) · [Preview image](final_project/results/symposium/COBB2035_Final_Poster_preview.png) · [Supplementary results](final_project/results/symposium/) · [Earlier course-report poster (48 × 36 in)](final_project/results/poster_48x36in.pdf) · [Report PDF](final_project/results/final_report.pdf)

Wenxin Zhang, Ziyi Huang, and Yu-Hsin Chen · COBB 2035 · Fall 2026.

Data and wild-type reference structures come from ProteinGym v1.3. The benchmark uses upstream ESM-2 and SaProt checkpoints. [ProteinGym data](https://zenodo.org/records/15293562) · [Data provenance](final_project/data/provenance.json) · [ProteinGym license](final_project/data/PROTEINGYM_LICENSE.txt) · [ESM-2](https://github.com/facebookresearch/esm) · [SaProt](https://github.com/westlake-repl/SaProt) · [Assay and methods citations](final_project/REPORT.md#references)
