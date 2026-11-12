import pandas as pd

# Load environmental indicators
environment = pd.read_csv("normalized_data.csv")

# Load hypothetical scenario results
scenarios = pd.read_csv("integrated_scenario_results.csv")

objectives = [
    "population_density_2023",
    "temperature_2025",
    "water_leakage_pct_2024"
]

def explain_scenario(scenario_name):
    print(f"\n=== {scenario_name.upper()} ===")

    selected = scenarios[
        scenarios["scenario"] == scenario_name
    ]

    working = environment[
        ["city"] + objectives
    ].copy()

    concerns = dict(zip(
        selected["city"],
        selected["hypothetical_community_concern"]
    ))

    working["community_concern"] = (
        working["city"].map(concerns)
    )

    all_objectives = objectives + [
        "community_concern"
    ]

    for _, city in working.iterrows():
        dominators = []

        for _, other in working.iterrows():
            if city["city"] == other["city"]:
                continue

            a = other[all_objectives].to_numpy(
                dtype=float
            )

            b = city[all_objectives].to_numpy(
                dtype=float
            )

            if (a <= b).all() and (a < b).any():
                dominators.append(other["city"])

        if dominators:
            explanation = (
                f"{city['city']} is dominated by "
                f"{', '.join(dominators)}."
            )
        else:
            explanation = (
                f"{city['city']} is non-dominated: "
                "no alternative performs at least "
                "as well on every objective while "
                "improving at least one."
            )

        print(explanation)

for scenario in scenarios["scenario"].unique():
    explain_scenario(scenario)

print(
    "\nNOTE: Community scores are hypothetical. "
    "These results are not real-world siting recommendations."
)