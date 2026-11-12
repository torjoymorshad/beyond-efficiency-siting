import pandas as pd
import matplotlib.pyplot as plt

# Load both experiment results
two = pd.read_csv("pareto_results.csv")
three = pd.read_csv("pareto_three_objectives.csv")

# Combine results by city
comparison = two[["city", "pareto_optimal"]].merge(
    three[["city", "pareto_optimal_3obj"]],
    on="city"
)

comparison.columns = [
    "city",
    "two_objectives",
    "three_objectives"
]

# Save comparison
comparison.to_csv("pareto_model_comparison.csv", index=False)

print("\n=== PARETO MODEL COMPARISON ===")
print(comparison.to_string(index=False))

# Prepare visualization
plot_data = comparison.set_index("city")[
    ["two_objectives", "three_objectives"]
].astype(int)

ax = plot_data.plot(
    kind="bar",
    figsize=(8, 5),
    width=0.6
)

ax.set_title("Pareto Status Under Two and Three Objectives")
ax.set_xlabel("City")
ax.set_ylabel("Pareto-optimal Status")
ax.set_yticks([0, 1])
ax.set_yticklabels(["Dominated", "Non-dominated"])
ax.legend(["Two Objectives", "Three Objectives"])

plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    "pareto_model_comparison.png",
    dpi=300
)

plt.show()

print("\nSaved: pareto_model_comparison.csv")
print("Saved: pareto_model_comparison.png")