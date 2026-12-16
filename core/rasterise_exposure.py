# demographic raster
import glob
import io
import json
import urllib.request
import zipfile

import numpy as np
import rasterio
from rasterio import features
from rasterio.merge import merge

W, E, S, N, D = 69.5, 74.0, 39.5, 42.0, 0.05
GHSL = ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/"
        "GHS_POP_E2020_GLOBE_R2023A_4326_30ss/V1-0/tiles/GHS_POP_E2020_GLOBE_R2023A_4326_30ss_V1_0_{}.zip")

srcs = []
for tile in ("R5_C25", "R5_C26"):
    with urllib.request.urlopen(GHSL.format(tile), timeout=120) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    name = [n for n in z.namelist() if n.endswith(".tif")][0]
    open(name, "wb").write(z.read(name))
    srcs.append(rasterio.open(name))
mosaic, tr = merge(srcs, bounds=(W, S, E, N))
pop = mosaic[0].astype("float64")
pop[pop < 0] = 0.0
ny, nx = pop.shape
prof = srcs[0].profile.copy()
prof.update(height=ny, width=nx, transform=tr, dtype="float32", compress="deflate", nodata=None)
with rasterio.open("pop_30s.tif", "w", **prof) as dst:
    dst.write(pop.astype("float32"), 1)

lon_c = tr.c + (np.arange(nx) + 0.5) * tr.a
lat_c = tr.f + (np.arange(ny) + 0.5) * tr.e
ci = np.clip(((lon_c - W) / D).astype(int), 0, 89)
ri = np.clip(((N - lat_c) / D).astype(int), 0, 49)
cell = ri[:, None] * 90 + ci[None, :]

shapes, names = [], []
for src in sorted(glob.glob("adm1_*.geojson")):
    for f in json.load(open(src))["features"]:
        names.append(f"P{len(names) + 1}")
        shapes.append((f["geometry"], len(names)))
prov = features.rasterize(shapes, out_shape=(ny, nx), transform=tr, fill=0, dtype="int32")

cell_pop = np.bincount(cell.ravel(), weights=pop.ravel(), minlength=4500)
pv = np.zeros((4500, len(names) + 1))
np.add.at(pv, (cell.ravel(), prov.ravel()), pop.ravel() + 1e-6)
np.savetxt("pop_cells.txt", np.c_[cell_pop, pv.argmax(1)], fmt="%.1f %d")
open("prov_names.txt", "w").write("\n".join(names) + "\n")
pp = np.bincount(prov.ravel(), weights=pop.ravel(), minlength=len(names) + 1)
with open("prov_pop.txt", "w") as fh:
    for k in np.argsort(-pp):
        if pp[k] > 1e4:
            fh.write(f"{k}\t{'outside' if k == 0 else names[k-1]}\t{pp[k]:.0f}\n")
print(open("prov_pop.txt").read(), "total", round(pop.sum()))
