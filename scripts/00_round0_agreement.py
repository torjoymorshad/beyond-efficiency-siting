"""Round-0 (existing 16-record register) agreement re-analysis.

The original per-record workbooks of the two round-0 coders are summarised in
Table 6 of the first submission (positives per coder and Cohen's kappa).
For every category the reported kappa equals the MAXIMUM kappa attainable
given the two marginals. That happens only when one coder's positives are a
subset of the other's, so each 2x2 table is fully determined by the
marginals. This script (1) verifies that claim, (2) rebuilds the 2x2 tables,
(3) reports Krippendorff's alpha with unit-bootstrap 95% CIs, and
(4) withholds coefficients for categories with <=2 positives for either coder.

Coder A / coder B are the anonymised round-0 coders (see CRediT statement).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from lib.stats import bootstrap_alpha, cohen_kappa
from lib.io import path, put_values, f2

t = pd.read_csv(path("data/annotation/round0_table6_marginals.csv"))
rows = []
for _, r in t.iterrows():
    n, a, b = int(r.n_records), int(r.coder_A_positive), int(r.coder_B_positive)
    both = min(a, b)                      # subset structure
    A = np.r_[np.ones(both), np.ones(a - both), np.zeros(b - both), np.zeros(n - max(a, b))]
    B = np.r_[np.ones(both), np.zeros(a - both), np.ones(b - both), np.zeros(n - max(a, b))]
    kmax = cohen_kappa(A, B)
    subset = abs(kmax - r.reported_cohen_kappa) < 0.0015
    sparse = min(a, b) <= 2          # either coder has <=2 positives
    alpha, lo, hi, share = bootstrap_alpha(np.c_[A, B])
    rows.append(dict(category=r.category, A_pos=a, B_pos=b,
                     reported_kappa=r.reported_cohen_kappa, max_kappa_given_marginals=round(kmax, 3),
                     subset_structure=subset, disagreements=abs(b - a),
                     disagreements_B_only=max(0, b - a),
                     alpha=None if sparse else round(alpha, 3),
                     alpha_ci_lo=None if sparse else round(lo, 3),
                     alpha_ci_hi=None if sparse else round(hi, 3),
                     reported="withheld (<=2 positives)" if sparse else "reported"))
out = pd.DataFrame(rows)
out.to_csv(path("results/round0_agreement.csv"), index=False)
print(out.to_string(index=False))

n_subset = int(out.subset_structure.sum())
dis = int(out.disagreements.sum()); dis_b = int(out.disagreements_B_only.sum())
rep = out[out.reported == "reported"]
vals = {"R0_N_CATEGORIES": len(out), "R0_N_SUBSET": n_subset,
        "R0_DISAGREE_TOTAL": dis, "R0_DISAGREE_B_ONLY": dis_b,
        "R0_N_REPORTED": len(rep), "R0_N_WITHHELD": len(out) - len(rep)}
for _, r in rep.iterrows():
    vals[f"R0_ALPHA_{r.category}"] = f"{r.alpha:.2f} [{r.alpha_ci_lo:.2f}, {r.alpha_ci_hi:.2f}]"
put_values(vals)
print("\nsubset structure in", n_subset, "of", len(out), "categories;",
      dis_b, "of", dis, "category-level disagreements were coder-B-only positives")

# Figure: alpha with CIs for reportable categories
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(6.4, 3.2))
rp = rep.sort_values("alpha")
y = np.arange(len(rp))
ax.errorbar(rp.alpha, y, xerr=[rp.alpha - rp.alpha_ci_lo, rp.alpha_ci_hi - rp.alpha], fmt="o", color="#24476B", capsize=3)
ax.axvline(0.667, ls="--", c="grey", lw=0.8); ax.axvline(0.8, ls=":", c="grey", lw=0.8)
ax.set_yticks(y); ax.set_yticklabels(rp.category); ax.set_xlabel("Krippendorff's α (95% bootstrap CI)")
ax.set_xlim(-0.6, 1.05); ax.set_title("Round-0 coder agreement (16 records)", fontsize=10)
fig.tight_layout(); fig.savefig(path("results/fig_round0_alpha.png"), dpi=300)
