# Ranking mutations at unseen residue positions with sequence embeddings and wild-type structure

Yu-Hsin Chen, Ziyi Huang, and Wenxin Zhang · COBB 2035 · Fall 2026

[Print poster, 36 × 42 inches](COBB2035_Symposium_Poster_36x42.pdf) · [Editable PowerPoint](COBB2035_Symposium_Poster_editable.pptx) · [Preview](COBB2035_Symposium_Poster_preview.png) · [Supplementary analysis](COBB2035_Conference_Supplement.pdf)

## Analyses included with the poster

| Analysis | Finding | Files |
| --- | --- | --- |
| EstA structure | 638 unique Cα contacts in the wild-type model. Ser158 has 12 nonlocal neighbors within 8 Å and Gly135 has 14. | [Coordinate rendering and structural measurements](assets/chem/) · [Contact map and split counts](assets/methods/method_data.json) |
| Matched prediction ranks | The first prespecified EstA split contains 377 test variants at 42 held-out sites. For boosted trees at 500 training labels, Spearman ρ rose from 0.188 to 0.328 when adding structural descriptors. | [Numeric results](assets/analysis/data_check.json) · [Recalculate the learning curves, assay effects and ranks](assets/analysis/plot_results.py) |
| Solvent-accessibility cutoff | With Ridge, the mean buried/exposed gains were 0.044/0.066 at 0.20 and 0.085/0.022 at 0.30. Both use the same 15 assay-by-split folds. Model inputs stayed fixed while test variants were regrouped. | [Ridge cutoff means](assets/analysis/cutoff_data.csv) · [All regressors by fold](analysis/rsa_by_fold.csv) · [Assay and cutoff summaries](analysis/supplement_data.json) |
| Descriptor-only control refit | Refit 40 gradient-boosted-tree models on the original position splits with 500 labels. Across 20 splits, the descriptors-plus-structure mean ρ was 0.3905 in the refit and 0.3903 in the archived results. The largest single-fold absolute difference across both configurations was 0.1155. | [Per-fit results and archived comparison](assets/analysis/refit_descriptors.csv) · [Refit script](assets/analysis/refit_descriptors.py) |

The main poster plots use the team's archived predictions. The descriptor-only refit is a separate cross-environment check. The original data, splits and trained-model outputs are linked in the [project README](../../README.md).

## Reproduction

The [figure guide](assets/FIGURES.md) lists data provenance, dependencies and commands for each panel. The commands below start in the repository root.

```sh
python final_project/results/symposium/analysis/analyze_fold_sensitivity.py
python final_project/results/symposium/assets/analysis/refit_descriptors.py --project final_project
```

The [poster layout script](build_poster.py) rebuilds the PDF and editable slide from the included assets. It uses Python with ReportLab, pypdf, python-pptx, Pillow and lxml, and the macOS Avenir Next and Helvetica Neue fonts used for the print original. Run `python final_project/results/symposium/build_poster.py` to export into this directory. The [official CMU logo](https://brand.cmu.edu/visual-identity/carnegie-mellon-trademarks/university-logo) appears in the header.
