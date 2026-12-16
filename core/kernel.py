# median spectral kernel
import numpy as np
from openquake.hazardlib.contexts import simple_cmaker
from openquake.hazardlib.gsim.boore_2014 import BooreEtAl2014
from openquake.hazardlib.gsim.parker_2020 import ParkerEtAl2020SSlab

IMTS = ["PGA", "PGV", "SA(1.0)"]
GSIM = {"shallow": BooreEtAl2014(), "deep": ParkerEtAl2020SSlab()}
R_EARTH = 6371.0


def epi_dist(lon0, lat0, lon, lat):
    p0, p1 = np.radians(lat0), np.radians(lat)
    dlat, dlon = p1 - p0, np.radians(lon - lon0)
    a = np.sin(dlat / 2) ** 2 + np.cos(p0) * np.cos(p1) * np.sin(dlon / 2) ** 2
    return 2.0 * R_EARTH * np.arcsin(np.sqrt(a))


def predict_event(ev, lon, lat, vs30):
    gsim = GSIM[ev["population"]]
    cm = simple_cmaker([gsim], IMTS, mags=["%.2f" % ev["mw"]])
    ctx = cm.new_ctx(lon.size)
    repi = epi_dist(ev["lon"], ev["lat"], lon, lat)
    rhypo = np.hypot(repi, ev["depth"])
    ctx.mag = ev["mw"]
    names = ctx.dtype.names
    for key, val in (("rjb", repi), ("repi", repi), ("rx", repi),
                     ("rrup", rhypo), ("rhypo", rhypo)):
        if key in names:
            ctx[key] = val
    ctx.vs30 = vs30
    for key, val in (("rake", ev["rake"]), ("hypo_depth", ev["depth"])):
        if key in names:
            ctx[key] = val
    mean = cm.get_mean_stds([ctx])[0]
    return np.exp(mean[0])


def count_exceedances(catalogue, lon, lat, vs30, y_k):
    thr = np.asarray(y_k)[:, None]
    counts = {p: np.zeros((len(IMTS), lon.size), int) for p in GSIM}
    for ev in catalogue:
        y = predict_event(ev, lon, lat, vs30)
        counts[ev["population"]] += (y >= thr).astype(int)
    return counts


if __name__ == "__main__":
    lon = np.array([71.67, 72.34, 71.78])
    lat = np.array([41.00, 40.78, 40.39])
    vs30 = np.full(3, 350.0)
    cat = [dict(lon=71.41, lat=40.08, depth=10.0, mw=6.1, rake=90.0, population="shallow"),
           dict(lon=70.70, lat=36.50, depth=200.0, mw=7.5, rake=90.0, population="deep")]
    print(count_exceedances(cat, lon, lat, vs30, [0.05, 5.0, 0.02]))
