"""Render the paired draft-match chart after running reproduce.py."""
import csv
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.font_manager import fontManager

folder = Path(__file__).resolve().parents[1]/"results"
with (folder/"matches.csv").open(encoding="utf-8-sig") as f:
    cells = {(r["item"], r["condition"]): r for r in csv.DictReader(f)}
items = sorted(set(k[0] for k in cells))
assert len(items) == 24 and len(cells) == 72
mpl.rcParams.update({"font.family": "Arial" if any(f.name=="Arial" for f in fontManager.ttflist)
                     else "DejaVu Sans", "svg.fonttype":"none", "svg.hashsalt":"pilot02"})
ink, sub, line = "#142e42", "#425b6b", "#cbd7db"
teal, rust, light = "#006c64", "#b04121", "#e5edf0"
fig = plt.figure(figsize=(12,7.5),facecolor="white")
ax = fig.add_axes([0,0,1,1],xlim=(0,120),ylim=(0,75))
ax.axis("off")
def label(x,y,s,size=10,color=ink,bold=False,align="left"):
    ax.text(x,y,s,color=color,ha=align,va="center",fontsize=size,
            fontweight="bold" if bold else "normal")
def rule(y):
    ax.plot([4,116],[y,y],color=line,lw=.8)
def mark(x,y,hit):
    ax.scatter(x,y,s=59 if hit else 56,marker="o" if hit else "X",
               lw=0,color=teal if hit else rust,zorder=3)
def xcoord(j):
    return 40.6+5.48*(j//2)+2.08*(j%2)
label(4,71.4,"GOAL-CONDITIONED TRANSLATION    /    MODEL SIZE CHECK",10,teal,True)
label(4,67,"Which decisions changed with model size?",21,ink,True)
label(4,62.9,"Each passage has two reader goals. Compare rows within a model pair to compare the three goal conditions.",11,sub)
mark(4.6,58.8,True)
label(6.2,58.8,"Matches draft key")
mark(25,58.8,False)
label(26.6,58.8,"Differs from draft key")
ax.add_patch(Rectangle((48.7,57.8),2,2,fc=light))
label(51.6,58.8,"Source reviewers disagreed")
label(4,52.8,"Qwen",10,ink,True)
label(4,50.4,"translator",9,sub)
label(13,52.8,"Gemma",10,ink,True)
label(13,50.4,"reader",9,sub)
label(23,52.8,"Translator",10,ink,True)
label(23,50.4,"goal",9,sub)
label(111.4,52.8,"Matches",10,ink,True,"center")
label(111.4,50.4,"out of 24",9,sub,False,"center")
for j,item in enumerate(items):
    x=xcoord(j)
    if j%2==0:
        label(x+1.04,52.8,item[2:4],9,ink,True,"center")
    label(x,50.4,item[-1],8,sub,False,"center")
    if cells[item,"neutral"]["reviewers_agreed"]=="0":
        ax.add_patch(Rectangle((x-1,8.5),2,40,fc=light))
rule(48.5)
for idx,(t,r) in enumerate([(7,12),(7,27),(32,12),(32,27)]):
    y=43.5-10*idx
    label(4,y,str(t)+"B",12,ink,True)
    label(13,y,str(r)+"B",12,ink,True)
    for cond,dy in zip(("neutral","matched","mismatched"),(2.85,0,-2.85)):
        label(23,y+dy,cond.title(),10,ink,cond=="matched")
        hits=[int(cells[i,cond][f"Q{t}_G{r}_match"]) for i in items]
        for j,h in enumerate(hits):
            mark(xcoord(j),y+dy,h)
        label(111.4,y+dy,str(sum(hits)),11,ink,cond=="matched","center")
    rule(y-5)
label(4,5.45,"Neutral gives the translator no goal. Matched gives the reader’s goal. Mismatched gives the other goal for that passage.",10,sub)
label(4,2.8,"Pilot 02  /  12 Chinese passages  •  24 paired questions  •  Preliminary answer matches only. Human review of reasons and fidelity is pending.",9.5,sub)
fig.savefig(folder/"comparison.png",dpi=180)
