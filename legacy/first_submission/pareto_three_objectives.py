import pandas as pd

df = pd.read_csv("normalized_data.csv")

objectives = [
    "population_density_2023",
    "temperature_2025",
    "water_leakage_pct_2024"
]

def dominates(a, b):
    return (a <= b).all() and (a < b).any()

pareto_results = []

for i in range(len(df)):
    candidate = df.loc[i, objectives]

    dominated = False

    for j in range(len(df)):
        if i == j:
            continue

        competitor = df.loc[j, objectives]

        if dominates(competitor, candidate):
            dominated = True
            break

    pareto_results.append(not dominated)

df["pareto_optimal_3obj"] = pareto_results

print("\n=== THREE-OBJECTIVE PARETO ANALYSIS ===")
print(
    df[["city"] + objectives + ["pareto_optimal_3obj"]]
    .to_string(index=False)
)

df.to_csv("pareto_three_objectives.csv", index=False)

print("\nSaved: pareto_three_objectives.csv")