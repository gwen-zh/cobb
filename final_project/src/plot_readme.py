"""Build the symposium README panels and browseable extracts from archived results."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image

from plot import draw_learning_panel, style
from settings import ASSAYS, RESULTS, SEEDS

SYMPOSIUM = RESULTS / "symposium"
TABLES = RESULTS / "tables"
ESTA = "ESTA_BACSU_Nutschel_2020"


def learning_panel(directory):
    data = pd.read_csv(TABLES / "mean_paired_effects.csv")
    subset = data.query("split == 'position' and model == 'GBT' and environment == 'all'")
    fig, ax = plt.subplots(figsize=(4.7, 2.95), layout="constrained")
    draw_learning_panel(ax, subset)
    labels = ["Geometry", "SaProt", "Both"]
    ax.legend(ax.get_lines()[:3], labels, ncol=3, frameon=False, loc="lower left",
              bbox_to_anchor=(0, 1.01), borderaxespad=0, handlelength=1.6,
              handletextpad=.4, columnspacing=1.0)
    ax.set(xlabel="Training labels per assay", ylabel="Change in test Spearman ρ",
           ylim=(-.055, .165), yticks=[-.05, 0, .05, .10, .15])
    fig.savefig(directory / "poster_a_gbt_position.png", dpi=240)
    plt.close(fig)


def export_paired_fits(directory):
    metrics = pd.read_csv(TABLES / "metrics.csv")
    fits = metrics.query("split == 'position' and train_n == 500 and model == 'GBT'")
    fits = fits[fits.features.isin(["D+E", "D+E+S"])]
    table = fits.pivot(index=["assay", "seed"], columns="features", values="rho")
    table = table.rename(columns={"D+E": "baseline_rho", "D+E+S": "geometry_rho"})
    table["delta_rho"] = table.geometry_rho - table.baseline_rho
    table = table.reset_index()
    order = {a["id"]: a["label"] for a in ASSAYS}
    expected = {(assay, seed) for assay in order for seed in SEEDS}
    if set(zip(table.assay, table.seed)) != expected or table.isna().any().any():
        raise ValueError("Incomplete set of paired assay and seed scores.")
    table.insert(0, "protein", table.assay.map(order))
    table.to_csv(directory / "gbt_500_held_out_splits.csv", index=False)
    return table


def paired_panel(directory, fits):
    # Poster B uses blue circles for matched splits and a red diamond for their mean.
    fig, ax = plt.subplots(figsize=(4.7, 2.9), layout="constrained")
    means = fits.groupby("protein").delta_rho.mean().sort_values(ascending=False)
    for i, (protein, mean_gain) in enumerate(means.items()):
        gains = fits.loc[fits.protein.eq(protein)].sort_values("seed").delta_rho
        ax.hlines(i, gains.min(), gains.max(), color="#C0CBD5", lw=1.25)
        offset = [(j - 2) * .08 + i for j in range(len(gains))]
        ax.scatter(gains, offset, s=28, facecolor="#D6E3ED", edgecolor="#234B86",
                   lw=1, zorder=3, label="Paired split" if i == 0 else None)
        ax.scatter(mean_gain, i, marker="D", s=46, color="#AA263D", edgecolor="white",
                   lw=.65, zorder=4, label="Five-split mean" if i == 0 else None)
    ax.axvline(0, color="#596673", ls="--", lw=.9)
    ax.set(yticks=range(len(means)), yticklabels=means.index, ylim=(len(means)-.52, -.5),
           xlim=(-.16, .37), xticks=[-.1, 0, .1, .2, .3], xlabel="Change in test Spearman ρ")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#DEE3E9", lw=.7)
    ax.legend(ncol=2, frameon=False, loc="lower left", bbox_to_anchor=(0, 1),
              borderaxespad=0, handlelength=1.2)
    fig.savefig(directory / "poster_b_paired_splits.png", dpi=240)
    plt.close(fig)


def export_esta_predictions(directory):
    # Preserve the stored score strings. Pair only predictions for the same variant.
    keys = ["variant_id", "position", "observed"]
    rows = []
    for frame in pd.read_csv(TABLES / "predictions.csv.gz", dtype=str, chunksize=100_000):
        selected = frame.query(
            "assay == @ESTA and split == 'position' and seed == '17' and "
            "train_n == '500' and model == 'GBT' and features in ['D+E','D+E+S']"
        )
        rows.append(selected[keys + ["features", "predicted"]])
    paired = pd.concat(rows).pivot(index=keys, columns="features", values="predicted")
    paired = paired.rename(columns={"D+E": "baseline_prediction", "D+E+S": "geometry_prediction"})
    paired = paired.reset_index()
    if len(paired) != 377 or paired.position.nunique() != 42 or paired.isna().any().any():
        raise ValueError("Expected paired predictions for 377 EstA variants at 42 sites.")
    paired["position"] = paired.position.astype(int)
    paired.sort_values(["position", "variant_id"]).to_csv(directory / "esta_seed17_predictions.csv", index=False)


def print_details(directory):
    # Boxes in pixels of the 1728 × 2016 preview rendered from the exhibited PDF.
    with Image.open(SYMPOSIUM / "COBB2035_Final_Poster_preview.png") as poster:
        if poster.size != (1728, 2016):
            raise ValueError("Recheck the print-panel bounds for this poster size.")
        for name, box in {
            "esta_wild_type": (57, 392, 829, 660),
            "poster_esta_split": (66, 1821, 566, 1965),
        }.items():
            poster.crop(box).save(directory / f"{name}.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=RESULTS / "figures" / "readme")
    parser.add_argument("--data-dir", type=Path, default=SYMPOSIUM / "figure_data")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.data_dir.mkdir(parents=True, exist_ok=True)
    style()
    learning_panel(args.output_dir)
    paired_panel(args.output_dir, export_paired_fits(args.data_dir))
    print_details(args.output_dir)
    export_esta_predictions(args.data_dir)


if __name__ == "__main__":
    main()
