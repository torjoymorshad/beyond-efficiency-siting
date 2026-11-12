import pandas as pd

# Load our existing environmental dataset
df = pd.read_csv("normalized_data.csv")

# Environmental objectives (lower is better)
environmental = [
    "population_density_2023",
    "temperature_2025",
    "water_leakage_pct_2024"
]

# IMPORTANT:
# These community scores are hypothetical.
# They are NOT predictions from our NLP model
# and NOT measurements of real residents.

scenarios = {
    "Equal concern": {
        "Cheonan": 0.5,
        "Gimhae": 0.5,
        "Daegu": 0.5
    },
    "Higher concern in Cheonan": {
        "Cheonan": 1.0,
        "Gimhae": 0.5,
        "Daegu": 0.0
    },
    "Higher concern in Daegu": {
        "Cheonan": 0.0,
        "Gimhae": 0.5,
        "Daegu": 1.0
    }
}

def dominates(a, b):
    return (a <= b).all() and (a < b).any()

results = []

for scenario_name, concerns in scenarios.items():

    working = df[["city"] + environmental].copy()

    working["community_concern"] = (
        working["city"].map(concerns)
    )

    objectives = environmental + ["community_concern"]

    for i in range(len(working)):

        candidate = working.loc[i, objectives]

        dominated = False

        for j in range(len(working)):
            if i == j:
                continue

            competitor = working.loc[j, objectives]

            if dominates(competitor, candidate):
                dominated = True
                break

        results.append({
            "scenario": scenario_name,
            "city": working.loc[i, "city"],
            "hypothetical_community_concern":
                working.loc[i, "community_concern"],
            "pareto_optimal": not dominated
        })

results_df = pd.DataFrame(results)

print("\n=== INTEGRATED SCENARIO ANALYSIS ===")
print(results_df.to_string(index=False))

results_df.to_csv(
    "integrated_scenario_results.csv",
    index=False
)

print("\nSaved: integrated_scenario_results.csv")