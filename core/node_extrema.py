# nodal supremum
import warnings
import numpy as np, pandas as pd
from openquake.hazardlib.gsim.abrahamson_2015 import AbrahamsonEtAl2015SSlab
from openquake.hazardlib.gsim.chiou_youngs_2014 import ChiouYoungs2014
import kernel
warnings.filterwarnings("ignore")
nodes = np.loadtxt("vs30_nodes.xyz")
cities = {"N1": (71.67, 41.01), "N2": (72.34, 40.78), "N3": (71.79, 40.39),
          "N4": (70.94, 40.53), "N5": (71.72, 40.47)}
idx = [int((42.0 - la) / 0.05) * 90 + int((lo - 69.5) / 0.05) for lo, la in cities.values()]
lon, lat, vs30 = nodes[idx, 0], nodes[idx, 1], nodes[idx, 2]
cat = pd.read_csv("hypocentres_pop.csv")
cat["rake"] = 82.0
MODELS = {"shallow": [kernel.BooreEtAl2014(), ChiouYoungs2014()],
          "deep": [kernel.ParkerEtAl2020SSlab(), AbrahamsonEtAl2015SSlab()]}
kernel.IMTS[:] = ["PGA"]
for pop, models in MODELS.items():
    sub = cat[cat["pop"] == pop].reset_index(drop=True)
    Y = np.ones((len(sub), len(idx)))
    for g in models:
        kernel.GSIM[pop] = g
        for k, ev in enumerate(sub.itertuples()):
            y = kernel.predict_event(dict(lon=ev.lon, lat=ev.lat, depth=ev.depth, mw=ev.mw, rake=ev.rake,
                                           population=pop), lon, lat, vs30)
            Y[k] *= np.sqrt(y[0])
    for j, nm in enumerate(cities):
        k = Y[:, j].argmax(); e = sub.iloc[k]
        print(pop, nm, f"{Y[k, j]:.3f}", str(e.time)[:10], f"Mw{e.mw:.1f}", f"{e.lat:.2f}N {e.lon:.2f}E h{e.depth:.0f}")
