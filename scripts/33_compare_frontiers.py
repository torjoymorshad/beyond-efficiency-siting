"""Does adding validated community evidence (and the justice criterion)
change the frontier relative to the technical-only model? (RQ3)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from lib.io import path, put_values
T = pd.read_csv(path("results/pareto_technical.csv")); I = pd.read_csv(path("results/pareto_integrated.csv"))
m = T.merge(I, on="region", suffixes=("_tech", "_int"))
entered = m[(m.rank_tech > 1) & (m.rank_int == 1)].region.tolist()
left = m[(m.rank_tech == 1) & (m.rank_int > 1)].region.tolist()
m.to_csv(path("results/frontier_comparison.csv"), index=False); print(m.to_string(index=False))
ids = pd.read_csv(path("data/regions/indicators.csv"), encoding="utf-8-sig").set_index("region_name").region_id
for r in m.itertuples():
    rid = ids[r.region]
    put_values({f"FR_{rid}_RT": r.rank_tech, f"FR_{rid}_RI": r.rank_int,
                f"FR_{rid}_PT": f"{r.frontier_probability_tech:.2f}", f"FR_{rid}_PI": f"{r.frontier_probability_int:.2f}"})
put_values({"CMP_ENTERED": ", ".join(entered) or "none", "CMP_LEFT": ", ".join(left) or "none",
            "CMP_N_CHANGED": len(entered) + len(left)})
fig, ax = plt.subplots(figsize=(6, 3)); x = range(len(m))
ax.bar([i - .2 for i in x], m.frontier_probability_tech, .4, label="technical only", color="#7F8C8D")
ax.bar([i + .2 for i in x], m.frontier_probability_int, .4, label="+ community & justice", color="#C0392B")
ax.set_xticks(list(x)); ax.set_xticklabels(m.region, rotation=45, fontsize=7); ax.set_ylim(0, 1)
ax.set_ylabel("P(on frontier)"); ax.legend(fontsize=7); fig.tight_layout()
fig.savefig(path("results/fig_frontier_comparison.png"), dpi=300)
