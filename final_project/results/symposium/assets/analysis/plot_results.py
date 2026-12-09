"""Rebuild the three symposium figures directly from the deposited metrics and predictions."""
from pathlib import Path
from argparse import ArgumentParser
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

DEST = Path(__file__).resolve().parent
COLS = {"baseline": "#647184", "structure": "#234B86", "red": "#AA263D",
        "ink": "#172E46", "grid": "#DEE3E9", "muted": "#596673", "steel": "#96B6CF"}
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 14.0, "pdf.fonttype": 42,
                     "svg.fonttype": "path", "ps.fonttype": 42, "axes.labelcolor": COLS["ink"],
                     "text.color": COLS["ink"], "xtick.color": COLS["muted"],
                     "ytick.color": COLS["muted"], "axes.linewidth": 0.85,
                     "axes.edgecolor": "#8393A2", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.unicode_minus": True,
                     "savefig.facecolor": "white", "figure.facecolor": "white"})

def finish(fig, name):
    for ext in ["pdf", "svg", "png"]:
        fig.savefig(DEST / (name+"."+ext), dpi=200)
    plt.close(fig)

def tidy(ax, grid=True):
    ax.tick_params(width=.8, length=3.8, pad=4)
    if grid:
        ax.set_axisbelow(True)
        ax.yaxis.grid(True, color=COLS["grid"], linewidth=0.8)

def learning(figdata):
    means = (figdata.groupby(["split","features","train_n","seed"])["rho"].mean()
             .groupby(level=[0,1,2]).agg(["mean","std"]))
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    fig.subplots_adjust(left=.091, right=.978, bottom=.231, top=.755, wspace=.25)
    styles = [("D+E", COLS["baseline"], "s", "--"),("D+E+S", COLS["structure"], "o", "-")]
    for ax,(protocol,title) in zip(axes,[("random","Random variants"),("position","Held-out positions")]):
        tidy(ax)
        for feature,color,marker,ls in styles:
            d=means.xs((protocol,feature),level=(0,1)).sort_index()
            x=d.index.to_numpy()
            ax.errorbar(x,d["mean"],yerr=d["std"],label=feature, color=color,
                        ls=ls, lw=2.6, marker=marker, ms=7.8, mfc=("white" if feature=="D+E" else color),
                        mew=1.7, capsize=3.4, capthick=1, elinewidth=1.3)
            ax.annotate(f'{d.loc[500,"mean"]:.3f}', (500, d.loc[500,"mean"]),
                        xytext=(9, 1), textcoords="offset points", va="center",
                        color=color,fontsize=13,weight="bold")
        ax.set_xscale("log")
        ax.set_xlim(41,780)
        ax.set_xticks([50,100,250,500], ["50","100","250","500"])
        ax.xaxis.set_minor_locator(mpl.ticker.NullLocator())
        ax.set_ylim(0,.60); ax.set_yticks([0,.15,.30,.45,.60])
        ax.set_title(title,fontsize=17,fontweight="semibold",pad=10)
    axes[0].set_ylabel("Spearman ρ",labelpad=7)
    fig.text(.54,.078,"Training labels per assay",ha="center",fontsize=15)
    lines=[Line2D([],[], marker=m,ls=ls,lw=2.5,ms=7.5,color=c,mew=1.5,
                  mfc="white" if f=="D+E" else c) for f,c,m,ls in styles]
    fig.legend(lines, ["Substitution + ESM-2", "Same features + geometry"],
               frameon=False, ncol=2, loc="upper center",bbox_to_anchor=(.52,1.006),
               fontsize=14.2, handlelength=2.3, columnspacing=2.7)
    finish(fig,"learning_curves")
    return means.reset_index()

def paired(figdata, labels):
    d=figdata.query("split=='position' and train_n == 500")
    p=d.pivot(index=["assay","seed"],columns="features",values="rho")
    p["delta"]=p["D+E+S"]-p["D+E"];p=p.reset_index()
    p["label"]=p.assay.map(labels)
    assert p.groupby("label").size().eq(5).all()
    fig,ax=plt.subplots(figsize=(12,4.5))
    fig.subplots_adjust(left=.125,right=.84,bottom=.205,top=.84)
    order=["EstA","PHOT","HMBS","TrpC"]
    for j,label in enumerate(order):
        row=p.loc[p.label.eq(label)].sort_values("seed")
        v=row.delta.to_numpy()
        yy=np.arange(5)*.068-.136+j
        ax.plot([v.min(),v.max()],[j,j],color="#C0CBD5",lw=2.2,zorder=1)
        ax.scatter(v, yy, s=58, facecolors="#D6E3ED", edgecolors=COLS["structure"], lw=1.2,zorder=3)
        ax.scatter(v.mean(), j, s=97, marker="D",facecolors=COLS["red"],edgecolors="white",lw=1.3,zorder=4)
        ax.text(1.035,j,f"{v.mean():+.3f}".replace("-","−"),transform=ax.get_yaxis_transform(),
                ha="left",va="center",fontsize=16,fontweight="bold",color=COLS["red"])
    ax.text(1.035,1.055,"Mean Δρ",transform=ax.transAxes,fontsize=13.2,color=COLS["ink"],fontweight="semibold",ha="left")
    ax.set_axisbelow(True)
    ax.xaxis.grid(True,color=COLS["grid"],lw=.8)
    ax.axvline(0,color=COLS["ink"],lw=1.3,linestyle=(0,(4,3)),zorder=1)
    ax.set_xlim(-.162,.37); ax.set_ylim(3.46,-.48)
    ax.set_xticks([-.10,0,.10,.20,.30],["−0.10","0","+0.10","+0.20","+0.30"])
    ax.set_yticks(np.arange(4),order,fontweight="semibold",fontsize=16,color=COLS["ink"])
    ax.spines["left"].set_visible(False);ax.tick_params(axis="y",length=0,pad=12)
    ax.set_xlabel("Change in Spearman ρ after adding geometry",labelpad=9)
    keys=[Line2D([],[],marker="o",ls="",markersize=8,markerfacecolor="#D6E3ED",markeredgecolor=COLS["structure"]),
          Line2D([],[],marker="D",ls="",markersize=8,markerfacecolor=COLS["red"],markeredgecolor="white")]
    fig.legend(keys,["One paired split","Mean of five splits"],frameon=False,ncol=2,
               loc="upper center",bbox_to_anchor=(.49,.999),fontsize=14.2,handletextpad=.45,columnspacing=2.4)
    finish(fig,"paired_by_assay")
    return p

def rank_diagnostics(tables, fitted):
    chunks=[]
    for df in pd.read_csv(tables/"predictions.csv.gz",chunksize=100000):
        filt=(df.assay.str.startswith("ESTA_") & df.split.eq("position") &
              df.seed.eq(17) & df.train_n.eq(500) & df.model.eq("GBT") &
              df.features.isin(["D+E","D+E+S"]))
        chunks.append(df.loc[filt,["variant_id","position","features","environment","observed","predicted"]])
    d=pd.concat(chunks)
    p=d.pivot(index=["variant_id","position","environment","observed"],columns="features",values="predicted").reset_index()
    assert len(p)==377 and p.position.nunique()==42 and p[["D+E","D+E+S"]].notna().all().all()
    ranks=p[["observed","D+E","D+E+S"]].rank(method="average",pct=True)*100
    fig,axes=plt.subplots(1,2,figsize=(12,4.5),sharex=True,sharey=True)
    fig.subplots_adjust(left=.102, right=.962,bottom=.215,top=.78,wspace=.28)
    values={}
    for ax,feature in zip(axes,["D+E","D+E+S"]):
        x=ranks["observed"];y=ranks[feature]
        color=COLS["baseline"] if feature=="D+E" else COLS["structure"]
        ax.scatter(x,y,marker="o",s=17,alpha=.50,linewidths=0,color=color,zorder=2)
        # Keep the same boundaries for the visual trend in both models.
        bins=pd.cut(x,[0,20,40,60,80,100],include_lowest=True)
        by_bin=pd.DataFrame({"x":x,"y":y}).groupby(bins,observed=True).median()
        ax.plot(by_bin.x,by_bin.y,color=COLS["red"],lw=2.6,marker="D",ms=4.6,
                mfc=COLS["red"],mec="white",mew=.35,zorder=4)
        calculated=float(spearmanr(x,y).statistic)
        reference=fitted.loc[(fitted.features==feature)&fitted.assay.str.startswith("ESTA_")&
                             fitted.seed.eq(17)&fitted.train_n.eq(500)&fitted.split.eq("position"),"rho"].item()
        assert abs(calculated-reference)<.0001
        values[feature]=calculated
        panel=("Substitution + ESM-2" if feature=="D+E" else "Same features + geometry")
        ax.set_title(panel+"    ρ = "+f"{calculated:.2f}",fontsize=15.6,fontweight="semibold",pad=8)
        ax.set_xlim(-2,102);ax.set_ylim(-3,103)
        ax.set_xticks([0,25,50,75,100]);ax.set_yticks([0,25,50,75,100])
        tidy(ax)
    axes[0].set_ylabel("Predicted percentile",labelpad=6)
    fig.text(.535,.06,"Measured thermostability percentile",ha="center",fontsize=15)
    keys=[Line2D([],[],ls="",marker="o",ms=6.5,color=COLS["baseline"],alpha=.75),
          Line2D([],[],lw=2.4,marker="D",ms=4.5,color=COLS["red"])]
    fig.legend(keys,["One test variant","Median in each measured quintile"],fontsize=14,
               frameon=False,ncol=2,loc="upper center",bbox_to_anchor=(.50,1.008),
               columnspacing=2.4,handlelength=1.8)
    finish(fig,"esta_measured_vs_predicted")
    return {"n":len(p),"positions":p.position.nunique(),"rho":values,"seed":17}

def main():
    parser=ArgumentParser()
    parser.add_argument("--project",type=Path,required=True)
    args=parser.parse_args()
    path=args.project/"results/tables"
    metrics=pd.read_csv(path/"metrics.csv")
    gbt=metrics.query("model=='GBT' and features in ['D+E','D+E+S']")
    labels=pd.read_csv(path/"assay_metadata.csv").set_index("id").label.to_dict()
    learningdata=learning(gbt)
    paireddata=paired(gbt,labels)
    rank=rank_diagnostics(path,gbt)
    (DEST/"data_check.json").write_text(json.dumps({"learning":learningdata.to_dict("records"),
       "assay_effect":paireddata.to_dict("records"),"diagnostic":rank},indent=2,default=int)+"\n")

if __name__=="__main__":
    main()
