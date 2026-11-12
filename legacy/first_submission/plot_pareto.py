import pandas as pd
import matplotlib.pyplot as plt

# Load Pareto results
df = pd.read_csv("pareto_results.csv")

plt.figure(figsize=(8, 6))

for _, row in df.iterrows():
    color = "green" if row["pareto_optimal"] else "gray"

    plt.scatter(
        row["population_density_2023"],
        row["temperature_2025"],
        color=color,
        s=160
    )

    plt.annotate(
        row["city"],
        (
            row["population_density_2023"] + 0.02,
            row["temperature_2025"] + 0.02
        ),
        fontsize=11
    )

plt.xlabel("Normalized Population Density (2023)")
plt.ylabel("Normalized Annual Mean Temperature (2025)")
plt.title("Exploratory Pareto Analysis of Three Korean Cities")

plt.xlim(-0.05, 1.15)
plt.ylim(-0.05, 1.15)
plt.grid(alpha=0.3)

plt.text(
    0.03, 1.08,
    "Both objectives minimized",
    fontsize=9
)

plt.tight_layout()
plt.savefig("pareto_comparison.png", dpi=300)
plt.show()

print("Saved: pareto_comparison.png")