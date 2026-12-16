# depth bimodality; slab proximity
import sys

import h5py
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from hypocentral import classify, mc_maxc

R_EARTH = 6371.0
PERIODS = [(1900, 1963), (1964, 1975), (1976, 1995), (1996, 2009), (2010, 2025)]


def xyz(lon, lat, depth):
    r, la, lo = R_EARTH - np.asarray(depth), np.radians(lat), np.radians(lon)
    return np.c_[r * np.cos(la) * np.cos(lo), r * np.cos(la) * np.sin(lo), r * np.sin(la)]


cat = pd.read_csv(sys.argv[1])
nodes = []
for grd in sys.argv[2:]:
    with h5py.File(grd, "r") as h:
        lon, lat = np.meshgrid(h["x"][:], h["y"][:])
        z = -h["z"][:]
    ok = ~np.isnan(z)
    nodes.append(xyz(lon[ok], lat[ok], z[ok]))
dist, _ = cKDTree(np.vstack(nodes)).query(xyz(cat.lon, cat.lat, cat.depth))
cat["dslab"] = dist.round(1)
cat["pop"] = classify(cat.depth.values, dist)
cat.to_csv("hypocentres_pop.csv", index=False)

year = cat.time.str[:4].astype(int)
rows = []
for pop in ("shallow", "deep"):
    for y0, y1 in PERIODS:
        mw = cat.loc[(cat["pop"] == pop) & year.between(y0, y1), "mw"].to_numpy()
        rows.append((pop, y0, y1, mw.size, round(mc_maxc(mw), 1) if mw.size >= 30 else np.nan))
mc = pd.DataFrame(rows, columns=["pop", "y0", "y1", "n", "mc"])
mc.to_csv("mc_periods.csv", index=False)
print(cat["pop"].value_counts().to_dict())
print(mc.to_string(index=False))
