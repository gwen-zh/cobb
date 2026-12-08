"""Recompute and plot the matched-fold RSA sensitivity from archived predictions."""
from argparse import ArgumentParser
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

BASE, STRUCTURE = "D+E", "D+E+S"
CUTOFFS = [0.20, 0.25, 0.30]

def cutoff_sensitivity(project, tables):
    variants = pd.concat(
        pd.read_csv(csv, usecols=["variant_id", "rsa"])
        for csv in sorted((project / "data" / "processed").glob("*/variants.csv"))
    )
    predictions = pd.read_csv(tables / "predictions.csv.gz")
    predictions = predictions.query("split == 'position' and train_n == 500 and model == 'Ridge'")
    predictions = predictions.loc[predictions["features"].isin([BASE, STRUCTURE])]
    predictions = predictions.merge(variants, on="variant_id", validate="many_to_one")
    by_cutoff = {}
    for cutoff in CUTOFFS:
        data = predictions.assign(environment=np.where(predictions["rsa"] < cutoff, "Buried", "Exposed"))
        rows = []
        keys = ["assay", "seed", "environment", "features"]
        for key, group in data.groupby(keys):
            if len(group) >= 30 and group["position"].nunique() >= 8:
                score = spearmanr(group["observed"], group["predicted"]).statistic
                rows.append((*key, score))
        ranks = pd.DataFrame(rows, columns=[*keys, "rho"]).pivot(
            index=keys[:-1], columns="features", values="rho"
        )
        paired = (ranks[STRUCTURE] - ranks[BASE]).unstack("environment").dropna()
        by_cutoff[cutoff] = paired
    common = by_cutoff[CUTOFFS[0]].index
    for frame in by_cutoff.values():
        common = common.intersection(frame.index)
    if len(common) != 15 or common.get_level_values("assay").nunique() != 3:
        raise ValueError("The poster describes 15 shared folds across three assays.")
    return pd.DataFrame(
        {cutoff: frame.loc[common].groupby("assay").mean().mean() for cutoff, frame in by_cutoff.items()}
    ).T

def draw(project):
    results = cutoff_sensitivity(project, project / "results" / "tables")
    target = Path(__file__).resolve().parent
    results.index.name = "RSA_cutoff"
    results.to_csv(target / "cutoff_data.csv")
    with plt.rc_context({
        "font.family": "DejaVu Sans",
        "axes.labelcolor": "#172e46",
        "xtick.color": "#3c4959",
        "ytick.color": "#3c4959",
        "font.size": 16,
        "pdf.fonttype": 42,
        "svg.fonttype": "path",
        "axes.linewidth": .9,
    }):
        fig, ax = plt.subplots(figsize=(6.5, 3.3333))
        fig.subplots_adjust(left=.144, right=.77, bottom=.27, top=.948)
        for group, color, style, marker in (
                ("Buried", "#234b86", "-", "o"),
                ("Exposed", "#9a4938", "--", "s")):
            y = results[group].to_numpy()
            ax.plot(results.index, y, linestyle=style, color=color, linewidth=2.5,
                    marker=marker, markersize=7.5, markerfacecolor=color if group=="Buried" else "white",
                    markeredgewidth=1.9)
            ax.annotate(group, xy=(.30, y[-1]), xytext=(9, 0), textcoords="offset points",
                        color=color, ha="left", va="center", size=16, weight="semibold",
                        annotation_clip=False)
        ax.set_xlim(.192, .307)
        ax.set_ylim(0, .102)
        ax.set_xticks([.20, .25, .30], [".20", ".25", ".30"])
        ax.set_yticks([0, .04, .08], ["0", ".04", ".08"])
        ax.set_ylabel("Mean Δρ", fontsize=16, labelpad=3)
        ax.set_xlabel("RSA cutoff", fontsize=16, labelpad=3)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dce3e9", linewidth=.9)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#8b98a7")
        ax.tick_params(length=3, pad=4)
        for extension in ("pdf", "svg", "png"):
            fig.savefig(target / f"cutoff.{extension}", dpi=240, facecolor="white")
        plt.close(fig)
    print(results.to_string(float_format=lambda n: f"{n:.8f}"))

if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("project", type=Path)
    draw(parser.parse_args().project)
