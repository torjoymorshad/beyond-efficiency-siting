"""Build the Korean data-center concern corpus from raw exports.

Accepted inputs in data/corpus/raw/:
  * BigKinds (bigkinds.or.kr) Excel exports (*.xlsx) — news articles
  * CSV files with columns: doc_id,date,source,doc_type,title,text,url
    (use for council minutes, petitions, civil complaints, press releases)

Pipeline: normalise -> keep data-center-relevant docs -> exact de-dup ->
near-duplicate event clustering (char 3-gram cosine >= 0.80 within 14 days)
-> region attribution -> dispute assignment -> data/corpus/corpus.csv
Full article text is NOT redistributed; the public release keeps metadata,
URL and the BigKinds 200-character lede only (see README, Copyright).
"""
import sys, os, glob, re, hashlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from lib.io import path, put_values
from lib.regions import REGIONS, SITES, DC_TERMS

COLMAP = {  # BigKinds column names -> internal
    "뉴스 식별자": "doc_id", "일자": "date", "언론사": "source", "제목": "title",
    "본문": "text", "URL": "url", "위치": "bk_location",
}


def load():
    frames = []
    for f in glob.glob(path("data/corpus/raw/*.xlsx")):
        d = pd.read_excel(f).rename(columns=COLMAP)
        d["doc_type"] = "news"
        frames.append(d)
    for f in glob.glob(path("data/corpus/raw/*.csv")):
        frames.append(pd.read_csv(f, encoding="utf-8-sig"))
    if not frames:
        sys.exit("No raw files in data/corpus/raw/ — see README §Corpus collection.")
    d = pd.concat(frames, ignore_index=True)
    for c in ["doc_id", "date", "source", "doc_type", "title", "text", "url"]:
        if c not in d:
            d[c] = ""
    d["date"] = pd.to_datetime(d["date"].astype(str).str[:10], errors="coerce")
    d["title"] = d["title"].fillna("").astype(str).str.strip()
    d["text"] = d["text"].fillna("").astype(str).str.strip()
    d["doc_id"] = [x if isinstance(x, str) and x else "D" + hashlib.md5((t + s).encode()).hexdigest()[:10]
                   for x, t, s in zip(d.doc_id, d.title, d.text)]
    return d


def attribute(text):
    hits = [rid for rid, (_, al) in REGIONS.items() if any(a in text for a in al)]
    sites = [sid for sid, (rid, kw) in SITES.items() if any(k in text for k in kw)]
    return hits, sites


d = load()
n_raw = len(d)
full = (d.title + " " + d.text)
d = d[full.apply(lambda t: any(k in t for k in DC_TERMS))].copy()
n_rel = len(d)
d["norm"] = (d.title + " " + d.text).str.replace(r"\s+", " ", regex=True).str.strip()
d = d.drop_duplicates("norm").reset_index(drop=True)
n_dedup = len(d)

# near-duplicate event clusters (same event reported by several outlets)
vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 3), min_df=1)
X = vec.fit_transform(d.norm)
S = cosine_similarity(X)
parent = list(range(len(d)))
def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]; i = parent[i]
    return i
for i in range(len(d)):
    for j in range(i + 1, len(d)):
        close = pd.isna(d.date[i]) or pd.isna(d.date[j]) or abs((d.date[i] - d.date[j]).days) <= 14
        if S[i, j] >= 0.80 and close:
            parent[find(j)] = find(i)
d["event_cluster"] = ["E%04d" % find(i) for i in range(len(d))]

regs, sites = zip(*d.norm.apply(attribute))
d["regions_mentioned"] = [";".join(r) for r in regs]
d["region_id"] = [r[0] if len(r) == 1 else ("MULTI" if len(r) > 1 else "NONE") for r in regs]
def dispute(r, s):
    s = [x for x in s if r == "MULTI" or SITES[x][0] == r]
    if len(s) == 1:
        return s[0]
    return f"{r}_GENERAL" if r not in ("MULTI", "NONE") else r
d["dispute_id"] = [dispute(r, s) for r, s in zip(d.region_id, sites)]
# documents for one region but sites from another region: keep region, flag
d["needs_geo_check"] = d.region_id.isin(["MULTI", "NONE"])
keep = ["doc_id", "date", "source", "doc_type", "title", "text", "url",
        "region_id", "regions_mentioned", "dispute_id", "event_cluster", "needs_geo_check"]
d[keep].to_csv(path("data/corpus/corpus.csv"), index=False, encoding="utf-8-sig")
in_scope = d[d.region_id.isin(REGIONS.keys())]
print(f"raw {n_raw} -> relevant {n_rel} -> de-duplicated {n_dedup} docs, "
      f"{d.event_cluster.nunique()} event clusters, {in_scope.dispute_id.nunique()} disputes in candidate regions")
print(d.region_id.value_counts().to_string())
put_values({"C_RAW": n_raw, "C_REL": n_rel, "C_DOCS": n_dedup,
            "C_EVENTS": d.event_cluster.nunique(), "C_DISPUTES": in_scope.dispute_id.nunique(),
            "C_GEOCHECK": int(d.needs_geo_check.sum()),
            "C_DOCTYPES": "; ".join(f"{k} {v}" for k, v in d.doc_type.value_counts().items())})
