"""Create blind annotation workbooks for the two coders.

Usage: python scripts/11_make_annotation_sheets.py --round calibration --n 30
       python scripts/11_make_annotation_sheets.py --round main
The calibration sample is stratified by region and excluded from 'main'.
Each coder gets an independently shuffled workbook with no other labels.
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from lib.io import path
from lib.codebook import CONCERNS, STANCE, EVENT, SPEAKER

ap = argparse.ArgumentParser()
ap.add_argument("--round", choices=["calibration", "main"], required=True)
ap.add_argument("--n", type=int, default=30)
ap.add_argument("--seed", type=int, default=2026)
a = ap.parse_args()

c = pd.read_csv(path("data/corpus/corpus.csv"), encoding="utf-8-sig")
c = c[~c.region_id.isin(["NONE"])]
cal_file = path("data/annotation/calibration_ids.csv")
if a.round == "calibration":
    per = max(1, a.n // c.region_id.nunique())
    s = c.groupby("region_id", group_keys=False).apply(lambda g: g.sample(min(len(g), per), random_state=a.seed))
    s = pd.concat([s, c.drop(s.index).sample(max(0, a.n - len(s)), random_state=a.seed)]).head(a.n)
    s[["doc_id"]].to_csv(cal_file, index=False)
else:
    cal = set(pd.read_csv(cal_file).doc_id) if os.path.exists(cal_file) else set()
    s = c[~c.doc_id.isin(cal)]

cols = ["doc_id", "date", "source", "doc_type", "title", "text", "url"]
for coder, seed in [("A", a.seed + 1), ("B", a.seed + 2)]:
    w = s[cols].sample(frac=1, random_state=seed).reset_index(drop=True)
    for k in CONCERNS:
        w[k] = ""
    w["STANCE"] = ""; w["EVENT"] = ""; w["SPEAKER"] = ""
    w["evidence_span"] = ""; w["uncertain(1)"] = ""; w["notes"] = ""
    out = path(f"data/annotation/{a.round}_coder{coder}.xlsx")
    with pd.ExcelWriter(out) as xw:
        w.to_excel(xw, sheet_name="annotate", index=False)
        pd.DataFrame({"field": ["concern columns", "STANCE", "EVENT", "SPEAKER"],
                      "allowed": ["1 = concern present, 0 or blank = absent",
                                  " | ".join(STANCE), " | ".join(EVENT), " | ".join(SPEAKER)]}
                     ).to_excel(xw, sheet_name="allowed_values", index=False)
    print("wrote", out, len(w), "documents")
