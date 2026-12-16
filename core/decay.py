# spectral decay
import warnings

import numpy as np
import pandas as pd
from openquake.hazardlib.contexts import simple_cmaker
from openquake.hazardlib.gsim.abrahamson_2015 import AbrahamsonEtAl2015SSlab
from openquake.hazardlib.gsim.boore_2014 import BooreEtAl2014
from openquake.hazardlib.gsim.chiou_youngs_2014 import ChiouYoungs2014
from openquake.hazardlib.gsim.parker_2020 import ParkerEtAl2020SSlab

warnings.filterwarnings("ignore")
IMTS = ["PGA", "SA(1.0)"]
VS30 = 300.0
SCENARIOS = {
    "shallow_M6.0": dict(mw=6.0, depth=10.0, rake=82.0, models=[BooreEtAl2014(), ChiouYoungs2014()]),
    "deep_M7.0": dict(mw=7.0, depth=200.0, rake=90.0, models=[ParkerEtAl2020SSlab(), AbrahamsonEtAl2015SSlab()]),
    "deep_M7.5": dict(mw=7.5, depth=200.0, rake=90.0, models=[ParkerEtAl2020SSlab(), AbrahamsonEtAl2015SSlab()]),
}

rows = []
for name, sc in SCENARIOS.items():
    rhypo = np.geomspace(max(sc["depth"], 5.0), 700.0, 120)
    repi = np.sqrt(np.maximum(rhypo**2 - sc["depth"] ** 2, 0.0))
    for gsim in sc["models"]:
        cm = simple_cmaker([gsim], IMTS, mags=["%.2f" % sc["mw"]])
        ctx = cm.new_ctx(rhypo.size)
        ctx.mag = sc["mw"]
        names = ctx.dtype.names
        for key, val in (("rjb", repi), ("repi", repi), ("rx", repi), ("rrup", rhypo), ("rhypo", rhypo)):
            if key in names:
                ctx[key] = val
        ctx.vs30 = VS30
        for key, val in (("rake", sc["rake"]), ("hypo_depth", sc["depth"])):
            if key in names:
                ctx[key] = val
        mean, sig, _, _ = cm.get_mean_stds([ctx])
        for j, imt in enumerate(IMTS):
            for r, m, s in zip(rhypo, mean[0, j], sig[0, j]):
                rows.append((name, type(gsim).__name__, imt, r, np.exp(m), s))

df = pd.DataFrame(rows, columns=["scenario", "model", "imt", "rhypo_km", "median_g", "sigma_ln"])
df.to_csv("attenuation_curves.csv", index=False, float_format="%.5g")

cities = {"N3": np.hypot(410, 200), "N2": np.hypot(460, 200), "N1": np.hypot(477, 200)}
for (sc, imt), g in df.groupby(["scenario", "imt"]):
    lnm = g.groupby("rhypo_km").median_g.apply(lambda v: np.exp(np.log(v).mean()))
    out = {c: float(np.interp(d, lnm.index, lnm.values)) for c, d in cities.items()}
    near = float(np.interp(20.0, lnm.index, lnm.values)) if sc.startswith("shallow") else np.nan
    print(sc, imt, {k: round(v, 4) for k, v in out.items()}, "at 20 km:", round(near, 4))
print({c: round(d) for c, d in cities.items()})
