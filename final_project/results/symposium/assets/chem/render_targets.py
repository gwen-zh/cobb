"""Render each ProteinGym wild-type model at independently fitted scale."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from PIL import Image
from pymol2 import PyMOL

from render_structure import HERE, orient_coordinates, ray_setup, unit

def orientation(rows, label):
    xyz=np.array([[r[k] for k in ("x","y","z")] for r in rows],float)
    _,_,axes=np.linalg.svd(xyz-xyz.mean(axis=0),full_matrices=False)
    if label=="TrpC":
        # View the TIM-barrel nearly along its strands.
        strand_dirs=[]
        strand=[]
        for idx,row in enumerate(rows+[{"ss3":"coil"}]):
            if row["ss3"]=="strand":
                strand.append(idx)
            elif strand:
                if len(strand)>=3:
                    strand_dirs.append(unit(xyz[strand[-1]]-xyz[strand[0]]))
                strand=[]
        _,_,dirs=np.linalg.svd(np.array(strand_dirs),full_matrices=False)
        z=dirs[0]
        x=axes[0]-(axes[0]@z)*z
        x=unit(x)
        y=np.cross(z,x)
    else:
        x,y=axes[:2]
        z=np.cross(x,y)
        # Tilt away from the flat projection to expose overlapping helices.
        angle=np.deg2rad(-15 if label=="HMBS" else 15)
        y,z=y*np.cos(angle)+z*np.sin(angle),-y*np.sin(angle)+z*np.cos(angle)
    a=np.deg2rad(-13 if label in ("PHOT","EstA") else 8)
    return np.stack([x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a),z])

def render(data, label, lo, hi):
    src=data/"reference.pdb"
    assert "PROTEINGYM ALPHAFOLD2 REFERENCE" in src.read_text().splitlines()[0]
    with (data/"residues.csv").open() as src_table:
        rows=[r for r in csv.DictReader(src_table) if lo<=int(r["position"])<=hi]
    assert all(r["chain"]=="A" and r["pdb_resi"]==r["position"] for r in rows)
    with PyMOL() as pm:
        cmd=pm.cmd
        cmd.load(str(src),"target")
        cmd.remove(f"not (target and chain A and resi {lo}-{hi}) or elem H")
        ray_setup(cmd)
        cmd.hide("everything")
        cmd.show("cartoon","target")
        for name,rgb in {"coil8":(139,163,174),"helix8":(79,127,167),"strand8":(206,160,83)}.items():
            cmd.set_color(name,[x/255 for x in rgb])
        for typ,ss,col in (("helix","H","helix8"),("strand","S","strand8"),("coil","L","coil8")):
            indices="+".join(r["pdb_resi"] for r in rows if r["ss3"]==typ)
            selection=f"target and resi {indices}"
            cmd.alter(selection,f"ss='{ss}'")
            cmd.color(col,selection)
        cmd.rebuild()
        for prop,value in (("cartoon_smooth_loops",1),("cartoon_flat_sheets",1),("cartoon_fancy_helices",1),("cartoon_loop_radius",.23)):
            cmd.set(prop,value)
        orient_coordinates(cmd,"target",orientation(rows,label))
        cmd.zoom("target",buffer=.7,complete=1)
        destination=HERE/f"target_{label}.png"
        cmd.png(str(destination),width=1800,height=1800,ray=1,quiet=1)
        img=Image.open(destination).convert("RGBA")
        img=img.crop(img.getchannel("A").getbbox())
        img.thumbnail((1000,900),Image.Resampling.LANCZOS)
        img.save(destination,optimize=True)
        return {"source":str(src.relative_to(data.parents[2])),"chain":"A","displayed_span":[lo,hi],"size":img.size}

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("data",type=Path);args=ap.parse_args()
    info={}
    for data in sorted(d for d in args.data.iterdir() if d.is_dir()):
        meta=json.loads((data/"metadata.json").read_text())
        label=meta["label"]
        v=list(csv.DictReader((data/"variants.csv").open()))
        pos=[int(r["position"]) for r in v]
        info[label]=render(data,label,min(pos),max(pos))
    manifest={"provenance":"All four are project ProteinGym AlphaFold2 wild-type reference coordinates. Displayed range is min–max residue position among the 1,500 selected variants for this assay; all intervening residues are rendered, including those without selected substitutions. Each ribbon is independently scaled.","colors":{"helix":"#4f7fa7","strand":"#cea053","coil":"#8ba3ae"},"targets":info}
    (HERE/"target_sources.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps(manifest,indent=2))
