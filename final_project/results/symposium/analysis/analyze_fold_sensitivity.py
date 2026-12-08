"""Recompute descriptive supplement results from the archived prediction tables."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

WORK = Path(__file__).parent
PROJECT = Path(__file__).resolve().parents[3]
TABLES = PROJECT / "results/tables"

predictions = pd.concat(
    part.query("split == 'position' and train_n == 500 and features in ['D+E', 'D+E+S']")
    for part in pd.read_csv(TABLES / "predictions.csv.gz", chunksize=150_000)
)
accessibility = pd.concat(
    pd.read_csv(path, usecols=["variant_id", "rsa"])
    for path in (PROJECT / "data/processed").glob("*/variants.csv")
)
predictions = predictions.merge(accessibility, on="variant_id", validate="many_to_one")
keys = ["assay", "seed", "model"]
rho_pairs = []
for key, group in predictions.groupby(keys):
    variants = group.pivot(index=["variant_id", "position", "rsa", "observed"],
                           columns="features", values="predicted").reset_index()
    assert not variants.isna().any().any()
    for threshold in (0.20, 0.25, 0.30):
        buried = variants.rsa < threshold
        record = dict(zip(keys, key, strict=True), threshold=threshold)
        for label, subset in (("buried", variants[buried]), ("exposed", variants[~buried])):
            if len(subset) < 30 or subset.position.nunique() < 8:
                break
            baseline = spearmanr(subset.observed, subset["D+E"]).statistic
            structure = spearmanr(subset.observed, subset["D+E+S"]).statistic
            record[label] = structure - baseline
        else:
            assert np.isfinite([record["buried"], record["exposed"]]).all()
            rho_pairs.append(record)
pairs = pd.DataFrame(rho_pairs)
coverage = pairs.groupby(keys).size()
matched = coverage[coverage == 3].reset_index()[keys]
common = pairs.merge(matched, on=keys, validate="many_to_one")
assert (common.groupby(["threshold", "model"]).size() == 15).all()
assert (common.groupby(["threshold", "model", "assay"]).size() == 5).all()
assert {s.split("_")[0] for s in common.assay.unique()} == {"ESTA","HEM3","PHOT"}
published_environments = pd.read_csv(TABLES / "matched_environment_effects.csv").query(
    "split == 'position' and train_n == 500 and comparison == 'Conventional'"
)
for group in ["buried", "exposed"]:
    original = (published_environments.query("environment == @group")
                .set_index(keys).delta_rho.sort_index())
    recalculated = common.query("threshold == .20").set_index(keys)[group].sort_index()
    assert original.index.equals(recalculated.index)
    # The stored predictions have rounded floating-point precision.
    assert np.allclose(original.to_numpy(), recalculated.to_numpy(), rtol=0, atol=0.0002)
formatted = {}
for threshold, threshold_table in common.groupby("threshold"):
    formatted[f"{threshold:.2f}"] = (
        threshold_table.groupby(["model", "assay"])[["buried", "exposed"]].mean()
        .groupby("model").mean().round(6).to_dict(orient="index")
    )
effects = pd.read_csv(TABLES / "paired_effects.csv").query(
    "split == 'position' and train_n == 500 and comparison == 'Conventional' and environment == 'all'"
)
by_assay = effects.groupby(["assay","model"]).delta_rho.mean().unstack("model")
result = {
    "rsa": formatted,
    "assay": by_assay.round(6).to_dict(orient="index"),
    "mean": by_assay.mean().round(6).to_dict(),
    "without_esta": by_assay.loc[~by_assay.index.str.startswith("ESTA")].mean().round(6).to_dict(),
}
(WORK / "supplement_data.json").write_text(json.dumps(result, indent=2) + "\n")
common.sort_values(["model", "threshold", "assay", "seed"]).to_csv(WORK / "rsa_by_fold.csv",index=False)
print(json.dumps(result, indent=2))
