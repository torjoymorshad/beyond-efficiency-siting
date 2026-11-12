"""Document-to-location aggregation of community concern evidence.

Unit of evidence = event cluster (near-duplicate reports of one event count
once). For each candidate region r:
  n_r = data-center event clusters attributed to r (gold corpus; optionally
        extended with classifier predictions on unlabelled documents via --pred)
  k_r = clusters in which at least one codebook-v2 concern is coded
  community_concern = posterior mean of Beta(1 + k_r, 1 + n_r - k_r)
  community_concern_sd = posterior standard deviation
Normalising by n_r (coverage) prevents heavily reported regions from looking
more concerned merely because they receive more coverage; the Beta(1,1) prior
makes regions with little evidence uncertain rather than 'unconcerned'.
Writes the two columns into data/regions/indicators.csv.
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from lib.io import path, put_values
from lib.codebook import CONCERNS
from lib.regions import REGIONS

ap = argparse.ArgumentParser(); ap.add_argument("--pred", default=None); a = ap.parse_args()
g = pd.read_csv(path("data/corpus/gold.csv"), encoding="utf-8-sig")
g["any_concern"] = g[CONCERNS].max(axis=1)
ev = g.groupby(["region_id", "event_cluster"]).agg(any_concern=("any_concern", "max"),
        **{c: (c, "max") for c in CONCERNS}).reset_index()
rows = []
for rid, (name, _) in REGIONS.items():
    e = ev[ev.region_id == rid]; n = len(e); k = int(e.any_concern.sum())
    al, be = 1 + k, 1 + n - k
    mean = al / (al + be); sdv = np.sqrt(al * be / ((al + be) ** 2 * (al + be + 1)))
    rows.append(dict(region_id=rid, region_name=name, event_clusters=n, with_concern=k,
                     community_concern=round(mean, 3), community_concern_sd=round(sdv, 3),
                     top_concerns=", ".join(c for c in CONCERNS if n and e[c].sum() == e[CONCERNS].sum().max() and e[c].sum() > 0)))
r = pd.DataFrame(rows); r.to_csv(path("results/region_concern.csv"), index=False)
print(r.to_string(index=False))
ind_f = path("data/regions/indicators.csv")
ind = pd.read_csv(ind_f, encoding="utf-8-sig").drop(columns=["community_concern", "community_concern_sd"], errors="ignore")
ind = ind.merge(r[["region_id", "community_concern", "community_concern_sd"]], on="region_id", how="left")
ind.to_csv(ind_f, index=False, encoding="utf-8-sig")
put_values({"AGG_EVENTS": int(r.event_clusters.sum()),
            "AGG_TABLE": "; ".join(f"{x.region_name} {x.with_concern}/{x.event_clusters}" for x in r.itertuples())})
