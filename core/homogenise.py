# Mw homogenisation
import sys
import glob
import numpy as np
import pandas as pd
from hypocentral import merge_catalogues, to_mw

raw = sys.argv[1]
cc = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{raw}/comcat_*.csv"))], ignore_index=True)
cc = cc[cc["type"] == "earthquake"]
cc = pd.DataFrame(dict(time=cc["time"], lon=cc["longitude"], lat=cc["latitude"], depth=cc["depth"],
                       mag=cc["mag"], magtype=cc["magType"].fillna("m"),
                       source=np.where(cc["net"].str.startswith("iscgem"), "ISC-GEM", "ComCat")))
isc = pd.concat([pd.read_csv(f, sep="|", comment=None) for f in sorted(glob.glob(f"{raw}/isc_*.txt"))],
                ignore_index=True)
isc.columns = [c.strip("#").strip() for c in isc.columns]
isc = isc[isc["EventType"].str.contains("earthquake", na=False)]
isc = pd.DataFrame(dict(time=isc["Time"] + "Z", lon=isc["Longitude"], lat=isc["Latitude"], depth=isc["Depth/km"],
                        mag=isc["Magnitude"], magtype=isc["MagType"].fillna("m"), source="ISC"))
cat = merge_catalogues([cc, isc])
mt = cat["magtype"].str.lower().str.replace(r"[^a-z]", "", regex=True)
mt = np.where(mt.str.startswith("mw"), "mw", np.where(mt.str.startswith("mb"), "mb",
              np.where(mt.str.startswith("ms"), "ms", mt)))
cat["mw"] = np.round(to_mw(cat["mag"].to_numpy(), mt), 2)
cat["depth"] = cat["depth"].fillna(10.0)
cat = cat[(cat["mw"] >= 4.0) & cat["time"].dt.year.between(1900, 2025)].sort_values("time")
cat["time"] = cat["time"].dt.strftime("%Y-%m-%dT%H:%M:%S")
cat[["time", "lon", "lat", "depth", "mw", "source"]].to_csv("hypocentres.csv", index=False, float_format="%.3f")
print(len(cat), cat["source"].value_counts().to_dict())
print("depth>=70:", (cat.depth >= 70).sum(), "Mw>=6:", (cat.mw >= 6).sum(), "max", cat.mw.max())
