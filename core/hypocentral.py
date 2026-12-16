# catalogue primitives
import numpy as np
import pandas as pd

PRIORITY = {"ISC-GEM": 0, "ISC": 1, "ComCat": 2}
EPOCH = pd.Timestamp("1970-01-01", tz="UTC")


def merge_catalogues(frames, dt_max=16.0, dr_max=50.0):
    cat = pd.concat(frames, ignore_index=True)
    cat["time"] = pd.to_datetime(cat["time"], utc=True)
    cat["rank"] = cat["source"].map(PRIORITY)
    cat = cat.sort_values(["time", "rank"]).reset_index(drop=True)
    t = (cat["time"] - EPOCH).dt.total_seconds().to_numpy()
    lon, lat = np.radians(cat["lon"].to_numpy()), np.radians(cat["lat"].to_numpy())
    keep = np.ones(len(cat), bool)
    for i in range(len(cat)):
        if not keep[i]:
            continue
        j = i + 1
        while j < len(cat) and t[j] - t[i] <= dt_max:
            d = 6371.0 * np.arccos(np.clip(
                np.sin(lat[i]) * np.sin(lat[j])
                + np.cos(lat[i]) * np.cos(lat[j]) * np.cos(lon[j] - lon[i]), -1, 1))
            if keep[j] and d <= dr_max:
                if cat.at[j, "rank"] < cat.at[i, "rank"]:
                    keep[i] = False
                    break
                keep[j] = False
            j += 1
    return cat[keep].drop(columns="rank").reset_index(drop=True)


def to_mw(mag, magtype):
    mag, magtype = np.asarray(mag, float), np.asarray(magtype).astype(str)
    mw = mag.copy()
    mb = np.char.lower(magtype) == "mb"
    ms = np.char.lower(magtype) == "ms"
    mw[mb] = 0.85 * mag[mb] + 1.03
    lo, hi = ms & (mag <= 6.1), ms & (mag > 6.1)
    mw[lo] = 0.67 * mag[lo] + 2.07
    mw[hi] = 0.99 * mag[hi] + 0.08
    return mw


def mc_maxc(mw, dm=0.1, correction=0.2):
    bins = np.arange(np.floor(mw.min() / dm) * dm, mw.max() + dm, dm)
    hist, edges = np.histogram(mw, bins=bins)
    return edges[np.argmax(hist)] + correction


def b_value_aki(mw, mc, dm=0.1):
    m = mw[mw >= mc - dm / 2]
    b = np.log10(np.e) / (m.mean() - (mc - dm / 2))
    sd = 2.3 * b ** 2 * np.sqrt(((m - m.mean()) ** 2).sum() / (m.size * (m.size - 1)))
    return b, sd, m.size


def gk_windows(mw):
    r = 10 ** (0.1238 * mw + 0.983)
    t = np.where(mw >= 6.5, 10 ** (0.032 * mw + 2.7389), 10 ** (0.5409 * mw - 0.547))
    return r, t


def decluster_gk(cat):
    cat = cat.sort_values("mw", ascending=False).reset_index(drop=True)
    t = (cat["time"] - EPOCH).dt.total_seconds().to_numpy() / 86400.0
    lon, lat = np.radians(cat["lon"]), np.radians(cat["lat"])
    r, tw = gk_windows(cat["mw"].to_numpy())
    main = np.ones(len(cat), bool)
    for i in range(len(cat)):
        if not main[i]:
            continue
        d = 6371.0 * np.arccos(np.clip(np.sin(lat[i]) * np.sin(lat)
                                       + np.cos(lat[i]) * np.cos(lat) * np.cos(lon - lon[i]), -1, 1))
        dep = (d <= r[i]) & (np.abs(t - t[i]) <= tw[i])
        dep[i] = False
        main[dep] = False
    cat["mainshock"] = main
    return cat.sort_values("time").reset_index(drop=True)


def classify(depth, dist_to_slab, z_shallow=50.0, z_deep=70.0, d_slab=50.0):
    depth, dist_to_slab = np.asarray(depth), np.asarray(dist_to_slab)
    pop = np.where(depth < z_shallow, "shallow", "deep")
    mid = (depth >= z_shallow) & (depth <= z_deep)
    pop[mid] = np.where(dist_to_slab[mid] <= d_slab, "deep", "shallow")
    return pop


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    a = pd.DataFrame(dict(time=["2011-07-19T19:35:44Z", "2015-10-26T09:09:42Z"], lon=[71.41, 70.37],
                          lat=[40.08, 36.52], depth=[10, 231], mag=[6.1, 7.5], magtype=["Mw", "Mw"], source="ISC-GEM"))
    b = a.copy(); b["source"] = "ComCat"; b["time"] = ["2011-07-19T19:35:46Z", "2015-10-26T09:09:43Z"]
    m = merge_catalogues([a, b]); print(m[["source", "mag"]])
    mw = 4 + rng.exponential(1 / np.log(10), 2000)
    mc = mc_maxc(mw); print("Mc", mc, "b", b_value_aki(mw, mc))
    cat = pd.DataFrame(dict(time=pd.to_datetime(["2011-07-19", "2011-07-20", "2012-01-01"], utc=True),
                            lon=[71.41, 71.45, 73.0], lat=[40.08, 40.1, 41.0], mw=[6.1, 4.2, 5.0]))
    print(decluster_gk(cat)[["mw", "mainshock"]])
    print(classify([10, 60, 60, 200], [300, 20, 200, 10]))
