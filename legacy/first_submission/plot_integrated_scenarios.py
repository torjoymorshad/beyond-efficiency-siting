import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("integrated_scenario_results.csv")

# Convert Pareto status to 0 or 1
df["status"] = df["pareto_optimal"].astype(int)

table = df.pivot(
    index="scenario",
    columns="city",
    values="status"
)

# Keep scenarios and cities in a meaningful order
table = table.reindex(
    index=[
        "Equal concern",
        "Higher concern in Cheonan",
        "Higher concern in Daegu"
    ],
    columns=["Cheonan", "Gimhae", "Daegu"]
)

fig, ax = plt.subplots(figsize=(9, 5))

im = ax.imshow(table, cmap="Greys", vmin=0, vmax=1)

ax.set_xticks(range(3))
ax.set_xticklabels(table.columns)

ax.set_yticks(range(3))
ax.set_yticklabels(table.index)

for i in range(len(table.index)):
    for j in range(len(table.columns)):
        value = table.iloc[i, j]

        label = (
            "Non-dominated" if value == 1
            else "Dominated"
        )

        ax.text(
            j, i, label,
            ha="center",
            va="center",
            color="white" if value == 1 else "black",
            fontsize=10
        )

ax.set_title(
    "Pareto Status Under Hypothetical Community-Concern Scenarios"
)

plt.tight_layout()

plt.savefig(
    "integrated_scenario_comparison.png",
    dpi=300
)

plt.show()

print("Saved: integrated_scenario_comparison.png")