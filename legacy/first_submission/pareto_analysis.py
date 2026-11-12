import pandas as pd

# Load normalized environmental data
df = pd.read_csv("normalized_data.csv")

# Two exploratory objectives to minimize
objectives = [
    "population_density_2023",
    "temperature_2025"
]

def dominates(a, b):
    """
    A dominates B if A is no worse in every objective
    and strictly better in at least one objective.
    """
    return (a <= b).all() and (a < b).any()

# Identify Pareto-optimal alternatives
pareto_results = []

for i in range(len(df)):
    candidate = df.loc[i, objectives]

    is_dominated = False

    for j in range(len(df)):
        if i == j:
            continue

        competitor = df.loc[j, objectives]

        if dominates(competitor, candidate):
            is_dominated = True
            break

    pareto_results.append(not is_dominated)

df["pareto_optimal"] = pareto_results

print("\n=== PRELIMINARY PARETO ANALYSIS ===")
print(
    df[
        ["city"] + objectives + ["pareto_optimal"]
    ].to_string(index=False)
)

df.to_csv("pareto_results.csv", index=False)

print("\nSuccess! pareto_results.csv created.")