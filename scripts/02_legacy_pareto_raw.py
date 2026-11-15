"""Three-city legacy Pareto illustration in raw units (Table 2, Figure 4)."""
import sys, csv
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(ROOT, "legacy/first_submission/environmental_data.csv")
out_png = os.path.join(ROOT, "results/fig_legacy_pareto_raw.png")
out_csv = os.path.join(ROOT, "results/legacy_pareto_raw.csv")
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
cities = [r["city"] for r in rows]
D = [float(r["population_density_2023"]) for r in rows]
T = [float(r["temperature_2025"]) for r in rows]
L = [float(r["water_leakage_pct_2024"]) for r in rows]
def front(X):
    dom = lambda a, b: all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))
    return [not any(dom(X[j], X[i]) for j in range(len(X)) if j != i) for i in range(len(X))]
f2 = front(list(zip(D, T))); f3 = front(list(zip(D, T, L)))
with open(out_csv, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["city", "density_2023", "mean_temp_2025", "leakage_pct_2024", "nondominated_2obj", "nondominated_3obj"])
    for c, d, t, l, a, b in zip(cities, D, T, L, f2, f3): w.writerow([c, d, t, l, a, b]); print(c, a, b)
BLUE, GRAY, INK, MUTED = "#2a6fdb", "#9aa3ad", "#1f2328", "#59636e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"wspace": 0.35})
for c, d, t, a in zip(cities, D, T, f2):
    ax[0].scatter(d, t, s=70, color=BLUE if a else GRAY, edgecolor="white", linewidth=1.5, zorder=3)
    ax[0].annotate(f"{c}\n({'non-dominated' if a else 'dominated'})", (d, t), xytext=(8, -4), textcoords="offset points", fontsize=8, color=INK)
ax[0].set_xlabel("Population density, 2023 (people/km²)"); ax[0].set_ylabel("Annual mean temperature, 2025 (°C)")
ax[0].set_xlim(950, 1900); ax[0].set_ylim(12.5, 15.8); ax[0].grid(color="#e6e8eb", linewidth=0.6)
ax[0].set_title("(a) Two objectives, both minimized", fontsize=9, loc="left", color=INK)
y = range(len(cities))
ax[1].barh(list(y), L, color=[BLUE if b else GRAY for b in f3], height=0.5)
for i, (l, b) in enumerate(zip(L, f3)):
    ax[1].text(l + 0.4, i, f"{l:.1f}%  ({'non-dominated' if b else 'dominated'})", va="center", fontsize=8, color=INK)
ax[1].set_yticks(list(y)); ax[1].set_yticklabels(cities); ax[1].invert_yaxis(); ax[1].set_xlim(0, 32)
ax[1].set_xlabel("Water leakage, 2024 (%)"); ax[1].set_title("(b) Adding leakage as a third objective", fontsize=9, loc="left", color=INK)
ax[1].set_axisbelow(True); ax[0].set_axisbelow(True)
ax[1].grid(axis="x", color="#e6e8eb", linewidth=0.6)
fig.savefig(out_png, dpi=300, bbox_inches="tight")
