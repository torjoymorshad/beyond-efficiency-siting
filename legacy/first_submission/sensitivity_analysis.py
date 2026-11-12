import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("normalized_data.csv")

# Lower values represent lower pressure under
# these two exploratory indicators.
density = df["population_density_2023"]
temperature = df["temperature_2025"]

results = []

for weight_density in [0, 0.25, 0.5, 0.75, 1.0]:
    weight_temp = 1 - weight_density

    for i, row in df.iterrows():
        score = (
            weight_density * density.iloc[i]
            + weight_temp * temperature.iloc[i]
        )

        results.append({
            "city": row["city"],
            "density_weight": weight_density,
            "temperature_weight": weight_temp,
            "score": score
        })

results_df = pd.DataFrame(results)

results_df.to_csv(
    "sensitivity_results.csv",
    index=False
)

for city in df["city"]:
    subset = results_df[results_df["city"] == city]

    plt.plot(
        subset["density_weight"],
        subset["score"],
        marker="o",
        label=city
    )

plt.xlabel("Population Density Weight")
plt.ylabel("Weighted Normalized Score (Lower = Better)")
plt.title("Sensitivity Analysis: Two Exploratory Indicators")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig("sensitivity_analysis.png", dpi=300)
plt.show()

print("\n=== SENSITIVITY ANALYSIS ===")
print(results_df.to_string(index=False))

print("\nSaved sensitivity_results.csv")
print("Saved sensitivity_analysis.png")