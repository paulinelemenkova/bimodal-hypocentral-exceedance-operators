# invariance: depth bifurcation, declustering
import sys
import warnings

import numpy as np
import pandas as pd
from openquake.hazardlib.gsim.abrahamson_2015 import AbrahamsonEtAl2015SSlab
from openquake.hazardlib.gsim.chiou_youngs_2014 import ChiouYoungs2014

import kernel
from hypocentral import classify, decluster_gk

warnings.filterwarnings("ignore")
THR = (0.01, 0.02, 0.1)
MODELS = {"shallow": [kernel.BooreEtAl2014(), ChiouYoungs2014()],
          "deep": [kernel.ParkerEtAl2020SSlab(), AbrahamsonEtAl2015SSlab()]}

lon, lat, vs30 = np.loadtxt(sys.argv[1]).T
floor = vs30 < 400
cat = pd.read_csv(sys.argv[2])
cat["time"] = pd.to_datetime(cat["time"], utc=True)
cat = decluster_gk(cat)
label = {f"z{z}": classify(cat["depth"], cat["dslab"], z_shallow=z) for z in (50, 40, 60)}
keep = {k: np.ones(len(cat), bool) for k in label}
label["mainshock"], keep["mainshock"] = label["z50"], cat["mainshock"].to_numpy()

N = {(v, p): np.zeros((len(THR), lon.size)) for v in label for p in MODELS}
kernel.IMTS[:] = ["PGA"]
for p, gsims in MODELS.items():
    member = {v: (label[v] == p) & keep[v] for v in label}
    for g in gsims:
        kernel.GSIM[p] = g
        for i in np.flatnonzero(np.any(list(member.values()), axis=0)):
            e = cat.iloc[i]
            y = kernel.predict_event(dict(lon=e.lon, lat=e.lat, depth=e.depth, mw=e.mw, rake=82.0,
                                          population=p), lon, lat, vs30)[0]
            hit = 0.5 * (y >= np.array(THR)[:, None])
            for v in label:
                if member[v][i]:
                    N[v, p] += hit

rows = [(v, p, t, n.max(), n[floor].mean(), (n[floor] >= 1).mean()) for (v, p), m in N.items()
        for t, n in zip(THR, m)]
out = pd.DataFrame(rows, columns=["variant", "population", "pga_g", "max", "floor_mean", "floor_fraction"])
out.to_csv("robustness.csv", index=False, float_format="%.3f")
print(out.round(3).to_string(index=False))
