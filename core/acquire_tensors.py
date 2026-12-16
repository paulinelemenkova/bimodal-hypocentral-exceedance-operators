# CMT ingestion; P-T-B taxonomy
import re
import sys
import urllib.request

import numpy as np
import pandas as pd

BOX = dict(llat=39.0, ulat=42.5, llon=69.0, ulon=74.5)
URL = ("https://www.globalcmt.org/cgi-bin/globalcmt-cgi-bin/CMT5/form?itype=ymd&yr=1976&mo=1&day=1"
       "&otype=ymd&oyr=2025&omo=12&oday=31&jyr=1976&jday=1&ojyr=1976&ojday=1&nday=1"
       "&lmw=0&umw=10&lms=0&ums=10&lmb=0&umb=10&llat={llat}&ulat={ulat}&llon={llon}&ulon={ulon}"
       "&lhd=0&uhd=700&lts=-9999&uts=9999&lpe1=0&upe1=90&lpe2=0&upe2=90&list={lst}")


def fetch(lst):
    req = urllib.request.Request(URL.format(lst=lst, **BOX), headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=120).read().decode("latin1")
    block = re.findall(r"<pre>(.*?)</pre>", html, re.S)[-1]
    return [ln.split() for ln in block.splitlines() if ln.strip()]


def event_date(name):
    m = re.match(r"^[A-Z]?(\d{4})(\d{2})(\d{2})\d{4}[A-Z]$", name)
    if m:
        return f"{m[1]}-{m[2]}-{m[3]}"
    m = re.match(r"^(\d{2})(\d{2})(\d{2})[A-Z]$", name)
    century = "19" if int(m[3]) >= 76 else "20"
    return f"{century}{m[3]}-{m[1]}-{m[2]}"


def axes(strike, dip, rake):
    f, d, r = np.radians(strike), np.radians(dip), np.radians(rake)
    n = np.stack([-np.sin(d) * np.sin(f), np.sin(d) * np.cos(f), -np.cos(d)], -1)
    s = np.stack([np.cos(r) * np.cos(f) + np.sin(r) * np.cos(d) * np.sin(f),
                  np.cos(r) * np.sin(f) - np.sin(r) * np.cos(d) * np.cos(f),
                  -np.sin(r) * np.sin(d)], -1)
    out = {}
    for k, v in (("t", (n + s) / np.sqrt(2)), ("p", (n - s) / np.sqrt(2)), ("b", np.cross(n, s))):
        v = np.where(v[:, 2:3] < 0, -v, v)
        out[k + "pl"] = np.degrees(np.arcsin(np.clip(v[:, 2], -1, 1)))
        out[k + "az"] = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360
    return out


planes = pd.DataFrame([r[:11] for r in fetch(2) if len(r) == 11],
                      columns="lon lat str1 dip1 rake1 str2 dip2 rake2 sc iexp name".split())
table = pd.DataFrame([r[:8] for r in fetch(3) if len(r) == 14],
                     columns="short lat_c lon_c depth tshift hdur mw expo".split())
assert len(planes) == len(table) and (planes.lat.values == table.lat_c.values).all()
cat = pd.concat([planes, table[["depth", "mw"]]], axis=1)
for c in "lon lat str1 dip1 rake1 depth mw".split():
    cat[c] = cat[c].astype(float)
cat["date"] = cat["name"].map(event_date)
cat = cat.assign(**axes(cat.str1.values, cat.dip1.values, cat.rake1.values))
cat["style"] = np.select([cat.tpl > 50, cat.ppl > 60, cat.bpl > 60], ["thrust", "normal", "strike-slip"],
                         "oblique")
cols = "date name lon lat depth str1 dip1 rake1 mw style paz ppl taz tpl bpl".split()
out = sys.argv[1] if len(sys.argv) > 1 else "gcmt.csv"
cat[cols].sort_values("date").to_csv(out, index=False, float_format="%.2f")
print(len(cat), "GCMT solutions;", cat["style"].value_counts().to_dict())
