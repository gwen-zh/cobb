# Symposium poster and completed analyses

Yu-Hsin Chen, Ziyi Huang, and Wenxin Zhang · COBB 2035 · Fall 2026

[Print poster](COBB2035_Symposium_Poster_36x42.pdf) · [Editable PowerPoint](COBB2035_Symposium_Poster_editable.pptx) · [Five-page supplement](COBB2035_Conference_Supplement.pdf)

| Analysis | Result and supporting files |
| --- | --- |
| RSA cutoff sensitivity | On the same 15 held-out folds, the mean Ridge gain was larger at exposed sites at cutoff 0.20 and at buried sites at 0.30. [Figure](assets/analysis/cutoff.pdf) · [Ridge means](assets/analysis/cutoff_data.csv) · [All models by fold](analysis/rsa_by_fold.csv) · [Reanalysis script](analysis/analyze_fold_sensitivity.py) |
| Descriptor-only model check | Forty gradient-boosted-tree refits gave a mean Spearman ρ of 0.3905 for substitution plus structural descriptors, compared with 0.3903 in the archive. Individual folds varied. [Per-fit comparison](assets/analysis/refit_descriptors.csv) · [Refit script](assets/analysis/refit_descriptors.py) |
| EstA prediction ranks | On the same 377 variants at 42 held-out sites, adding geometry increased Spearman ρ from 0.188 to 0.328 for boosted trees in the first prespecified split. [Rank plots](assets/analysis/esta_measured_vs_predicted.pdf) · [Numerical results](assets/analysis/data_check.json) |
| EstA structure and test design | The reference structure contains 638 nonlocal Cα contacts below 8 Å. In the illustrated split, random testing shared 133 sites with training and position holdout shared zero. [Contact map](assets/methods/esta_contact_map.pdf) · [Test split](assets/methods/esta_split_occupancy.pdf) · [Counts](assets/methods/method_data.json) |
| Wild-type structural examples | [EstA fold](assets/chem/EstA_fold.png) · [Ser158](assets/chem/EstA_site158.png) · [Gly135](assets/chem/EstA_site135.png) · [Coordinates and atom-pair measurements](assets/chem/structure_sources.json) |

Poster figures use the archived benchmark predictions. The 40 descriptor-only refits provide a separate cross-environment check. [Original benchmark tables](../tables/) · [Supplementary summaries](analysis/supplement_data.json) · [Full poster and figure source at the archived personal-branch revision](https://github.com/gwen-zh/cobb/tree/0a82f7ac7682b5188981d0ea1a0cd12833f49193/final_project/results/symposium)
