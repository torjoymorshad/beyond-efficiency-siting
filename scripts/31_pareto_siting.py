"""Pareto analysis of the candidate regions in raw units.

  python scripts/31_pareto_siting.py --set technical
  python scripts/31_pareto_siting.py --set integrated   (after 32_aggregate_concerns.py)

Reports: frontier, non-dominated sorting ranks, criterion-level explanations,
Monte Carlo frontier-membership probability under stated indicator
uncertainty (replaces the uninformative weighted sweep of the first
submission), and leave-one-objective-out frontier changes.
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from lib.io import path, put_values
from lib.pareto import to_min, nondominated_ranks, explain, perturb_membership

ap = argparse.ArgumentParser(); ap.add_argument("--set", choices=["technical", "integrated"], required=True)
a = ap.parse_args()
obj = pd.read_csv(path("data/regions/objectives.csv"))
obj = obj[obj.set.eq("technical")] if a.set == "technical" else obj
ind = pd.read_csv(path("data/regions/indicators.csv"), encoding="utf-8-sig")
missing = [c for c in obj.column if ind[c].isna().any()]
if missing:
    sys.exit(f"Missing values in indicators.csv for: {missing}")
names = ind.region_name.tolist(); cols = obj.column.tolist(); dirs = obj.direction.tolist()
X = ind[cols].values.astype(float)
sd = np.zeros_like(X)
for k, r in enumerate(obj.itertuples()):
    if r.uncertainty == "from_column":
        sd[:, k] = ind[r.column + "_sd"].values
    elif r.uncertainty_type == "relative":
        sd[:, k] = np.abs(X[:, k]) * float(r.uncertainty)
    else:
        sd[:, k] = float(r.uncertainty)
Xmin = to_min(X, dirs)
rank = nondominated_ranks(Xmin)
front = [n for n, r in zip(names, rank) if r == 1]
why = explain(Xmin, names, obj.objective.tolist(), dirs, X)
prob = perturb_membership(X, dirs, sd)
loo = {}
for k, c in enumerate(obj.objective):
    keep = [j for j in range(len(cols)) if j != k]
    r2 = nondominated_ranks(Xmin[:, keep])
    loo[c] = sorted(n for n, r in zip(names, r2) if r == 1)
res = pd.DataFrame({"region": names, "rank": rank, "frontier_probability": prob.round(3), "explanation": [why[n] for n in names]})
res.to_csv(path(f"results/pareto_{a.set}.csv"), index=False)
pd.Series({k: "; ".join(v) for k, v in loo.items()}).to_csv(path(f"results/pareto_{a.set}_leave_one_out.csv"))
print(res.to_string(index=False)); print("leave-one-objective-out:", loo)
P = "PT" if a.set == "technical" else "PI"
robust = [n for n, p in zip(names, prob) if p >= 0.9]
for k, rid in enumerate(ind.region_id):
    for j, c in enumerate(cols):
        put_values({f"IND_{rid}_{c.upper()}": f"{X[k, j]:,.3g}" if abs(X[k, j]) < 1 else f"{X[k, j]:,.0f}" if abs(X[k, j]) >= 100 else f"{X[k, j]:.1f}"})
put_values({f"{P}_N_REGIONS": len(names), f"{P}_N_OBJ": len(cols), f"{P}_FRONT": ", ".join(front),
            f"{P}_N_FRONT": len(front), f"{P}_ROBUST": ", ".join(robust) or "none",
            f"{P}_LOO": "; ".join(f"without {k}: {', '.join(v)}" for k, v in loo.items())})

# Figure: pairwise objective scatter with frontier highlighted (raw units)
m = len(cols); fig, axes = plt.subplots(m, m, figsize=(2.3 * m, 2.3 * m))
for i in range(m):
    for j in range(m):
        ax = axes[i, j]
        if i == j:
            ax.text(.5, .5, f"{obj.objective.iloc[i]}\n({obj.unit.iloc[i]}, {dirs[i]})", ha="center", va="center", fontsize=7, transform=ax.transAxes)
            ax.set_xticks([]); ax.set_yticks([]); continue
        ax.scatter(X[:, j], X[:, i], c=["#C0392B" if r == 1 else "#7F8C8D" for r in rank], s=18)
        for k, n in enumerate(names):
            ax.annotate(n[:4], (X[k, j], X[k, i]), fontsize=5)
        ax.tick_params(labelsize=5)
fig.suptitle(f"Candidate regions, {a.set} objective set (red = Pareto frontier)", fontsize=9)
fig.tight_layout(); fig.savefig(path(f"results/fig_pareto_{a.set}.png"), dpi=300); plt.close(fig)
fig, ax = plt.subplots(figsize=(6, 3))
o = np.argsort(-prob); ax.bar(np.array(names)[o], prob[o], color="#24476B")
ax.set_ylabel("P(on frontier)"); ax.set_ylim(0, 1); ax.tick_params(axis="x", rotation=45, labelsize=7)
ax.set_title(f"Frontier membership under indicator uncertainty ({a.set})", fontsize=9)
fig.tight_layout(); fig.savefig(path(f"results/fig_membership_{a.set}.png"), dpi=300)
