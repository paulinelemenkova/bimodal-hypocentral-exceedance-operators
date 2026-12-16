# M-t, z-t
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import AutoMinorLocator, MultipleLocator

for f in Path("/usr/share/fonts").rglob("NimbusSans-*.otf"):
    font_manager.fontManager.addfont(str(f))
mpl.rcParams.update({
    "font.family": "Nimbus Sans", "font.size": 8, "axes.labelsize": 8.5,
    "axes.linewidth": 0.6, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.minor.width": 0.35, "ytick.minor.width": 0.35, "xtick.direction": "out",
    "ytick.direction": "out", "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.minor.size": 1.7, "ytick.minor.size": 1.7, "pdf.fonttype": 42,
})

POP = {"shallow": dict(c="#e4572e", m="o", lab="Shallow crustal (< 50 km)"),
       "deep": dict(c="#2f6fdf", m="^", lab="Intermediate-depth (> 70 km)")}
MC_COL = {"shallow": "#9e2a0b", "deep": "#123f8c"}

cat = pd.read_csv("hypocentres_pop.csv")
t = pd.to_datetime(cat.time)
cat["t"] = t.dt.year + (t.dt.dayofyear - 0.5) / 365.25
mc = pd.read_csv("mc_periods.csv")

MM = 1 / 25.4
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(170 * MM, 130 * MM), sharex=True,
                               gridspec_kw=dict(height_ratios=[1, 1.15], hspace=0.08))
fig.subplots_adjust(left=0.075, right=0.985, top=0.94, bottom=0.085)

for ax in (ax1, ax2):
    ax.set_axisbelow(True)
    ax.grid(which="major", lw=0.3, color="0.85")
    ax.xaxis.set_major_locator(MultipleLocator(10))
    ax.xaxis.set_minor_locator(MultipleLocator(2))
    ax.yaxis.set_minor_locator(AutoMinorLocator(5))
    for yr, txt in ((1964, "ISC Bulletin"), (1976, "GCMT")):
        ax.axvline(yr, color="0.25", lw=0.6, ls=(0, (1, 2)), zorder=1)
    ax.tick_params(which="both", top=True, right=True)

for pop in ("deep", "shallow"):
    d = cat[cat["pop"] == pop]
    s = 1.5 + 5.0 * (d.mw - 4.0) ** 2
    kw = dict(marker=POP[pop]["m"], facecolor=POP[pop]["c"], edgecolor="0.15",
              linewidths=0.15, alpha=0.75, zorder=3)
    ax1.scatter(d.t, d.mw, s=s, **kw)
    ax2.scatter(d.t, d.depth, s=s, **kw)

for pop in ("shallow", "deep"):
    m = mc[(mc["pop"] == pop) & mc.mc.notna()]
    for _, r in m.iterrows():
        ax1.hlines(r.mc, r.y0, r.y1 + 1, colors=MC_COL[pop], lw=0.8, zorder=4,
                   linestyles="-" if pop == "shallow" else (0, (4, 1.5)))
    ax1.vlines(m.y1.values[:-1] + 1, m.mc.values[:-1], m.mc.values[1:], colors=MC_COL[pop],
               lw=0.8, zorder=4, linestyles="-" if pop == "shallow" else (0, (4, 1.5)))

ax1.set_xlim(1900, 2026)
ax1.set_ylim(3.9, 8.0)
ax1.yaxis.set_major_locator(MultipleLocator(1))
ax1.set_ylabel("Moment magnitude, Mw")
ax2.set_ylim(320, -5)
ax2.yaxis.set_major_locator(MultipleLocator(50))
ax2.set_ylabel("Hypocentral depth (km)")
ax2.set_xlabel("Year")
ax2.axhspan(50, 70, color="0.92", zorder=0, lw=0)
ax2.text(1901, 60, "50–70 km: assigned by distance to Slab2", va="center", fontsize=6.5, color="0.3")

for yr, txt in ((1964, "ISC Bulletin"), (1976, "GCMT")):
    ax1.text(yr + 0.6, 7.85, txt, rotation=90, va="top", ha="left", fontsize=6.5, color="0.25")

for ax, tag in ((ax1, "(a)"), (ax2, "(b)")):
    ax.text(0.006, 0.975, tag, transform=ax.transAxes, va="top", ha="left", fontsize=8)

handles = [Line2D([], [], ls="", marker=POP[p]["m"], mfc=POP[p]["c"], mec="0.15", mew=0.3, ms=5,
                  label=f"{POP[p]['lab']}, n = {int((cat['pop'] == p).sum()):,}") for p in ("shallow", "deep")]
handles += [Line2D([], [], color=MC_COL["shallow"], lw=0.8, label="Mc, shallow"),
            Line2D([], [], color=MC_COL["deep"], lw=0.8, ls=(0, (4, 1.5)), label="Mc, intermediate-depth")]
fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.53, 0.997), frameon=False,
           fontsize=7, ncol=4, handletextpad=0.4, columnspacing=1.6)

fig.savefig("fig_magnitude_time.pdf")
fig.savefig("fig_magnitude_time.png", dpi=600)
print("events:", len(cat), cat["pop"].value_counts().to_dict())
