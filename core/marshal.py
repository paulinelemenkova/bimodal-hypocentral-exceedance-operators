# S_k(x)
import sys

import numpy as np


def load(pop, imt, thr):
    return np.loadtxt(f"counts_{pop}_{imt}_{thr:g}.txt")


def share(deep, shallow):
    total = deep + shallow
    return np.where(total > 0, 1000.0 * deep / np.where(total > 0, total, 1.0), -1.0)


ll = np.loadtxt(sys.argv[1])[:, :2]
sh002, dp002 = load("shallow", "PGA", 0.02), load("deep", "PGA", 0.02)
sh01, dp01 = load("shallow", "PGA", 0.1), load("deep", "PGA", 0.1)

np.savetxt("counts_pga.xyz", np.c_[ll, sh002, dp002, sh01, dp01, np.loadtxt("peak_deep_PGA.txt")],
           fmt=["%.3f", "%.3f", "%.1f", "%.1f", "%.1f", "%.1f", "%.4g"])
np.savetxt("counts.xyz", np.c_[ll, sh01, dp002], fmt=["%.3f", "%.3f", "%.1f", "%.1f"])
np.savetxt("share.xyz", np.c_[ll, *(share(load("deep", i, 0.01), load("shallow", i, 0.01)) for i in ("PGA", "SA10"))],
           fmt=["%.3f", "%.3f", "%.1f", "%.1f"])
print("nodes:", len(ll))
