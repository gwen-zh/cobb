"""Build a contact matrix from deposited coordinates and split occupancy from the manifest."""
from pathlib import Path
from argparse import ArgumentParser
import json
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

OUT=Path(__file__).resolve().parent
BLUE="#234B86"; RED="#A71930"; ASD="#487E89"; INK="#20364B"; MUTED="#606D78"
mpl.rcParams.update({"font.family":"DejaVu Sans","font.size":12,"pdf.fonttype":42,
                     "svg.fonttype":"path","axes.edgecolor":"#8393A2","text.color":INK,
                     "axes.labelcolor":INK,"xtick.color":MUTED,"ytick.color":MUTED})
ASSAY="ESTA_BACSU_Nutschel_2020"

def save(fig,name):
    for ext in ("pdf","svg","png"):
        fig.savefig(OUT/f"{name}.{ext}",dpi=300,facecolor="white")
    plt.close(fig)

def contact_map(folder):
    xyz=[]; ids=[]
    for line in (folder/"reference.pdb").read_text().splitlines():
        if line.startswith("ATOM  ") and line[12:16].strip()=="CA" and line[21]=="A" and line[16] in (" ","A"):
            ids.append(int(line[22:26]))
            xyz.append(tuple(float(line[j:j+8]) for j in (30,38,46)))
    ids=np.asarray(ids)
    assert np.array_equal(ids,np.arange(1,213))
    dist=cdist(xyz,xyz)
    mask=(dist<8.) & (np.abs(ids[:,None]-ids[None,:])>2)
    stored=pd.read_csv(folder/"residues.csv").set_index("position").reindex(ids)
    assert np.array_equal(stored.contacts.to_numpy(),mask.sum(axis=1))
    row,col=np.nonzero(mask)
    fig,ax=plt.subplots(figsize=(3.3,3.3))
    fig.subplots_adjust(left=.20,bottom=.17,top=.97,right=.936)
    ax.set_aspect("equal","box")
    ax.plot([1,212],[1,212],color="#D5DDE5",lw=.65,zorder=1)
    ax.scatter(ids[col],ids[row],s=.65,marker="s",c=BLUE,lw=0,zorder=2)
    ax.set(xlim=(.5,212.5),ylim=(.5,212.5),xlabel="Residue i",ylabel="Residue j")
    for spine in ax.spines.values():
        spine.set(linewidth=.6,color="#8695A3")
    ax.tick_params(width=.6,length=2.7,labelsize=9,pad=3)
    ax.set_xticks([1,50,100,150,212]);ax.set_yticks([1,50,100,150,212])
    ax.xaxis.label.set_size(11.6);ax.yaxis.label.set_size(11.6)
    save(fig,"esta_contact_map")
    return {"residues":len(ids),"unique_pairs":int(np.triu(mask,1).sum()),
            "Ser158_neighbors":int(mask[157].sum()),"Gly135_neighbors":int(mask[134].sum())}

def occupancy(folder,tables):
    df=pd.read_csv(folder/"variants.csv").set_index("variant_id")
    manifest=json.loads((tables/"splits.json").read_text())
    fig,axs=plt.subplots(1,2,figsize=(12,3.55),sharex=True,sharey=True)
    fig.subplots_adjust(left=.205,right=.929,top=.779,bottom=.268,wspace=.23)
    counts={}
    variant_counts=[]
    for ax,split,title in zip(axs,["random","position"],["Random variants","Held-out positions"]):
        record=next(r for r in manifest if r["assay"]==ASSAY and r["seed"]==17 and r["split"]==split)
        train=df.loc[record["train_order"][:500]];test=df.loc[record["test"]]
        variant_counts.append((len(train),len(test),len(train.index.intersection(test.index))))
        tr=set(train.position);te=set(test.position);shared=tr&te
        counts[split]={"train_variants":len(train),"test_variants":len(test),"train_sites":len(tr),"test_sites":len(te),"shared_sites":len(shared)}
        for n,(series,clr) in enumerate([(tr,BLUE),(te,ASD),(shared,RED)]):
            ax.barh(n,174,left=31.5,height=.73,color="#EDF0F3",edgecolor="none",zorder=1)
            verts=[[(i-.5,n-.365),(i+.5,n-.365),(i+.5,n+.365),(i-.5,n+.365)] for i in sorted(series)]
            if verts: ax.add_collection(PolyCollection(verts,facecolors=clr,edgecolors="none",antialiased=False,zorder=2))
            ax.text(1.029,n,str(len(series)),ha="left",va="center",transform=ax.get_yaxis_transform(),
                    color=RED if n==2 else INK,fontweight="bold",fontsize=22)
        ax.set_xlim(31.5,205.5);ax.set_ylim(2.52,-.58)
        ax.set_yticks([])
        ax.set_xticks([32,75,125,175,205])
        ax.set_title(title,fontsize=24,fontweight="semibold",pad=10)
        ax.tick_params(axis="x",length=3.5,width=.8,labelsize=20,pad=4,labelcolor=INK)
        ax.spines[["left","top","right"]].set_visible(False)
        ax.text(1.023,1.045,"Sites",fontsize=18,color=INK,ha="left",transform=ax.transAxes)
    random_counts,position_counts=variant_counts
    if random_counts != position_counts:
        raise ValueError("The shared variant-count column requires matched counts")
    row_axes=axs[0].get_yaxis_transform()
    for row,(label,n_variants) in enumerate(zip(("Train","Test","Shared"),random_counts)):
        axs[0].text(-.34,row,label,ha="right",va="center",transform=row_axes,
                    fontsize=20,color=INK)
        axs[0].text(-.12,row,str(n_variants),ha="right",va="center",transform=row_axes,
                    fontsize=22,fontweight="bold",color=RED if row==2 else INK)
    axs[0].text(-.12,1.025,"Variants\nper split",ha="right",va="bottom",
                transform=axs[0].transAxes,fontsize=18,color=INK,linespacing=1.0)
    fig.text(.567,.056,"EstA residue position",ha="center",fontsize=21.5)
    save(fig,"esta_split_occupancy")
    return counts

def main():
    parser=ArgumentParser()
    parser.add_argument("--project",type=Path,required=True)
    p=parser.parse_args().project
    assay=p/"data/processed"/ASSAY
    data={"contact_map":contact_map(assay),"split_occupancy":occupancy(assay,p/"results/tables")}
    print(json.dumps(data,indent=2))
    (OUT/"method_data.json").write_text(json.dumps(data,indent=2)+"\n")
if __name__=="__main__":
    main()
