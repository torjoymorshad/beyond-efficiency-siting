"""Free-cooling hours per region from KMA ASOS hourly observations.

Download hourly temperature for each station (data.kma.go.kr > 기상관측 >
지상 > 종관기상관측(ASOS) > 시간자료) for the same years (e.g., 2016–2025) and
save the CSVs in data/regions/kma/. Files are usually cp949-encoded with
columns 지점, 지점명, 일시, 기온(°C).

Output: results/free_cooling_hours.csv (mean annual hours with T <= threshold
for thresholds 15/18/21 °C) and fills free_cooling_hours in indicators.csv
using the 18 °C default (ASHRAE-recommended inlet lower bound).
"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from lib.io import path

frames = []
for f in glob.glob(path("data/regions/kma/*.csv")):
    for enc in ("cp949", "utf-8-sig"):
        try:
            frames.append(pd.read_csv(f, encoding=enc)); break
        except UnicodeDecodeError:
            continue
d = pd.concat(frames).rename(columns={"지점": "station", "일시": "time", "기온(°C)": "T"})
d["time"] = pd.to_datetime(d.time); d["year"] = d.time.dt.year
d = d.dropna(subset=["T"])
cov = d.groupby(["station", "year"]).size()
good = cov[cov >= 0.9 * 8760].index          # keep station-years with >=90% hours
d = d.set_index(["station", "year"]).loc[good].reset_index()
out = []
for th in (15, 18, 21):
    h = d[d["T"] <= th].groupby(["station", "year"]).size().groupby("station").mean()
    out.append(h.rename(f"hours_le_{th}C"))
res = pd.concat(out, axis=1).round(0)
res["years_used"] = d.groupby("station").year.nunique()
res.to_csv(path("results/free_cooling_hours.csv"))
print(res)
ind_f = path("data/regions/indicators.csv")
if os.path.exists(ind_f):
    ind = pd.read_csv(ind_f, encoding="utf-8-sig")
    ind["free_cooling_hours"] = ind.kma_station_id.map(res["hours_le_18C"])
    ind["kma_years"] = ind.kma_station_id.map(res["years_used"])
    ind.to_csv(ind_f, index=False, encoding="utf-8-sig"); print("updated", ind_f)
