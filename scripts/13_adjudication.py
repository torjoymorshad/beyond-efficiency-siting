"""Blind adjudication: build the sheet, then merge decisions into gold labels.

  python scripts/13_adjudication.py build   -> data/annotation/adjudication_sheet.xlsx
  python scripts/13_adjudication.py merge   -> data/corpus/gold.csv

The sheet lists only doc x field items on which coders A and B disagree.
The two proposed values are shown as 'option_1'/'option_2' in a random order
per item, without coder identities, so the adjudicator (not an author, not a
coder) decides blind. The adjudicator writes the final value in 'decision'.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from lib.io import path, put_values
from lib.codebook import CONCERNS

FIELDS = CONCERNS + ["STANCE", "EVENT", "SPEAKER"]
A = pd.read_excel(path("data/annotation/main_coderA.xlsx")).set_index("doc_id")
B = pd.read_excel(path("data/annotation/main_coderB.xlsx")).set_index("doc_id").loc[A.index]
norm = lambda v: str(int(float(v))) if str(v).replace(".", "", 1).isdigit() else ("0" if str(v) in ("", "nan") else str(v).strip())
sheet = path("data/annotation/adjudication_sheet.xlsx")

if sys.argv[1] == "build":
    rng = np.random.default_rng(7); items = []
    for d in A.index:
        for f in FIELDS:
            a, b = norm(A.at[d, f]), norm(B.at[d, f])
            if a != b:
                o = [a, b] if rng.random() < .5 else [b, a]
                items.append(dict(doc_id=d, field=f, title=A.at[d, "title"], text=A.at[d, "text"],
                                  url=A.at[d, "url"], option_1=o[0], option_2=o[1], decision="", rationale=""))
    pd.DataFrame(items).to_excel(sheet, index=False)
    print(len(items), "items to adjudicate ->", sheet)
else:
    adj = pd.read_excel(sheet)
    g = A.copy()
    for f in FIELDS:
        g[f] = [norm(x) for x in A[f]]
    for _, r in adj.iterrows():
        if str(r.decision) in ("", "nan"):
            sys.exit(f"undecided item: {r.doc_id} {r.field}")
        g.at[r.doc_id, r["field"]] = norm(r.decision)
    corpus = pd.read_csv(path("data/corpus/corpus.csv"), encoding="utf-8-sig").set_index("doc_id")
    g = g[FIELDS].join(corpus[["date", "source", "doc_type", "title", "text", "url", "region_id",
                               "dispute_id", "event_cluster"]], how="left")
    for k in CONCERNS:
        g[k] = g[k].astype(int)
    g.reset_index().to_csv(path("data/corpus/gold.csv"), index=False, encoding="utf-8-sig")
    put_values({"ADJ_ITEMS": len(adj), "GOLD_N": len(g),
                **{f"GOLD_POS_{k}": int(g[k].sum()) for k in CONCERNS}})
    print("gold labels:", len(g), "docs;", {k: int(g[k].sum()) for k in CONCERNS})
