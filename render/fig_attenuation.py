# spectral decay
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import LogLocator, NullFormatter

for f in Path("/usr/share/fonts").rglob("NimbusSans-*.otf"):
    font_manager.fontManager.addfont(str(f))
mpl.rcParams.update({
    "font.family": "Nimbus Sans", "font.size": 8, "axes.labelsize": 8.5,
    "axes.linewidth": 0.6, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.minor.width": 0.35, "ytick.minor.width": 0.35, "xtick.direction": "out",
    "ytick.direction": "out", "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.minor.size": 1.7, "ytick.minor.size": 1.7, "pdf.fonttype": 42,
})

SHALLOW, DEEP = "#e4572e", "#2f6fdf"
STYLE = {
    "shallow_M6.0": (SHALLOW, "-", True, "Shallow crustal, Mw 6.0, h = 10 km (BSSA14, CY14)"),
    "deep_M7.0": (DEEP, "-", True, "Intermediate-depth, Mw 7.0, h = 200 km (PRS20, BC Hydro)"),
    "deep_M7.5": (DEEP, (0, (5, 2)), False, "Intermediate-depth, Mw 7.5, h = 200 km (PRS20, BC Hydro)"),
}
CITY_R = (456.0, 517.0)
LOCAL_R = (10.0, 50.0)

df = pd.read_csv("attenuation_curves.csv")
MM = 1 / 25.4
fig, axes = plt.subplots(1, 2, figsize=(170 * MM, 78 * MM), sharey=True)
fig.subplots_adjust(left=0.09, right=0.99, top=0.80, bottom=0.14, wspace=0.06)

for ax, imt, tag, ylab in zip(axes, ("PGA", "SA(1.0)"), ("a)", "b)"),
                              ("Median ground motion (g)", None)):
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(8, 700); ax.set_ylim(1e-4, 3.0)
    ax.set_axisbelow(True)
    ax.grid(which="major", lw=0.3, color="0.85")
    ax.xaxis.set_minor_locator(LogLocator(subs=np.arange(2, 10)))
    ax.yaxis.set_minor_locator(LogLocator(subs=np.arange(2, 10)))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.tick_params(which="both", top=True, right=True)
    ax.set_xticks([10, 20, 50, 100, 200, 500])
    ax.set_xticklabels(["10", "20", "50", "100", "200", "500"])
    ax.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1.0])
    ax.set_yticklabels(["0.0001", "0.001", "0.01", "0.1", "1"])
    ax.yaxis.set_minor_formatter(NullFormatter())

    ax.axvspan(*LOCAL_R, color="#e4572e", alpha=0.07, lw=0, zorder=0)
    ax.axvspan(*CITY_R, color="#2f6fdf", alpha=0.10, lw=0, zorder=0)
    for thr in (0.02, 0.1):
        ax.axhline(thr, color="0.3", lw=0.5, ls=(0, (1, 2)), zorder=1)
        ax.text(8.8, thr * 1.12, f"{thr:g} g", fontsize=6.5, color="0.2", va="bottom")

    for sc, (col, ls, band, _) in STYLE.items():
        g = df[(df.scenario == sc) & (df.imt == imt)]
        piv_m = g.pivot(index="rhypo_km", columns="model", values="median_g")
        piv_s = g.pivot(index="rhypo_km", columns="model", values="sigma_ln")
        r = piv_m.index.to_numpy()
        lnm = np.log(piv_m).mean(axis=1).to_numpy()
        sig = piv_s.mean(axis=1).to_numpy()
        if band:
            ax.fill_between(r, np.exp(lnm - sig), np.exp(lnm + sig), color=col, alpha=0.15, lw=0, zorder=2)
        ax.plot(r, np.exp(lnm), color=col, lw=0.8, ls=ls, zorder=3)

    ax.set_xlabel("Hypocentral distance (km)")
    if ylab:
        ax.set_ylabel(ylab)
    ax.text(0.015, 0.985, f"{tag} " + ("PGA" if imt == "PGA" else "SA(1.0 s)"), transform=ax.transAxes,
            ha="left", va="top", fontsize=8)

handles = [Line2D([], [], color=c, lw=0.8, ls=ls) for c, ls, _, _ in STYLE.values()]
labels = [lab for *_, lab in STYLE.values()]
handles += [Patch(facecolor="0.6", alpha=0.35, lw=0),
            Patch(facecolor=SHALLOW, alpha=0.15, lw=0),
            Patch(facecolor=DEEP, alpha=0.25, lw=0)]
labels += ["±1σ (ln units)", "Shallow sources on the basin margins (10–50 km)",
           "Nest-to-node range (456–517 km)"]
fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, fontsize=6.8,
           bbox_to_anchor=(0.53, 1.0), handlelength=2.6, columnspacing=1.5, handletextpad=0.6)

for ext in ("png", "pdf"):
    fig.savefig(f"fig_attenuation.{ext}", dpi=600)
