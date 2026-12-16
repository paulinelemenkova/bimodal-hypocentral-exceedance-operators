# N_k-weighted exposure
import numpy as np
import pandas as pd

F = ""
popc = np.loadtxt("pop_cells.txt")
pop, pid = popc[:, 0], popc[:, 1].astype(int)
names = ["outside"] + open("prov_names.txt").read().split("\n")[:-1]
c = {k: np.loadtxt(F + f"counts_{k}.txt") for k in
     ("shallow_PGA_0.02", "deep_PGA_0.02", "shallow_PGA_0.1", "shallow_PGA_0.05", "deep_PGA_0.01")}
peak_sh = np.loadtxt(F + "peak_shallow_PGA.txt")
peak_dp = np.loadtxt(F + "peak_deep_PGA.txt")

cases = {"sh01": c["shallow_PGA_0.1"], "dp002": c["deep_PGA_0.02"], "sh002": c["shallow_PGA_0.02"]}
rows = []
for k in np.unique(pid):
    m = pid == k
    p = pop[m].sum()
    if p < 2e5:
        continue
    r = dict(province=names[k], pop_M=p / 1e6)
    for tag, n in cases.items():
        r[f"{tag}_M"] = pop[m & (n >= 1)].sum() / 1e6
        r[f"{tag}_pw"] = (pop[m] * n[m]).sum() / p
    rows.append(r)
df = pd.DataFrame(rows).sort_values("pop_M", ascending=False)
df.to_csv("exposure_by_province.csv", index=False, float_format="%.3f")

NODES = {"N1": (71.67, 41.00), "N2": (72.34, 40.78), "N3": (71.79, 40.39)}
core = np.isin(pid, [pid[int((42.0 - la) / 0.05) * 90 + int((lo - 69.5) / 0.05)] for lo, la in NODES.values()])
with open("exposure_summary.txt", "w") as fh:
    for lab, m in (("domain", np.ones_like(pop, bool)), ("core", core)):
        p = pop[m].sum()
        fh.write(f"{lab}: {p/1e6:.2f} M\n")
        for tag, n in cases.items():
            for t in (1, 2, 5):
                fh.write(f"  {tag} N>={t}: {pop[m & (n >= t)].sum()/1e6:.2f} M ({100*pop[m & (n >= t)].sum()/p:.0f}%)\n")
            fh.write(f"  {tag} pop-weighted mean N: {(pop[m]*n[m]).sum()/p:.2f}\n")
        fh.write(f"  deep PGA>=0.01 N>=1: {100*pop[m & (c['deep_PGA_0.01'] >= 1)].sum()/p:.0f}%\n")
        fh.write(f"  peak deep PGA pop-weighted mean {(pop[m]*peak_dp[m]).sum()/p:.3f} g\n")

cities = {"N1": (71.67, 41.00), "N2": (72.34, 40.78), "N3": (71.79, 40.39),
          "N4": (70.94, 40.53), "N5": (71.72, 40.47)}
with open("city_table.txt", "w") as fh:
    for nm, (lo, la) in cities.items():
        i = int((42.0 - la) / 0.05) * 90 + int((lo - 69.5) / 0.05)
        fh.write(f"{nm} {c['shallow_PGA_0.02'][i]:.1f} {c['deep_PGA_0.02'][i]:.1f} {c['shallow_PGA_0.1'][i]:.1f} "
                 f"{peak_sh[i]:.3f} {peak_dp[i]:.3f}\n")
print(open("exposure_summary.txt").read())
print(df.to_string(index=False))
print(open("city_table.txt").read())
