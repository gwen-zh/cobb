"""Render the mobile README figures from the archived benchmark tables."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT = Path(__file__).resolve().parents[1]
TABLES = PROJECT / "results" / "tables"
ESTA = "ESTA_BACSU_Nutschel_2020"
INK, MUTED, TEAL, ORANGE, GRID = "#182c43", "#5c7085", "#08786f", "#9d481d", "#e4eaf0"


def read_rows(filename):
    with (TABLES / filename).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def save(fig, directory, name):
    fig.savefig(directory / f"{name}.png", dpi=220, facecolor="white")
    plt.close(fig)


def plot_main(directory):
    values = {}
    for row in read_rows("mean_performance.csv"):
        if (row["split"], row["train_n"], row["model"]) == ("position", "500", "GBT"):
            if row["features"] in ("D+E", "D+E+S"):
                if (row["n_assays"], row["n_fits"]) != ("4", "20"):
                    raise ValueError("Expected a summary of 20 fits across four assays")
                values[row["features"]] = float(row["mean_rho"])
    baseline, geometry = (values[key] for key in ("D+E", "D+E+S"))
    print(f"Held-out positions, 500 labels, GBT: {baseline:.6f} -> {geometry:.6f}")
    fig, ax = plt.subplots(figsize=(4.6, 2.18))
    fig.subplots_adjust(left=.06, right=.94, bottom=.29, top=.93)
    for y, label, value, color in (
        (1, "Baseline", baseline, MUTED),
        (0, "+ Local geometry", geometry, TEAL),
    ):
        ax.barh(y, value, height=.34, color=color)
        ax.text(0, y+.26, label, va="bottom", color=INK, fontsize=13, weight="bold")
        ax.annotate(f"{value:.3f}", (value, y), xytext=(6, 0),
                    textcoords="offset points", va="center", color=color,
                    fontsize=15, weight="bold")
    ax.set(xlim=(0, .5), ylim=(-.34, 1.55),
           yticks=[], xticks=[0, .1, .2, .3, .4, .5], xlabel="Test Spearman ρ")
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    save(fig, directory, "held_out_positions")


def plot_assays(directory):
    with (PROJECT / "assays.json").open(encoding="utf-8") as handle:
        assay_labels = {row["id"]: row["label"] for row in json.load(handle)}
    by_assay = defaultdict(list)
    for row in read_rows("paired_effects.csv"):
        setting = (row["split"], row["train_n"], row["model"], row["comparison"], row["environment"])
        if setting == ("position", "500", "GBT", "Conventional", "all"):
            by_assay[assay_labels[row["assay"]]].append(float(row["delta_rho"]))
    if set(by_assay) != set(assay_labels.values()) or any(len(v) != 5 for v in by_assay.values()):
        raise ValueError("Expected five paired gains for each of the four assays")
    results = sorted(((mean(v), k) for k, v in by_assay.items()), reverse=True)
    print("Mean paired gains: " + ", ".join(f"{assay} {delta:+.6f}" for delta, assay in results))
    fig, ax = plt.subplots(figsize=(4.6, 2.45))
    fig.subplots_adjust(left=.24, right=.97, bottom=.27, top=.95)
    for y, (value, label) in enumerate(results):
        color = TEAL if value >= 0 else ORANGE
        ax.barh(y, value, color=color, height=.41)
        value_label = f"{value:+.3f}".replace("-", "−")
        ax.annotate(value_label, (max(0, value), y), xytext=(6, 0),
                    textcoords="offset points", va="center", color=color,
                    fontsize=13, weight="bold")
    ax.set(xlim=(-.065, .328), xticks=[0, .1, .2, .3],
           yticks=list(range(len(results))), yticklabels=[name for _, name in results],
           xlabel="Change in test Spearman ρ")
    ax.invert_yaxis()
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.tick_params(axis="y", length=0, pad=7)
    save(fig, directory, "gains_by_assay")


def plot_split(directory):
    with (PROJECT / "data" / "processed" / ESTA / "variants.csv").open(newline="") as handle:
        sites = {row["variant_id"]: int(row["position"]) for row in csv.DictReader(handle)}
    with (TABLES / "splits.json").open() as handle:
        selected = {row["split"]: row for row in json.load(handle)
                    if row["assay"] == ESTA and row["seed"] == 17}
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(4.6, 2.95))
    fig.subplots_adjust(left=.18, right=.95, top=.86, bottom=.19, hspace=.80)
    for ax, protocol, label in zip(axes, ("random", "position"),
                                   ("Random variants", "Hold out positions"), strict=True):
        train = {sites[key] for key in selected[protocol]["train_order"][:500]}
        test = {sites[key] for key in selected[protocol]["test"]}
        shared = train & test
        print(f"EstA seed 17, {protocol}: {len(shared)} shared residue positions")
        for y, group, color in ((1, train, MUTED), (0, test, TEAL)):
            ax.vlines(sorted(group), y-.23, y+.23, color=color, linewidth=.8)
            ax.vlines(sorted(shared), y-.23, y+.23, color=ORANGE, linewidth=.9)
        ax.set_title(f"{label}  ·  {len(shared)} shared", loc="left", weight="bold", fontsize=13)
        ax.set(xlim=(min(sites.values())-1, max(sites.values())+1), ylim=(-.5, 1.5),
               yticks=[0, 1], yticklabels=["Test", "Train"])
        ax.tick_params(axis="y", length=0)
    axes[-1].set(xticks=[32, 75, 125, 175, 205], xlabel="EstA residue position")
    save(fig, directory, "split_overlap")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=PROJECT / "results" / "figures" / "readme")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.edgecolor": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "xtick.color": INK,
        "ytick.color": INK,
    })
    plot_main(args.output_dir)
    plot_assays(args.output_dir)
    plot_split(args.output_dir)


if __name__ == "__main__":
    main()
