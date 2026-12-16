# FDSN ingestion
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

out = sys.argv[1] if len(sys.argv) > 1 else "raw"
os.makedirs(out, exist_ok=True)
Q = "minlongitude=66.5&maxlongitude=76.5&minlatitude=35&maxlatitude=43.5&minmagnitude=4.0"
USGS = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&orderby=time-asc&limit=20000&" + Q
ISC = "https://www.isc.ac.uk/fdsnws/event/1/query?format=text&limit=20000&" + Q
JOBS = [(f"{USGS}&starttime=1900-01-01&endtime=1990-01-01", "comcat_0.csv"),
        (f"{USGS}&starttime=1990-01-01&endtime=2010-01-01", "comcat_1.csv"),
        (f"{USGS}&starttime=2010-01-01&endtime=2026-01-01", "comcat_2.csv"),
        (f"{ISC}&starttime=1964-01-01&endtime=1990-01-01", "isc_0.txt"),
        (f"{ISC}&starttime=1990-01-01&endtime=2010-01-01", "isc_1.txt"),
        (f"{ISC}&starttime=2010-01-01&endtime=2026-01-01", "isc_2.txt")]


def fetch(job, tries=4):
    url, fn = job
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=250) as r:
                data = r.read()
            break
        except urllib.error.HTTPError as err:
            if err.code != 429 or k == tries - 1:
                raise
            time.sleep(20)
    open(os.path.join(out, fn), "wb").write(data)
    return fn, data.count(b"\n")


with ThreadPoolExecutor(3) as ex:
    for fn, n in ex.map(fetch, JOBS[:3]):
        print(fn, n, "lines")
for job in JOBS[3:]:
    print(*fetch(job), "lines")
