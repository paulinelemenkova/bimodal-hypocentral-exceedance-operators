# Mc, b, GFT
import sys

import numpy as np
import pandas as pd

from hypocentral import b_value_aki
cat = pd.read_csv(sys.argv[1])
mc = pd.read_csv(sys.argv[2])
year = cat["time"].str[:4].astype(int)


def gft(mw, mc, b, dm=0.1):
    m = mw[mw >= mc - dm / 2]
    edge = np.arange(mc - dm / 2, m.max() + dm, dm)
    obs = np.array([(m >= x).sum() for x in edge])
    syn = m.size * 10 ** (-b * (edge - edge[0]))
    return 100 - 100 * np.abs(obs - syn).sum() / obs.sum()


rows = []
for pop in ("shallow", "deep"):
    for y0, y1 in ((1900, 1963), (1964, 2025), (1996, 2025)):
        m = mc.loc[(mc["pop"] == pop) & (mc["y0"] >= y0) & (mc["y1"] <= y1), "mc"].max()
        if np.isnan(m):
            rows.append((pop, y0, y1) + (np.nan,) * 5)
            continue
        mw = cat.loc[(cat["pop"] == pop) & year.between(y0, y1), "mw"].to_numpy()
        b, sd, n = b_value_aki(mw, m)
        rows.append((pop, y0, y1, m, round(b, 2), round(sd, 2), round(n / (y1 - y0 + 1), 2), round(gft(mw, m, b), 1)))
out = pd.DataFrame(rows, columns=["population", "y0", "y1", "mc", "b", "b_sd", "rate_per_year", "gft"])
out.to_csv("completeness.csv", index=False)
print(out.to_string(index=False))
