# epicentral median vs macroseismic I0
import sys
import warnings

import numpy as np
import pandas as pd
from openquake.hazardlib.gsim.chiou_youngs_2014 import ChiouYoungs2014

import kernel

warnings.filterwarnings("ignore")
I0 = {"1924-07-12T15": "VIII", "1927-08-12T10": "VIII", "1942-01-18T16": "VIII", "1947-06-02T06": "VII-VIII",
      "1977-04-21T10": "VII", "1982-05-06T15": "VIII", "1984-02-17T23": "VIII", "1988-12-21T08": "VI-VII",
      "1992-05-15T08": "VIII", "2008-01-01T06": "VIII", "2011-07-19T19": "VIII"}
MSK = [(0.025, "V"), (0.05, "VI"), (0.1, "VII"), (0.2, "VIII"), (0.4, "IX"), (np.inf, "X")]

node = np.loadtxt(sys.argv[1])
cat = pd.read_csv(sys.argv[2])
kernel.IMTS[:] = ["PGA"]
rows = []
for key, obs in I0.items():
    e = cat[cat["time"].str.startswith(key) & cat["lon"].between(69.5, 74) & cat["lat"].between(39.5, 42)]
    e = e.loc[e["mw"].idxmax()]
    k = kernel.epi_dist(e.lon, e.lat, node[:, 0], node[:, 1]).argmin()
    ln = []
    for g in (kernel.BooreEtAl2014(), ChiouYoungs2014()):
        kernel.GSIM["shallow"] = g
        ev = dict(lon=e.lon, lat=e.lat, depth=e.depth, mw=e.mw, rake=82.0, population="shallow")
        ln.append(np.log(kernel.predict_event(ev, np.r_[e.lon], np.r_[e.lat], np.r_[node[k, 2]])[0, 0]))
    pga = float(np.exp(np.mean(ln)))
    rows.append((key[:10], e.mw, e.depth, round(pga, 2), next(i for t, i in MSK if pga < t), obs))
out = pd.DataFrame(rows, columns=["date", "mw", "depth_km", "pga_g", "I_pred", "I_obs"])
out.to_csv("epicentral.csv", index=False)
print(out.to_string(index=False))
