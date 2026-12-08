"""Ray-trace the course EstA model and put measured, illustrative WT distances on two insets."""
import argparse
import csv
import json
import sys
from pathlib import Path
from itertools import combinations

import numpy as np
from PIL import Image
from pymol2 import PyMOL

HERE = Path(__file__).resolve().parent
def orientation(coordinates, sites):
    """Choose a view that separates sites and leaves their markers visible."""
    centers = coordinates[np.isin(sites, (135, 158))]
    bounds = np.ptp(coordinates, axis=0)
    relative = coordinates[:, np.newaxis] - centers
    _, _, full_axes = np.linalg.svd(coordinates - coordinates.mean(axis=0))
    radius = np.linalg.norm(bounds)
    best_score = -np.inf
    for i in range(720):
        z = 1 - 2 * (i + 0.5) / 720
        angle = 2.39996323 * i
        norm = np.sqrt(1 - z**2)
        forward = np.array([norm * np.cos(angle), norm * np.sin(angle), z])
        depth = relative @ forward
        lateral = np.sqrt(np.maximum(np.sum(relative**2, axis=-1) - depth**2, 0))
        # Favor clear sight lines to both sites and a view of the overall fold.
        occlusion = np.sum(np.exp(-(lateral / 2.6)**2) * (depth > 1.6), axis=0)
        separation = np.linalg.norm(np.cross(centers[1] - centers[0], forward))
        face_on = abs(full_axes[-1] @ forward)
        score = separation / radius + 0.22 * face_on - 0.17 * occlusion.sum()
        if score > best_score:
            best_score = score
            view_axis = forward
    horizontal = centers[1] - centers[0]
    horizontal -= (horizontal @ view_axis) * view_axis
    horizontal /= np.linalg.norm(horizontal)
    vertical = np.cross(view_axis, horizontal)
    # Give the ribbon an oblique profile while keeping sites visibly separated.
    angle = np.deg2rad(19)
    return np.array([
        np.cos(angle) * horizontal - np.sin(angle) * vertical,
        np.sin(angle) * horizontal + np.cos(angle) * vertical,
        view_axis,
    ])

COLORS = {
    "ser158": "#14847b",
    "gly135": "#c97538",
    "ser172": "#949da7",
    "atom_o": "#d54a48",
    "atom_n": "#3f65a4",
    "helix": "#6490b9",
    "sheet": "#81a9c4",
    "coil": "#a8c3cd",
    "distance_line": "#303b4b",
}

def atom(site, name):
    return f"esta and chain A and resi {site} and name {name}"

def unit(v):
    return v / np.linalg.norm(v)

def local_orientation(xyz, names, site, endpoints, bondlist):
    """Put the measured vector in the page plane while minimizing bond overlaps."""
    i = names.index((site, endpoints[0]))
    j = names.index((172, endpoints[1]))
    x = unit(xyz[j]-xyz[i])
    transverse = unit(np.cross([0, 0, 1], x))
    perpendicular = unit(np.cross(x, transverse))
    best_score = -np.inf
    for a in np.linspace(0, 2*np.pi, 360, endpoint=False):
        z = np.cos(a)*transverse + np.sin(a)*perpendicular
        y = np.cross(z, x)
        xy = xyz @ np.stack([x, y]).T
        # Avoid superimposed atoms and bonds. Encourage honest, readable geometry for the two residues.
        d2 = np.linalg.norm(xy[:,None]-xy[None,:], axis=2)
        penalty = sum(np.exp(-(d2[s,t]/0.72)**2) * (2 if names[s][0]!=names[t][0] else 1)
                      for s,t in combinations(range(len(xyz)),2))
        lengths = [d2[s,t] for s,t in bondlist]
        score = -penalty + .42*min(lengths)
        if score>best_score:
            best_score, winning = score, (x,y,z)
    x,y,z = winning
    # Diagonal arrangement leaves sufficient space around the dark distance trace.
    a=np.deg2rad(19 if site==158 else -19)
    return np.stack([np.cos(a)*x-np.sin(a)*y,np.sin(a)*x+np.cos(a)*y,z])

def ray_setup(cmd):
    for name, color in COLORS.items():
        cmd.set_color(name, [int(color[i:i+2],16)/255 for i in (1,3,5)])
    cmd.bg_color("white")
    for prop, val in (
        ("orthoscopic",1),("antialias",2),("ambient",.5),("direct",.55),
        ("reflect",.12),("specular",.24),("shininess",40),("ray_shadows",0),
        ("ray_opaque_background",0),("depth_cue",0),("ray_trace_fog",0)):
        cmd.set(prop,val)

def orient_coordinates(cmd, selection, transform):
    # Bake the rotation into a transient in-memory copy. Source coordinates remain unchanged.
    coords = cmd.get_coords(selection)
    cmd.load_coords((coords-coords.mean(axis=0))@transform.T,selection)
    cmd.reset()
    view=list(cmd.get_view())
    view[:9]=[1.,0.,0., 0.,1.,0., 0.,0.,1.]
    cmd.set_view(view)

def export(cmd, name, size, buffer):
    cmd.zoom("esta", buffer=buffer, complete=1)
    cmd.png(str(HERE/name), width=size, height=size, ray=1, quiet=1)
    image=Image.open(HERE/name).convert("RGBA")
    bounds=image.getchannel("A").getbbox()
    out=image.crop(bounds)
    out.save(HERE/name,optimize=True)
    return out

def overview(data, residues):
    with PyMOL() as session:
        cmd=session.cmd
        cmd.load(str(data/"reference.pdb"),"esta")
        cmd.remove("not (esta and chain A and resi 32-205) or elem H")
        ray_setup(cmd)
        cmd.hide("everything")
        cmd.show("cartoon","esta")
        for group,ss,color_name in (("helix","H","helix"),("strand","S","sheet"),("coil","L","coil")):
            positions="+".join(r["pdb_resi"] for r in residues if r["ss3"]==group)
            sel=f"esta and resi {positions}"
            cmd.alter(sel,f"ss='{ss}'")
            cmd.color(color_name,sel)
        cmd.rebuild()
        for site,color in ((135,"gly135"),(158,"ser158")):
            sel=atom(site,"CA")
            cmd.show("spheres",sel)
            cmd.set("sphere_color",color,sel)
            cmd.set("sphere_scale",1.05,sel)
        for prop,value in (("cartoon_smooth_loops",1),("cartoon_flat_sheets",1),("cartoon_fancy_helices",1),
                            ("cartoon_loop_radius",.2)):
            cmd.set(prop,value)
        xyz=np.array([[r[c] for c in ("x","y","z")] for r in residues],dtype=float)
        sites=np.array([int(r["position"]) for r in residues])
        # Match the previously verified view, then rotate in the image plane for wide figure placement.
        matrix=orientation(xyz,sites).T
        a=np.deg2rad(65)
        plane=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
        orient_coordinates(cmd,"esta",plane @ matrix)
        image=export(cmd,"EstA_fold.png",3100,.6)
        arr=np.array(image,dtype=float)
        r,g,b,al=arr.transpose(2,0,1)
        masks={135:(r>g*1.35)&(g>b*1.25),158:(g>r*1.8)&(g>b*1.01)}
        positions={}
        for site,mask in masks.items():
            ys,xs=np.where(mask & (al>230))
            positions[str(site)]={"x_from_left":float(np.mean(xs)/image.width),"y_from_top":float(np.mean(ys)/image.height),
                                  "marker_pixels":len(xs)}
            assert len(xs)>200,"Marker is occluded"
        return {"dimensions":image.size,"ca_markers":positions}

def closeup(data,site,endpoint_names):
    with PyMOL() as session:
        cmd=session.cmd
        cmd.load(str(data/"reference.pdb"),"esta")
        cmd.remove(f"not (esta and chain A and resi {site}+172) or elem H")
        ray_setup(cmd)
        mod=cmd.get_model("esta")
        names=[(int(a.resi),a.name) for a in mod.atom]
        xyz=np.array([a.coord for a in mod.atom])
        distance=cmd.get_distance(atom(site,endpoint_names[0]),atom(172,endpoint_names[1]))
        transform=local_orientation(xyz,names,site,endpoint_names,[b.index for b in mod.bond])
        orient_coordinates(cmd,"esta",transform)
        cmd.hide("everything")
        cmd.show("sticks","esta")
        cmd.show("spheres","esta")
        cmd.set("stick_radius",.12)
        cmd.set("sphere_scale",.255)
        cmd.set("sphere_quality",3)
        cmd.color("ser158" if site==158 else "gly135",f"esta and resi {site}")
        cmd.color("ser172","esta and resi 172")
        cmd.color("atom_o","esta and elem O")
        cmd.color("atom_n","esta and elem N")
        cmd.distance("pair",atom(site,endpoint_names[0]),atom(172,endpoint_names[1]))
        cmd.hide("labels","pair")
        cmd.set("dash_color","distance_line","pair")
        cmd.set("dash_gap",.11,"pair")
        cmd.set("dash_length",.15,"pair")
        cmd.set("dash_radius",.041,"pair")
        image=export(cmd,f"EstA_site{site}.png",2150,.9)
        return {"atoms":[f"{site} {endpoint_names[0]}",f"172 {endpoint_names[1]}"],"distance_angstrom":distance,
                "dimensions":image.size}
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("data",type=Path)
    args=parser.parse_args()
    with (args.data/"residues.csv").open() as fp:
        residues=[r for r in csv.DictReader(fp) if 32<=int(r["position"])<=205]
    source={"structure":"ProteinGym wild-type ESTA_BACSU.pdb (AlphaFold2 model)","chain":"A","ribbon_residue_range":[32,205],
            "ribbon":overview(args.data,residues),
            "local_views":{s:closeup(args.data,s,ep) for s,ep in [(158,("OG","O")),(135,("O","OG"))]},
            "color_key":COLORS,"distances":"between specified atom coordinates in the wild-type model; illustrative only"}
    (HERE/"structure_sources.json").write_text(json.dumps(source,indent=2)+"\n")
    print(json.dumps(source,indent=2))
