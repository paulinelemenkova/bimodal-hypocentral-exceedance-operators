# N_k(x)
import sys
import warnings

import numpy as np
import pandas as pd
from openquake.hazardlib.gsim.abrahamson_2015 import AbrahamsonEtAl2015SSlab
from openquake.hazardlib.gsim.chiou_youngs_2014 import ChiouYoungs2014

import kernel

warnings.filterwarnings("ignore")
THRESH = {"PGA": (0.01, 0.02, 0.05, 0.1), "PGV": (1.0, 2.0, 5.0, 10.0), "SA(1.0)": (0.01, 0.02, 0.05, 0.1)}
MODELS = {"shallow": [kernel.BooreEtAl2014(), ChiouYoungs2014()],
          "deep": [kernel.ParkerEtAl2020SSlab(), AbrahamsonEtAl2015SSlab()]}
DEFAULT_RAKE = 82.0

nodes = np.loadtxt(sys.argv[1])
lon, lat, vs30 = nodes[:, 0], nodes[:, 1], nodes[:, 2]
cat = pd.read_csv(sys.argv[2])
gcmt = pd.read_csv(sys.argv[3])

t_cat = (pd.to_datetime(cat.time) - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy()
cat["rake"] = DEFAULT_RAKE
for _, m in gcmt.iterrows():
    d = kernel.epi_dist(m.lon, m.lat, cat.lon.to_numpy(), cat.lat.to_numpy())
    day = (pd.Timestamp(m.date) - pd.Timestamp("1970-01-01")).total_seconds()
    k = np.where((np.abs(t_cat - day) < 86400) & (d < 100) & (np.abs(cat.mw - m.mw) < 0.6))[0]
    if k.size:
        cat.loc[k[np.argmin(d[k])], "rake"] = m.rake1
print("shallow events with a GCMT rake:", int(((cat.rake != DEFAULT_RAKE) & (cat["pop"] == "shallow")).sum()))

counts = {}
for pop, models in MODELS.items():
    sub = cat[cat["pop"] == pop]
    peak = {imt: np.zeros(lon.size) for imt in THRESH}
    for imt, thrs in THRESH.items():
        for thr in thrs:
            counts[(pop, imt, thr)] = np.zeros(lon.size)
    for gsim in models:
        imts = [i for i in THRESH if not (i == "PGV" and isinstance(gsim, AbrahamsonEtAl2015SSlab))]
        kernel.GSIM[pop] = gsim
        kernel.IMTS[:] = imts
        for ev in sub.itertuples():
            y = kernel.predict_event(dict(lon=ev.lon, lat=ev.lat, depth=ev.depth, mw=ev.mw, rake=ev.rake,
                                           population=pop), lon, lat, vs30)
            for j, imt in enumerate(imts):
                peak[imt] = np.maximum(peak[imt], y[j])
                for thr in THRESH[imt]:
                    counts[(pop, imt, thr)] += (y[j] >= thr)
    for imt in THRESH:
        np.savetxt(f"peak_{pop}_{imt.replace('(', '').replace(')', '').replace('.', '')}.txt", peak[imt], fmt="%.4g")
        print(pop, imt, "largest median over all events and models:", round(float(peak[imt].max()), 4))
    for imt, thrs in THRESH.items():
        n_models = 1 if (pop == "deep" and imt == "PGV") else 2
        for thr in thrs:
            c = counts[(pop, imt, thr)] / n_models
            tag = imt.replace("(", "").replace(")", "").replace(".", "")
            np.savetxt(f"counts_{pop}_{tag}_{thr:g}.txt", c, fmt="%.1f")
            print(pop, imt, thr, "max", c.max(), "nodes>0", int((c > 0).sum()))
