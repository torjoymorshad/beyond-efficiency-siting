"""Inter-coder agreement for a round of codebook-v2 annotation.

Usage: python scripts/12_agreement.py --round calibration|main
Reports per concern category: positives per coder, Krippendorff's alpha
(nominal) with 10,000-sample unit-bootstrap 95% CI, the share of
disagreements that are one-directional (diagnoses a mention-vs-concern
threshold gap), and exact-set agreement. Coefficients are withheld for
categories where either coder marked <=2 positives. Also reports alpha for
the layer-2 descriptors (STANCE, EVENT, SPEAKER).
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from lib.io import path, put_values
from lib.stats import bootstrap_alpha
from lib.codebook import CONCERNS

ap = argparse.ArgumentParser(); ap.add_argument("--round", required=True); a = ap.parse_args()
P = {"calibration": "CAL", "main": "MAIN"}[a.round]
A = pd.read_excel(path(f"data/annotation/{a.round}_coderA.xlsx")).set_index("doc_id")
B = pd.read_excel(path(f"data/annotation/{a.round}_coderB.xlsx")).set_index("doc_id")
ids = A.index.intersection(B.index); A, B = A.loc[ids], B.loc[ids]
bin_ = lambda s: pd.to_numeric(s, errors="coerce").fillna(0).clip(0, 1).astype(int)

rows, vals = [], {}
for k in CONCERNS:
    x, y = bin_(A[k]).values, bin_(B[k]).values
    dis = x != y
    one_dir = max(((x == 1) & (y == 0)).sum(), ((x == 0) & (y == 1)).sum()) / dis.sum() if dis.sum() else np.nan
    sparse = min(x.sum(), y.sum()) <= 2
    al, lo, hi, _ = bootstrap_alpha(np.c_[x, y])
    rows.append(dict(category=k, A_pos=int(x.sum()), B_pos=int(y.sum()), disagreements=int(dis.sum()),
                     one_directional_share=round(one_dir, 2) if one_dir == one_dir else None,
                     alpha=None if sparse else round(al, 3), lo=None if sparse else round(lo, 3),
                     hi=None if sparse else round(hi, 3)))
    vals[f"{P}_ALPHA_{k}"] = "withheld (≤2 positives)" if sparse else f"{al:.2f} [{lo:.2f}, {hi:.2f}]"
    vals[f"{P}_POS_{k}"] = f"{int(x.sum())}/{int(y.sum())}"
for k in ["STANCE", "EVENT", "SPEAKER"]:
    codes = {v: i for i, v in enumerate(sorted(set(A[k].dropna().astype(str)) | set(B[k].dropna().astype(str))))}
    m = np.c_[A[k].astype(str).map(codes).astype(float), B[k].astype(str).map(codes).astype(float)]
    al, lo, hi, _ = bootstrap_alpha(m)
    rows.append(dict(category=k, alpha=round(al, 3), lo=round(lo, 3), hi=round(hi, 3)))
    vals[f"{P}_ALPHA_{k}"] = f"{al:.2f} [{lo:.2f}, {hi:.2f}]"
setA = A[CONCERNS].apply(bin_).values; setB = B[CONCERNS].apply(bin_).values
exact = (setA == setB).all(axis=1).mean()
pooled = bootstrap_alpha(np.c_[setA.ravel(), setB.ravel()])  # doc x category units
out = pd.DataFrame(rows)
out.to_csv(path(f"results/{a.round}_agreement.csv"), index=False)
print(out.to_string(index=False))
print(f"documents {len(ids)}; exact-set agreement {exact:.2f}; pooled concern alpha {pooled[0]:.2f} [{pooled[1]:.2f}, {pooled[2]:.2f}]")
vals.update({f"{P}_N": len(ids), f"{P}_EXACT": f"{exact:.2f}",
             f"{P}_ALPHA_POOLED": f"{pooled[0]:.2f} [{pooled[1]:.2f}, {pooled[2]:.2f}]"})
put_values(vals)

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rp = out[out.category.isin(CONCERNS) & out.alpha.notna()].sort_values("alpha")
if len(rp):
    fig, ax = plt.subplots(figsize=(6.4, 3.4)); y = np.arange(len(rp))
    ax.errorbar(rp.alpha, y, xerr=[rp.alpha - rp.lo, rp.hi - rp.alpha], fmt="o", color="#24476B", capsize=3)
    ax.axvline(0.667, ls="--", c="grey", lw=0.8); ax.axvline(0.8, ls=":", c="grey", lw=0.8)
    ax.set_yticks(y); ax.set_yticklabels(rp.category); ax.set_xlim(-0.2, 1.05)
    ax.set_xlabel("Krippendorff's α (95% bootstrap CI)"); ax.set_title(f"Inter-coder agreement, {a.round} round (n = {len(ids)})", fontsize=10)
    fig.tight_layout(); fig.savefig(path(f"results/fig_agreement_{a.round}.png"), dpi=300)
