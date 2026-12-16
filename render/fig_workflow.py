# topology
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

for f in Path("/usr/share/fonts").rglob("NimbusSans-*.otf"):
    font_manager.fontManager.addfont(str(f))
mpl.rcParams.update({
    "font.family": "Nimbus Sans",
    "mathtext.fontset": "custom",
    "mathtext.rm": "Nimbus Sans",
    "mathtext.it": "Nimbus Sans:italic",
    "mathtext.bf": "Nimbus Sans:bold",
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
})

MM = 1 / 25.4
fig = plt.figure(figsize=(170 * MM, 104 * MM))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 170)
ax.set_ylim(0, 104)
ax.axis("off")

LW_BOX, LW_ARROW = 0.6, 0.6
COL = {
    "A": ("#e3efff", "#1f6fd1"),
    "B": ("#e2f5e6", "#22964a"),
    "C": ("#fff0dc", "#e07b00"),
    "D": ("#f1e6fb", "#8a3fc7"),
}
SHALLOW = ("#ffe1d6", "#e4572e")
DEEP = ("#dbe9ff", "#2f6fdf")
W, H = 38, 11.5
XC = {"A": 21, "B": 63, "C": 105, "D": 147}


def box(x, y, text, fill, edge, w=W, h=H, size=7.0):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=1.6",
                                fc=fill, ec=edge, lw=LW_BOX, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=size,
            color="black", linespacing=1.25, zorder=3)


def route(pts, color="0.25"):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1] + (xs[-1],), ys[:-1] + (ys[-1],), color=color,
            lw=LW_ARROW, solid_capstyle="butt", zorder=1)
    ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=4,
                arrowprops=dict(arrowstyle="-|>,head_length=0.55,head_width=0.22",
                                color=color, lw=LW_ARROW, shrinkA=0, shrinkB=0))


def down(col, y1, y2):
    route([(XC[col], y1 - H / 2), (XC[col], y2 + H / 2)])


heads = {"A": "1  Data harvesting", "B": "2  Catalogue analysis",
         "C": "3  Ground-motion modelling", "D": "4  Mapping and exposure"}
for k, t in heads.items():
    fill, edge = COL[k]
    ax.add_patch(FancyBboxPatch((XC[k] - W / 2, 94), W, 7,
                                boxstyle="round,pad=0,rounding_size=1.6",
                                fc=edge, ec=edge, lw=LW_BOX))
    ax.text(XC[k], 97.5, t, ha="center", va="center", fontsize=7.8, color="white")

fa, ea = COL["A"]
box(XC["A"], 82, "Open catalogues, 1900–2025\nISC-GEM, ISC Bulletin,\nUSGS ComCat", fa, ea)
box(XC["A"], 64, "Merge and remove duplicates\n(Δt < 16 s, Δr < 50 km)", fa, ea)
box(XC["A"], 46, "Homogenise magnitudes to $M_w$\n(Scordilis relations)", fa, ea)
box(XC["A"], 28, "Harmonised catalogue\n35–43.5°N, 66.5–76.5°E", fa, ea)
box(XC["A"], 10, "GCMT moment tensors\n(rake of shallow events)", "white", ea, size=6.8)
for y1, y2 in [(82, 64), (64, 46), (46, 28)]:
    down("A", y1, y2)
route([(XC["A"], 10 + H / 2), (XC["A"], 28 - H / 2)])

route([(XC["A"] + W / 2, 28), (42, 28), (42, 82), (XC["B"] - W / 2, 82)])

fb, eb = COL["B"]
box(XC["B"], 82, "Completeness magnitude $M_c$\n(MAXC + 0.2, goodness-of-fit)", fb, eb)
box(XC["B"], 64, "Gardner–Knopoff declustering\n(full and declustered sets)", fb, eb)
box(XC["B"], 46, "Classification by depth $h$\nand distance to Slab2 surface", fb, eb)
WS = W / 2 - 1.0
XL, XR = XC["B"] - W / 4 - 0.25, XC["B"] + W / 4 + 0.25
box(XR, 26, "Shallow\ncrustal\n$h$ < 50 km", *SHALLOW, w=WS, h=13, size=6.8)
box(XL, 26, "Intermediate\ndepth\n$h$ > 70 km", *DEEP, w=WS, h=13, size=6.8)
down("B", 82, 64)
down("B", 64, 46)
route([(XC["B"], 46 - H / 2), (XC["B"], 38), (XR, 38), (XR, 26 + 6.5)])
route([(XC["B"], 38), (XL, 38), (XL, 26 + 6.5)])

fc, ec = COL["C"]
ax.add_patch(FancyBboxPatch((XC["C"] - W / 2, 75 - H), W, 2 * H,
                            boxstyle="round,pad=0,rounding_size=1.6",
                            fc=fc, ec=ec, lw=LW_BOX, zorder=2))
box(XC["C"], 81.5, "BSSA14 + CY14\n(active shallow crust)", *SHALLOW, w=W - 3, h=9.5, size=6.9)
box(XC["C"], 69.0, "PRS20 + BC Hydro\n(in-slab)", *DEEP, w=W - 3, h=9.5, size=6.9)
box(XC["C"], 46, "Site term: USGS Vs30\n(cap on thick sediment fill)", fc, ec)
box(XC["C"], 28, "Median PGA, PGV, SA(1.0 s)\non 0.05° grid (OpenQuake)", fc, ec)
box(XC["C"], 10, "Exceedance counts $N_k(\\mathbf{x})$\nper population, Eq. (1)", fc, ec)
route([(XC["C"], 75 - H), (XC["C"], 46 + H / 2)])
down("C", 46, 28)
down("C", 28, 10)

route([(XR + WS / 2, 26), (83.3, 26), (83.3, 81.5), (XC["C"] - W / 2 + 1.5, 81.5)],
      color=SHALLOW[1])
route([(XL, 26 - 6.5), (XL, 6), (84.7, 6), (84.7, 69.0), (XC["C"] - W / 2 + 1.5, 69.0)],
      color=DEEP[1])

fd, ed = COL["D"]
box(XC["D"], 82, "Exceedance maps\nfor each population", fd, ed)
box(XC["D"], 64, "Intermediate-depth share\n$S_k(\\mathbf{x})$, Eq. (2)", fd, ed)
box(XC["D"], 46, "Population exposure\n(GHSL R2023A)", fd, ed)
box(XC["D"], 28, "City statistics and\ncomparison with hazard models", fd, ed)
box(XC["D"], 10, "Maps: GMT 6.6 / PyGMT\nscripts on GitHub and Zenodo", "white", ed, size=6.8)
for y1, y2 in [(82, 64), (64, 46), (46, 28), (28, 10)]:
    down("D", y1, y2)
route([(XC["C"] + W / 2, 10), (126, 10), (126, 82), (XC["D"] - W / 2, 82)])

for ext in ("pdf", "png"):
    fig.savefig(f"fig_workflow.{ext}", dpi=600)
print("ok")
